from datetime import datetime
from models import storage

def book_appointment(patient_id, doctor_id, date_str, time_str, symptoms):
    """
    Validates and logs a new appointment in local storage.
    Enriches the appointment with patient and doctor details to support 
    NoSQL / DynamoDB denormalized query patterns.
    """
    # Simple validation of date format and future timing
    try:
        appt_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        today = datetime.today().date()
        if appt_date < today:
            return None, "Appointment date cannot be in the past."
    except ValueError:
        return None, "Invalid date format. Use YYYY-MM-DD."

    patient = storage.get_patient_by_id(patient_id)
    doctor = storage.get_doctor_by_id(doctor_id)

    if not patient:
        return None, "Patient not found."
    if not doctor:
        return None, "Doctor not found."

    appointment_data = {
        'patient_id': patient_id,
        'patient_name': patient.get('name'),
        'patient_email': patient.get('email'),
        'doctor_id': doctor_id,
        'doctor_name': doctor.get('name'),
        'doctor_specialty': doctor.get('specialty'),
        'date': date_str,
        'time': time_str,
        'symptoms': symptoms.strip() if symptoms else '',
        'status': 'Scheduled', # Scheduled, Completed, Cancelled
        'created_at': datetime.now().isoformat()
    }

    new_appt = storage.create_appointment(appointment_data)
    return new_appt, None

def cancel_appointment(appointment_id, user_id, role):
    """
    Cancels an existing appointment.
    Checks ownership (either patient_id or doctor_id must match user_id).
    """
    appt = storage.get_appointment_by_id(appointment_id)
    if not appt:
        return False, "Appointment not found."

    # Security check: Does the appointment belong to the requestor?
    if role == 'patient' and appt.get('patient_id') != user_id:
        return False, "Unauthorized."
    if role == 'doctor' and appt.get('doctor_id') != user_id:
        return False, "Unauthorized."

    appt['status'] = 'Cancelled'
    return True, "Appointment cancelled successfully."
