import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from models import storage, auth, appointment, diagnosis
from data.sample_data import seed_data
from utils import validation, helpers

app = Flask(__name__)
# Secure secret key for sessions
app.secret_key = os.environ.get('SECRET_KEY', 'medtrack-super-secret-key-10928374')

# Initialize sample data (doctors)
seed_data()

# Register template filters
app.jinja_env.filters['datetime_format'] = helpers.format_iso_datetime
app.jinja_env.filters['date_format'] = helpers.format_date_friendly
app.jinja_env.filters['time_format'] = helpers.format_time_friendly

# Inject all doctors into templates globally (useful for navigation headers, etc.)
@app.context_processor
def inject_global_data():
    return {
        'session_role': session.get('role'),
        'session_name': session.get('name'),
        'session_user_id': session.get('user_id')
    }

# Custom 404 handler
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

# --- PUBLIC ROUTES ---

@app.route('/')
def index():
    """MedTrack Home Page."""
    return render_template('index.html')

@app.route('/about')
def about():
    """About Page."""
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact Form Route."""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')

        missing = validation.validate_required_fields(request.form, ['name', 'email', 'subject', 'message'])
        if missing:
            flash(f"Required fields missing: {', '.join(missing)}", 'danger')
            return render_template('contact.html', form_data=request.form)

        if not validation.validate_email(email):
            flash("Please enter a valid email address.", 'danger')
            return render_template('contact.html', form_data=request.form)

        # In local mode, simulate message sending success
        flash("Thank you! Your message has been sent successfully. We will get back to you shortly.", "success")
        return redirect(url_for('contact'))

    return render_template('contact.html')


# --- AUTHENTICATION ROUTES ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Patient Registration."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        phone = request.form.get('phone')
        dob = request.form.get('dob')
        gender = request.form.get('gender')

        # Validate required fields
        required = ['name', 'email', 'password', 'confirm_password', 'phone', 'dob', 'gender']
        missing = validation.validate_required_fields(request.form, required)
        if missing:
            flash(f"Missing required fields: {', '.join(missing)}", 'danger')
            return render_template('register.html', form_data=request.form)

        # Validate email
        if not validation.validate_email(email):
            flash("Invalid email format.", 'danger')
            return render_template('register.html', form_data=request.form)

        # Validate passwords match
        if password != confirm_password:
            flash("Passwords do not match.", 'danger')
            return render_template('register.html', form_data=request.form)

        # Validate password strength
        is_strong, password_msg = validation.validate_password(password)
        if not is_strong:
            flash(password_msg, 'danger')
            return render_template('register.html', form_data=request.form)

        # Attempt to register
        patient, err = auth.register_patient(name, email, password, phone, dob, gender)
        if err:
            flash(err, 'danger')
            return render_template('register.html', form_data=request.form)

        flash("Registration successful! Please login below.", "success")
        return redirect(url_for('login', role='patient'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Unified login for both Patients and Doctors."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    # Allow passing pre-selected role in query string
    selected_role = request.args.get('role', 'patient')

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'patient')

        missing = validation.validate_required_fields(request.form, ['email', 'password', 'role'])
        if missing:
            flash(f"Missing required fields: {', '.join(missing)}", 'danger')
            return render_template('login.html', selected_role=role)

        # Authenticate user
        user = auth.authenticate_user(email, password, role)
        if not user:
            flash("Invalid email or password.", 'danger')
            return render_template('login.html', selected_role=role)

        # Populate Flask Session
        session['user_id'] = user['id']
        session['email'] = user['email']
        session['name'] = user['name']
        session['role'] = user['role']

        flash(f"Welcome back, {user['name']}!", 'success')
        return redirect(url_for('dashboard'))

    return render_template('login.html', selected_role=selected_role)

@app.route('/logout')
def logout():
    """Logs out current user and clears session."""
    session.clear()
    flash("You have been successfully logged out.", "success")
    return redirect(url_for('login'))


# --- SECURED ROUTES ---

@app.route('/dashboard')
@auth.login_required
def dashboard():
    """General dashboard router that redirects based on user role."""
    if session.get('role') == 'patient':
        return redirect(url_for('patient_dashboard'))
    elif session.get('role') == 'doctor':
        return redirect(url_for('doctor_dashboard'))
    else:
        session.clear()
        return redirect(url_for('login'))

@app.route('/dashboard/patient')
@auth.patient_required
def patient_dashboard():
    """Patient Dashboard showing stats and recent appointments/reports."""
    patient_id = session['user_id']
    patient_info = storage.get_patient_by_id(patient_id)
    
    appts = storage.get_appointments_for_patient(patient_id)
    reports = storage.get_reports_for_patient(patient_id)

    # Separate upcoming and past appointments
    from datetime import datetime
    today = datetime.today().date()
    upcoming = []
    past = []
    for appt in appts:
        try:
            appt_date = datetime.strptime(appt['date'], "%Y-%m-%d").date()
            # If scheduled and today or in the future
            if appt['status'] == 'Scheduled' and appt_date >= today:
                upcoming.append(appt)
            else:
                past.append(appt)
        except ValueError:
            past.append(appt)

    return render_template(
        'patient_dashboard.html',
        patient=patient_info,
        upcoming_appointments=upcoming,
        past_appointments=past,
        reports=reports
    )

@app.route('/dashboard/doctor')
@auth.doctor_required
def doctor_dashboard():
    """Doctor Dashboard showing pending schedule and patient list."""
    doctor_id = session['user_id']
    doctor_info = storage.get_doctor_by_id(doctor_id)
    
    appts = storage.get_appointments_for_doctor(doctor_id)
    reports = storage.get_reports_for_doctor(doctor_id)

    # Separate scheduled and past/completed appointments
    scheduled = [a for a in appts if a['status'] == 'Scheduled']
    completed = [a for a in appts if a['status'] == 'Completed']
    cancelled = [a for a in appts if a['status'] == 'Cancelled']

    # Generate patient list for the doctor based on appointments
    patient_ids_seen = set()
    patients_list = []
    for a in appts:
        pid = a['patient_id']
        if pid not in patient_ids_seen:
            patient_ids_seen.add(pid)
            p = storage.get_patient_by_id(pid)
            if p:
                patients_list.append(p)

    return render_template(
        'doctor_dashboard.html',
        doctor=doctor_info,
        scheduled_appointments=scheduled,
        completed_appointments=completed,
        cancelled_appointments=cancelled,
        patients=patients_list,
        reports=reports
    )

@app.route('/appointment/book', methods=['GET', 'POST'])
@auth.patient_required
def book_appointment():
    """Book a new appointment."""
    patient_id = session['user_id']
    all_doctors = storage.get_all_doctors()

    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id')
        appt_date = request.form.get('date')
        appt_time = request.form.get('time')
        symptoms = request.form.get('symptoms')

        required = ['doctor_id', 'date', 'time']
        missing = validation.validate_required_fields(request.form, required)
        if missing:
            flash(f"Missing required fields: {', '.join(missing)}", 'danger')
            return render_template('appointment.html', doctors=all_doctors, form_data=request.form)

        # Book appointment
        appt, err = appointment.book_appointment(patient_id, doctor_id, appt_date, appt_time, symptoms)
        if err:
            flash(err, 'danger')
            return render_template('appointment.html', doctors=all_doctors, form_data=request.form)

        flash("Appointment booked successfully!", 'success')
        return redirect(url_for('patient_dashboard'))

    # Prefill doctor if doctor_id passed in query string
    prefilled_doc_id = request.args.get('doctor_id', '')

    return render_template('appointment.html', doctors=all_doctors, prefilled_doc_id=prefilled_doc_id)

@app.route('/appointment/cancel/<appointment_id>', methods=['POST'])
@auth.login_required
def cancel_appointment(appointment_id):
    """Cancels a scheduled appointment."""
    success, msg = appointment.cancel_appointment(appointment_id, session['user_id'], session['role'])
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('dashboard'))

@app.route('/medical-history')
@auth.patient_required
def medical_history():
    """Display patient's previous appointments, treatments, and medical records."""
    patient_id = session['user_id']
    appts = storage.get_appointments_for_patient(patient_id)
    reports = storage.get_reports_for_patient(patient_id)

    # Sort historical appointments (completed/cancelled, or past dates)
    return render_template('medical_history.html', appointments=appts, reports=reports)

