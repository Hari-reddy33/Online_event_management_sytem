/**
 * Online Event Management System - Client Side Logic
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // 1. AUTOMATIC AGE CALCULATION
    const dobInput = document.getElementById('dob');
    const ageInput = document.getElementById('age');

    if (dobInput && ageInput) {
        dobInput.addEventListener('change', function() {
            const birthDate = new Date(this.value);
            const today = new Date();
            
            if (isNaN(birthDate.getTime())) return;

            let age = today.getFullYear() - birthDate.getFullYear();
            const monthDiff = today.getMonth() - birthDate.getMonth();
            
            // Adjust age if birthday hasn't occurred yet this year
            if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
                age--;
            }
            
            // Display age (ensure it's not negative for future dates)
            ageInput.value = age >= 0 ? age : 0;
        });
    }

    // 2. BOOKING FORM & SUCCESS REDIRECTION
    const bookingForm = document.getElementById('bookingForm');
    const confirmBtn = document.getElementById('finalConfirmBtn'); // Inside the Modal

    if (confirmBtn && bookingForm) {
        confirmBtn.addEventListener('click', function() {
            // This triggers the actual form submission after user clicks 'Great, Thank You!'
            bookingForm.submit();
        });
    }

    // 3. ADMIN DASHBOARD: AUTO-SUBMIT VALIDATION
    // Listens for checkbox changes to validate appointments instantly
    const validateChecks = document.querySelectorAll('.validate-check');
    validateChecks.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            if (this.checked) {
                // Optional: Add a confirmation dialog before auto-submitting
                const confirmed = confirm("Are you sure you want to validate this event booking?");
                if (confirmed) {
                    this.closest('form').submit();
                } else {
                    this.checked = false; // Reset if cancelled
                }
            }
        });
    });

    // 4. UI ENHANCEMENT: ACTIVE LINK HIGHLIGHTING
    const currentLocation = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-item');
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentLocation) {
            link.classList.add('active');
        }
    });
});

/**
 * Utility function for radiant notification (Optional)
 */
function showToast(message) {
    console.log("System Notification: " + message);
    // You can integrate a library like Toastr or SweetAlert here for more flair
}