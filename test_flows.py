import unittest
from app import app
from models import storage

class MedTrackIntegrationTest(unittest.TestCase):
    
    def setUp(self):
        # Configure app for testing
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()
        
        # Clear storage lists/dicts to ensure clean slate for tests,
        # but preserve seeded doctors
        storage.patients.clear()
        storage.appointments.clear()
        storage.diagnosis_reports.clear()
        
        # Verify doctor is seeded
        self.doctor = storage.get_doctor_by_email('doctor.smith@medtrack.com')
        self.assertIsNotNone(self.doctor, "Seeded doctor.smith@medtrack.com should exist.")

    def test_complete_healthcare_flow(self):
        print("\n--- Starting MedTrack Integration Tests ---")
        
        # 1. TEST PATIENT REGISTRATION
        print("[Test 1/7] Registering a new patient...")
        reg_data = {
            'name': 'Alice Jenkins',
            'email': 'alice.jenkins@example.com',
            'password': 'PatientPass123!',
            'confirm_password': 'PatientPass123!',
            'phone': '555-9090',
            'dob': '1995-04-12',
            'gender': 'Female'
        }
        response = self.client.post('/register', data=reg_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Verify patient is in storage
        patient = storage.get_patient_by_email('alice.jenkins@example.com')
        self.assertIsNotNone(patient)
        self.assertEqual(patient['name'], 'Alice Jenkins')
        print(" -> Success: Patient registered successfully.")

        # 2. TEST PATIENT LOGIN
        print("[Test 2/7] Logging in as the registered patient...")
        login_data = {
            'email': 'alice.jenkins@example.com',
            'password': 'PatientPass123!',
            'role': 'patient'
        }
        response = self.client.post('/login', data=login_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome back, Alice Jenkins!', response.data)
        print(" -> Success: Patient logged in successfully.")

        # 3. TEST BOOK APPOINTMENT
        print("[Test 3/7] Booking an appointment with Dr. Sarah Smith...")
        appt_data = {
            'doctor_id': self.doctor['id'],
            'date': '2026-08-15',
            'time': '10:00',
            'symptoms': 'Chronic chest congestion and mild coughing.'
        }
        response = self.client.post('/appointment/book', data=appt_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Appointment booked successfully!', response.data)
        
        # Verify appointment exists in database
        patient_appts = storage.get_appointments_for_patient(patient['id'])
        self.assertEqual(len(patient_appts), 1)
        appt = patient_appts[0]
        self.assertEqual(appt['doctor_name'], self.doctor['name'])
        self.assertEqual(appt['symptoms'], 'Chronic chest congestion and mild coughing.')
        self.assertEqual(appt['status'], 'Scheduled')
        print(" -> Success: Appointment booked and scheduled successfully.")

        # 4. TEST DOCTOR LOGIN
        print("[Test 4/7] Logging in as Doctor...")
        # First log out the patient
        self.client.get('/logout')
        
        doc_login_data = {
            'email': 'doctor.smith@medtrack.com',
            'password': 'DoctorPass123!',
            'role': 'doctor'
        }
        response = self.client.post('/login', data=doc_login_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome back, Dr. Sarah Smith!', response.data)
        print(" -> Success: Doctor logged in successfully.")

        # 5. TEST UPLOAD DIAGNOSIS
        print("[Test 5/7] Uploading diagnosis findings for the patient...")
        diag_data = {
            'diagnosis': 'Acute bronchitis. Prescribed rest and nebulizer.',
            'prescription': 'Albuterol inhaler 2 puffs every 4 hours, Amoxicillin 500mg daily.',
            # Simulated report file upload (empty file field)
            'report_file': (open(__file__, 'rb'), '') 
        }
        response = self.client.post(f'/diagnosis/upload/{appt["id"]}', data=diag_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Diagnosis report uploaded and saved successfully!', response.data)
        
        # Check appointment status update
        self.assertEqual(appt['status'], 'Completed')
        
        # Check report creation
        reports = storage.get_reports_for_patient(patient['id'])
        self.assertEqual(len(reports), 1)
        report = reports[0]
        self.assertEqual(report['diagnosis'], 'Acute bronchitis. Prescribed rest and nebulizer.')
        self.assertEqual(report['prescription'], 'Albuterol inhaler 2 puffs every 4 hours, Amoxicillin 500mg daily.')
        print(" -> Success: Diagnosis recorded and appointment status completed.")

        # 6. TEST MEDICAL HISTORY AND REPORTS VIEW
        print("[Test 6/7] Logging back as patient to view reports & history...")
        # Logout doctor
        self.client.get('/logout')
        # Login patient
        self.client.post('/login', data=login_data, follow_redirects=True)
        
        # View Reports
        response = self.client.get('/reports')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Acute bronchitis', response.data)
        self.assertIn(b'Albuterol inhaler', response.data)
        
        # View Medical History
        response = self.client.get('/medical-history')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Completed', response.data)
        self.assertIn(b'Dr. Sarah Smith', response.data)
        print(" -> Success: Patient can view completed diagnoses and treatments.")

        # 7. TEST LOGOUT
        print("[Test 7/7] Logging out patient...")
        response = self.client.get('/logout', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'You have been successfully logged out.', response.data)
        print(" -> Success: Session logged out successfully.")
        
        print("\n--- All tests completed successfully! ---")

if __name__ == '__main__':
    unittest.main()