@app.route('/diagnosis/upload/<appointment_id>', methods=['GET', 'POST'])
@auth.doctor_required
def upload_diagnosis(appointment_id):
    """Allows doctor to upload diagnosis notes and attach prescriptions."""
    doctor_id = session['user_id']
    appt = storage.get_appointment_by_id(appointment_id)

    if not appt:
        flash("Appointment not found.", "danger")
        return redirect(url_for('doctor_dashboard'))

    if appt.get('doctor_id') != doctor_id:
        flash("Access Denied: You are not assigned to this appointment.", "danger")
        return redirect(url_for('doctor_dashboard'))

    if appt.get('status') != 'Scheduled':
        flash(f"Diagnosis cannot be uploaded for an appointment with status: {appt.get('status')}", "warning")
        return redirect(url_for('doctor_dashboard'))

    patient = storage.get_patient_by_id(appt['patient_id'])

    if request.method == 'POST':
        diag_notes = request.form.get('diagnosis')
        prescription = request.form.get('prescription')
        
        # Simulated attachment parsing
        file = request.files.get('report_file')
        attachment_name = None
        if file and file.filename:
            # We don't save to real disk in local memory-only mode to prevent directory cluttering,
            # but we simulate storing the filename. If desired, we can store it in database dictionary.
            attachment_name = file.filename

        missing = validation.validate_required_fields(request.form, ['diagnosis'])
        if missing:
            flash("Diagnosis findings are required.", 'danger')
            return render_template('upload_diagnosis.html', appointment=appt, patient=patient)

        # Create report
        report, err = diagnosis.create_diagnosis_report(
            appointment_id=appointment_id,
            doctor_id=doctor_id,
            patient_id=appt['patient_id'],
            diagnosis=diag_notes,
            prescription=prescription,
            attachment_name=attachment_name
        )

        if err:
            flash(err, 'danger')
            return render_template('upload_diagnosis.html', appointment=appt, patient=patient)

        flash("Diagnosis report uploaded and saved successfully!", 'success')
        return redirect(url_for('doctor_dashboard'))

    return render_template('upload_diagnosis.html', appointment=appt, patient=patient)

@app.route('/reports')
@auth.patient_required
def view_reports():
    """View diagnosis reports/records as a patient."""
    patient_id = session['user_id']
    reports = storage.get_reports_for_patient(patient_id)
    return render_template('view_reports.html', reports=reports)


if __name__ == '__main__':
    # Running locally in debug mode
    app.run(host='127.0.0.1', port=5000, debug=True)
