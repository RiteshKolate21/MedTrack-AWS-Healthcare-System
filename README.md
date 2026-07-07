# MedTrack - AWS Cloud Enabled Healthcare Management System

MedTrack is a production-quality, responsive Flask web application designed to manage doctor schedules, patient consultations, appointment booking, and diagnostic medical histories. 

This repository represents **Milestone 1 (Local Development)**, using an in-memory data store with repository structures that mirror AWS DynamoDB's NoSQL design. This ensures a clean and seamless cloud transition in Milestone 2.

---

## Features

- **Dual Portal Access:** Integrated login switcher for Patients and Doctors.
- **Patient Registration:** Dynamic input validation and secure salt-based password hashing.
- **Doctor Seeding:** Seeded specialist physician accounts automatically initialized on application launch.
- **Dynamic Dashboards:**
  - **Patient:** Summarizes metrics, upcoming consultations, and clinical diagnosis reports.
  - **Doctor:** Active patient checklist queue, treatment logs, and a searchable patients catalog.
- **Interactive Scheduling:** Patient appointment booking engine with slot validations.
- **Clinical Diagnosis Uploads:** Doctors can draft diagnostic findings, issue prescriptions, and upload simulated laboratory report attachments.
- **Interactive UI:** A Cyan/Blue and Slate-Navy theme built on Bootstrap 5 with responsive layouts and hover micro-animations.

---

## Project Folder Structure

```text
MedTrack/
├── app.py                     # Main application entry point & routing map
├── requirements.txt           # Python application dependencies
├── README.md                  # Comprehensive project documentation
├── .gitignore                 # Standard Python VCS exclusions
├── data/
│   └── sample_data.py         # Seeds default doctor accounts
├── models/
│   ├── storage.py             # In-memory NoSQL storage and data-access layers
│   ├── auth.py                # Salt-based password validations and role decorators
│   ├── appointment.py         # Scheduling business rules and cancellation logic
│   └── diagnosis.py           # Medical diagnostic findings generation logic
├── utils/
│   ├── helpers.py             # Friendly date, time, and datetime formatting filters
│   └── validation.py          # Email regex and password strength checks
├── static/
│   ├── css/
│   │   └── style.css          # Core custom styles, animations, and variables
│   └── js/
│   │   └── script.js          # Password strength meters, auto-dismiss alerts
└── templates/
    ├── base.html              # Core layout wrapper with responsive navbar & sidebar
    ├── index.html             # Homepage landing with call-to-actions
    ├── login.html             # Toggleable role-based login form
    ├── register.html          # Patient register form with strength indicators
    ├── dashboard.html         # Fallback router landing
    ├── patient_dashboard.html # Patient metrics, upcoming events & quick-actions
    ├── doctor_dashboard.html  # Patient consultations queue & diagnostic actions
    ├── appointment.html       # Doctor selector and scheduling page
    ├── medical_history.html   # Log of previous checkups and diagnosis timeline
    ├── upload_diagnosis.html  # Doctor's treatment notes & file attachment form
    ├── view_reports.html      # Patient clinical report files download page
    ├── about.html             # Technology details and cloud migration path
    ├── contact.html           # Feedback/support message portal
    └── 404.html               # Themed path not found page
```

---

## Installation & Setup

Ensure you have Python 3.12+ installed. Follow these commands:

### 1. Clone or Move to Workspace
Open a terminal in the project directory:
```bash
cd MedTrack
```

### 2. Create Virtual Environment
```bash
python -m venv venv
```

### 3. Activate Virtual Environment
- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (CMD):**
  ```cmd
  .\venv\Scripts\activate.bat
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Launch Application
```bash
python app.py
```
The server will start on `http://127.0.0.1:5000/`. Open this link in your web browser.

---

## Pre-seeded Credentials

To test doctor capabilities immediately, use one of the pre-seeded doctor credentials:

| Doctor Name | Email Address | Password | Specialty |
| :--- | :--- | :--- | :--- |
| **Dr. Sarah Smith** | `doctor.smith@medtrack.com` | `DoctorPass123!` | Cardiology |
| **Dr. Robert Jones** | `doctor.jones@medtrack.com` | `DoctorPass123!` | Pediatrics |
| **Dr. Elena Williams** | `doctor.williams@medtrack.com` | `DoctorPass123!` | General Medicine |

---

## Future AWS Migration Plan

The system has been architected with a decoupled **Repository Layer** in `models/storage.py` that abstracts all database transactions. This makes migrating the application database to AWS DynamoDB simple.

```mermaid
graph TD
    A[Flask Routes in app.py] --> B[Repository Interfaces in storage.py]
    B -->|Milestone 1| C[In-Memory Dicts & Lists]
    B -->|Milestone 2| D[AWS DynamoDB via boto3 SDK]
    E[Diagnosis Attachment Uploads] -->|Milestone 2| F[AWS S3 Bucket Object Storage]
```

### Steps for Milestone 2 Transition:
1. **DynamoDB Table Design:**
   - **MedTrack-Patients:** Partition Key `id` (string), Global Secondary Index on `email`.
   - **MedTrack-Doctors:** Partition Key `id` (string), Global Secondary Index on `email`.
   - **MedTrack-Appointments:** Partition Key `id` (string), Global Secondary Index on `patient_id` or `doctor_id` for quick dashboard queries.
   - **MedTrack-DiagnosisReports:** Partition Key `id` (string), Global Secondary Index on `patient_id`.

2. **Code Swapping (Minimal Impact):**
   - Inside `models/storage.py`, we will replace python lists/dictionaries lookup code with `boto3` database commands (e.g. `put_item`, `get_item`, `query`, or `scan`).
   - The route logic in `app.py` remains completely untouched, as it interacts solely with the repository wrappers.

3. **S3 File Uploads:**
   - Update `app.route('/diagnosis/upload/<appointment_id>')` to upload files directly to an AWS S3 bucket.
   - Store the resulting S3 object URL in the patient's diagnostic record in DynamoDB.

---

## Screenshots Section

*(Screenshots will be captured and added during local execution)*
- **Patient Dashboard & Timeline:** Clear timeline of medical logs and diagnostics.
- **Interactive Scheduler:** Clean calendar and slot reservations.
- **Doctor Consult Queue:** Interactive cards displaying waiting patient summaries.
