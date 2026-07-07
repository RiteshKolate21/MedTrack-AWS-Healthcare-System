import uuid

# In-memory storage structures representing database tables/collections
patients = {}            # Key: patient_id (string), Value: patient dict
doctors = {}             # Key: doctor_id (string), Value: doctor dict
appointments = []        # List of appointment dicts
diagnosis_reports = []   # List of diagnosis report dicts

# --- PATIENT REPOSITORY LAYER ---

def get_patient_by_email(email):
    """Retrieve a patient dictionary by email."""
    if not email:
        return None
    email_lower = email.strip().lower()
    for patient in patients.values():
        if patient.get('email', '').strip().lower() == email_lower:
            return patient
    return None

def get_patient_by_id(patient_id):
    """Retrieve a patient dictionary by ID."""
    return patients.get(patient_id)

def save_patient(patient_data):
    """
    Save or update a patient in local storage.
    If 'id' is not in patient_data, generates a new UUID.
    """
    if 'id' not in patient_data or not patient_data['id']:
        patient_data['id'] = f"pat_{uuid.uuid4().hex[:12]}"
    
    # Standardize email representation
    if 'email' in patient_data:
        patient_data['email'] = patient_data['email'].strip().lower()
        
    patients[patient_data['id']] = patient_data
    return patient_data


# --- DOCTOR REPOSITORY LAYER ---

def get_doctor_by_email(email):
    """Retrieve a doctor dictionary by email."""
    if not email:
        return None
    email_lower = email.strip().lower()
    for doctor in doctors.values():
        if doctor.get('email', '').strip().lower() == email_lower:
            return doctor
    return None

def get_doctor_by_id(doctor_id):
    """Retrieve a doctor dictionary by ID."""
    return doctors.get(doctor_id)

def get_all_doctors():
    """Retrieve a list of all doctor dictionaries."""
    return list(doctors.values())

def save_doctor(doctor_data):
    """
    Save or update a doctor in local storage.
    If 'id' is not in doctor_data, generates a new UUID.
    """
    if 'id' not in doctor_data or not doctor_data['id']:
        doctor_data['id'] = f"doc_{uuid.uuid4().hex[:12]}"
        
    if 'email' in doctor_data:
        doctor_data['email'] = doctor_data['email'].strip().lower()
        
    doctors[doctor_data['id']] = doctor_data
    return doctor_data


# --- APPOINTMENT REPOSITORY LAYER ---

def create_appointment(appointment_data):
    """
    Create a new appointment in local storage.
    Generates a unique ID and appends to the appointments list.
    """
    if 'id' not in appointment_data or not appointment_data['id']:
        appointment_data['id'] = f"apt_{uuid.uuid4().hex[:12]}"
    
    # Store reference ids and other attributes
    appointments.append(appointment_data)
    return appointment_data

def get_appointments_for_patient(patient_id):
    """Retrieve all appointments for a patient, ordered by date."""
    user_appointments = [apt for apt in appointments if apt.get('patient_id') == patient_id]
    # Sort by date (newest/upcoming or chronological - let's sort chronologically for upcoming schedules)
    return sorted(user_appointments, key=lambda x: (x.get('date', ''), x.get('time', '')))

def get_appointments_for_doctor(doctor_id):
    """Retrieve all appointments for a doctor, ordered by date."""
    doc_appointments = [apt for apt in appointments if apt.get('doctor_id') == doctor_id]
    return sorted(doc_appointments, key=lambda x: (x.get('date', ''), x.get('time', '')))

def get_appointment_by_id(appointment_id):
    """Retrieve an appointment by its ID."""
    for apt in appointments:
        if apt.get('id') == appointment_id:
            return apt
    return None


# --- DIAGNOSIS REPORT REPOSITORY LAYER ---

def save_diagnosis_report(report_data):
    """
    Create a new diagnosis report in local storage.
    Generates a unique ID and appends to the diagnosis_reports list.
    """
    if 'id' not in report_data or not report_data['id']:
        report_data['id'] = f"diag_{uuid.uuid4().hex[:12]}"
        
    diagnosis_reports.append(report_data)
    return report_data

def get_reports_for_patient(patient_id):
    """Retrieve all diagnosis reports for a specific patient."""
    user_reports = [rep for rep in diagnosis_reports if rep.get('patient_id') == patient_id]
    return sorted(user_reports, key=lambda x: x.get('created_at', ''), reverse=True)

def get_reports_for_doctor(doctor_id):
    """Retrieve all diagnosis reports written by a specific doctor."""
    doc_reports = [rep for rep in diagnosis_reports if rep.get('doctor_id') == doctor_id]
    return sorted(doc_reports, key=lambda x: x.get('created_at', ''), reverse=True)

def get_report_by_id(report_id):
    """Retrieve a diagnosis report by its ID."""
    for rep in diagnosis_reports:
        if rep.get('id') == report_id:
            return rep
    return None
