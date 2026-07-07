from functools import wraps
from flask import session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models import storage

def login_required(f):
    """Decorator to ensure user is logged in."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def patient_required(f):
    """Decorator to ensure the logged-in user is a patient."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        if session.get('role') != 'patient':
            flash('Access Denied: Patient privilege required.', 'danger')
            # Redirect to their appropriate dashboard
            if session.get('role') == 'doctor':
                return redirect(url_for('doctor_dashboard'))
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def doctor_required(f):
    """Decorator to ensure the logged-in user is a doctor."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        if session.get('role') != 'doctor':
            flash('Access Denied: Doctor privilege required.', 'danger')
            # Redirect to their appropriate dashboard
            if session.get('role') == 'patient':
                return redirect(url_for('patient_dashboard'))
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def register_patient(name, email, password, phone, dob, gender):
    """
    Register a new patient.
    Checks for duplicate emails across both patients and doctors.
    Hashes the password and saves the user.
    """
    email_clean = email.strip().lower()
    
    # Check duplicate email
    if storage.get_patient_by_email(email_clean) or storage.get_doctor_by_email(email_clean):
        return None, "Email address is already registered."
        
    password_hash = generate_password_hash(password)
    
    patient_data = {
        'name': name.strip(),
        'email': email_clean,
        'password_hash': password_hash,
        'phone': phone.strip(),
        'dob': dob,
        'gender': gender,
        'role': 'patient'
    }
    
    saved_patient = storage.save_patient(patient_data)
    return saved_patient, None

def authenticate_user(email, password, role):
    """
    Authenticate a user (patient or doctor) using email, password, and expected role.
    Returns the user dict if successful, else None.
    """
    email_clean = email.strip().lower()
    
    if role == 'patient':
        user = storage.get_patient_by_email(email_clean)
    elif role == 'doctor':
        user = storage.get_doctor_by_email(email_clean)
    else:
        return None
        
    if user and check_password_hash(user.get('password_hash', ''), password):
        return user
        
    return None
