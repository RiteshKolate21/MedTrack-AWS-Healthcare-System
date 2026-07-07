from werkzeug.security import generate_password_hash
from models import storage

def seed_data():
    """
    Seeds sample doctor data into the system.
    This runs at application startup to ensure we have doctor accounts available
    for role-based authentication and bookings.
    """
    # Only seed if no doctors are currently in the system
    if storage.get_all_doctors():
        return

    sample_doctors = [
        {
            'name': 'Dr. Sarah Smith',
            'email': 'doctor.smith@medtrack.com',
            'password_hash': generate_password_hash('DoctorPass123!'),
            'phone': '555-0101',
            'specialty': 'Cardiology',
            'gender': 'Female',
            'bio': 'Board-certified cardiologist with over 12 years of experience specializing in cardiovascular health and prevention.',
            'role': 'doctor'
        },
        {
            'name': 'Dr. Robert Jones',
            'email': 'doctor.jones@medtrack.com',
            'password_hash': generate_password_hash('DoctorPass123!'),
            'phone': '555-0102',
            'specialty': 'Pediatrics',
            'gender': 'Male',
            'bio': 'Compassionate pediatrician dedicated to child healthcare, growth monitoring, and adolescent medicine.',
            'role': 'doctor'
        },
        {
            'name': 'Dr. Elena Williams',
            'email': 'doctor.williams@medtrack.com',
            'password_hash': generate_password_hash('DoctorPass123!'),
            'phone': '555-0103',
            'specialty': 'General Medicine',
            'gender': 'Female',
            'bio': 'Primary care specialist focusing on comprehensive family medicine, routine wellness checkups, and chronic disease management.',
            'role': 'doctor'
        }
    ]

    for doc in sample_doctors:
        storage.save_doctor(doc)

    print(f"Successfully seeded {len(sample_doctors)} doctor accounts.")
