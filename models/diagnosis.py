from datetime import datetime
from models import storage

def create_diagnosis_report(appointment_id, doctor_id, patient_id, diagnosis, prescription, attachment_name=None):
    """
    Creates a new diagnosis report and associates it with the patient and appointment.
    Also transitions the appointment status to 'Completed'.
    """
    doctor = storage.get_doctor_by_id(doctor_id)
    patient = storage.get_patient_by_id(patient_id)
    appt = storage.get_appointment_by_id(appointment_id)

    if not doctor:
        return None, "Doctor not found."
    if not patient:
        return None, "Patient not found."
    if not appt:
        return None, "Associated appointment not found."

    # Verify doctor owns this appointment
    if appt.get('doctor_id') != doctor_id:
        return None, "You are not authorized to diagnose for this appointment."

    report_data = {
        'appointment_id': appointment_id,
        'appointment_date': appt.get('date'),
        'doctor_id': doctor_id,
        'doctor_name': doctor.get('name'),
        'doctor_specialty': doctor.get('specialty'),
        'patient_id': patient_id,
        'patient_name': patient.get('name'),
        'diagnosis': diagnosis.strip(),
        'prescription': prescription.strip() if prescription else '',
        'attachment_name': attachment_name, # simulated local file name or object key
        'created_at': datetime.now().isoformat()
    }

    # Save report
    new_report = storage.save_diagnosis_report(report_data)

    # Complete the appointment
    appt['status'] = 'Completed'

    return new_report, None
