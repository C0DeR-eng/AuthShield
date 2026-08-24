/**
 * AuthShield - Frontend UX Script
 * Handles password visibility, visual strength validation, and UI states.
 * NOTE: Actual authentication and brute-force protection are handled server-side.
 */

document.addEventListener('DOMContentLoaded', () => {

    // =========================================================================
    // 1. PASSWORD VISIBILITY TOGGLE
    // =========================================================================
    const toggleButtons = document.querySelectorAll('.toggle-password');
    
    toggleButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const targetId = this.getAttribute('data-target');
            const inputField = document.getElementById(targetId);
            const icon = this.querySelector('i');
            
            if (inputField.type === 'password') {
                inputField.type = 'text';
                icon.classList.remove('fa-eye');
                icon.classList.add('fa-eye-slash');
            } else {
                inputField.type = 'password';
                icon.classList.remove('fa-eye-slash');
                icon.classList.add('fa-eye');
            }
        });
    });

    // =========================================================================
    // 2. REGISTRATION: VISUAL PASSWORD STRENGTH & REQUIREMENTS
    // =========================================================================
    const regPassword = document.getElementById('reg-password');
    const regConfirm = document.getElementById('reg-confirm');
    const matchIndicator = document.getElementById('match-indicator');

    if (regPassword) {
        // Requirement DOM elements
        const reqLen = document.getElementById('req-len');
        const reqUpper = document.getElementById('req-upper');
        const reqLower = document.getElementById('req-lower');
        const reqNum = document.getElementById('req-num');
        const reqSpec = document.getElementById('req-spec');

        // Strength Segments
        const seg1 = document.getElementById('seg-1');
        const seg2 = document.getElementById('seg-2');
        const seg3 = document.getElementById('seg-3');
        const seg4 = document.getElementById('seg-4');
        const segments = [seg1, seg2, seg3, seg4];

        regPassword.addEventListener('input', (e) => {
            const pwd = e.target.value;
            let metCount = 0;

            // Check conditions
            const hasLen = pwd.length >= 8;
            const hasUpper = /[A-Z]/.test(pwd);
            const hasLower = /[a-z]/.test(pwd);
            const hasNum = /[0-9]/.test(pwd);
            const hasSpec = /[^A-Za-z0-9]/.test(pwd);

            // Update UI list
            updateRequirementUI(reqLen, hasLen);
            updateRequirementUI(reqUpper, hasUpper);
            updateRequirementUI(reqLower, hasLower);
            updateRequirementUI(reqNum, hasNum);
            updateRequirementUI(reqSpec, hasSpec);

            // Count met criteria
            if (hasLen) metCount++;
            if (hasUpper) metCount++;
            if (hasLower) metCount++;
            if (hasNum) metCount++;
            if (hasSpec) metCount++;

            // Update segmented strength bar
            updateStrengthBar(metCount, pwd.length);
            
            // Trigger match check if confirm field has text
            if (regConfirm.value.length > 0) {
                checkMatch();
            }
        });

        if (regConfirm) {
            regConfirm.addEventListener('input', checkMatch);
        }

        function updateRequirementUI(element, isMet) {
            const icon = element.querySelector('i');
            if (isMet) {
                element.classList.add('met');
                icon.className = 'fa-solid fa-circle-check';
            } else {
                element.classList.remove('met');
                icon.className = 'fa-solid fa-circle-xmark';
            }
        }

        function updateStrengthBar(count, length) {
            // Reset all
            segments.forEach(seg => {
                seg.className = 'strength-segment';
            });

            if (length === 0) return;

            // Apply classes based on strength
            if (count <= 2) {
                seg1.classList.add('seg-weak');
            } else if (count === 3 || count === 4) {
                seg1.classList.add('seg-medium');
                seg2.classList.add('seg-medium');
                if (count === 4) seg3.classList.add('seg-medium');
            } else if (count === 5) {
                segments.forEach(seg => seg.classList.add('seg-strong'));
            }
        }

        function checkMatch() {
            if (regConfirm.value === '') {
                matchIndicator.textContent = '';
                matchIndicator.className = 'match-text';
                return;
            }

            if (regPassword.value === regConfirm.value) {
                matchIndicator.textContent = '✓ Passwords match';
                matchIndicator.className = 'match-text match-success';
            } else {
                matchIndicator.textContent = '✗ Passwords do not match';
                matchIndicator.className = 'match-text match-error';
            }
        }
    }

// =========================================================================
    // 3. BUTTON LOADING STATE (Submits to Backend)
    // =========================================================================
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', function() {
            // Do NOT use e.preventDefault() here. Allow standard form submission.
            const btn = document.getElementById('login-btn');
            const btnText = btn.querySelector('.btn-text');
            const icon = btn.querySelector('i');
            
            // Visual loading state while waiting for Flask
            btnText.textContent = 'Authenticating...';
            icon.className = 'fa-solid fa-circle-notch fa-spin';
            
            // Note: We don't disable the button immediately, as it can sometimes 
            // interrupt the browser's form submission process.
        });
    }

    const regForm = document.getElementById('register-form');
    if (regForm) {
        regForm.addEventListener('submit', function() {
            const btn = document.getElementById('register-btn');
            const btnText = btn.querySelector('.btn-text');
            const icon = btn.querySelector('i');
            
            btnText.textContent = 'Processing...';
            icon.className = 'fa-solid fa-circle-notch fa-spin';
        });
    }
});