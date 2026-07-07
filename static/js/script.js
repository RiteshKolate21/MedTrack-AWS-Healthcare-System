// MedTrack Web Application Javascript

document.addEventListener('DOMContentLoaded', () => {
    
    // 1. Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            // Check if bootstrap is available for clean closing
            if (typeof bootstrap !== 'undefined' && bootstrap.Alert) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            } else {
                // Fallback fade out
                alert.style.transition = 'opacity 0.5s ease';
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 500);
            }
        }, 5000);
    });

    // 2. Interactive Password Strength Checking for Register form
    const passwordInput = document.getElementById('password');
    const strengthMeter = document.getElementById('password-strength-meter');
    const strengthText = document.getElementById('password-strength-text');
    
    if (passwordInput && strengthMeter && strengthText) {
        passwordInput.addEventListener('input', () => {
            const val = passwordInput.value;
            let score = 0;
            
            if (val.length >= 8) score++;
            if (/[A-Z]/.test(val)) score++;
            if (/[a-z]/.test(val)) score++;
            if (/[0-9]/.test(val)) score++;
            if (/[@_!#$%^&*()<>?/\|}{~:]/.test(val)) score++;
            
            // Map score to UI feedback
            let progressClass = 'bg-danger';
            let feedback = 'Weak';
            let width = '20%';
            
            if (score <= 2) {
                progressClass = 'bg-danger';
                feedback = 'Weak';
                width = `${score * 20}%`;
            } else if (score <= 4) {
                progressClass = 'bg-warning';
                feedback = 'Medium';
                width = `${score * 20}%`;
            } else if (score === 5) {
                progressClass = 'bg-success';
                feedback = 'Strong';
                width = '100%';
            }
            
            // Update meter
            strengthMeter.style.width = width;
            strengthMeter.className = `progress-bar ${progressClass}`;
            strengthText.innerText = `Password Strength: ${feedback}`;
        });
    }

    // 3. Confirm Cancellation of Appointments
    const cancelButtons = document.querySelectorAll('.btn-cancel-appt');
    cancelButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            if (!confirm('Are you sure you want to cancel this appointment? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });

    // 4. Form inputs focus helper (visual animation trigger)
    const inputs = document.querySelectorAll('.form-control, .form-select');
    inputs.forEach(input => {
        input.addEventListener('focus', () => {
            const parent = input.closest('.form-floating') || input.parentElement;
            if (parent) parent.classList.add('focused-input');
        });
        input.addEventListener('blur', () => {
            const parent = input.closest('.form-floating') || input.parentElement;
            if (parent) parent.classList.remove('focused-input');
        });
    });
});
