// Al Zainab Science Academy - Custom JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initAutoDismissAlerts();
    initFormValidations();
    initMarksCalculator();
    initPrintFunctions();
    initDashboardCharts();
    initResponsiveTables();
    initSmoothScrolling();
});

// Auto-dismiss alerts after 5 seconds
function initAutoDismissAlerts() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

// Form validation enhancements
function initFormValidations() {
    // Real-time form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, select, textarea');
        
        inputs.forEach(input => {
            // Add real-time validation feedback
            input.addEventListener('blur', function() {
                validateField(this);
            });
            
            // Clear validation on input
            input.addEventListener('input', function() {
                clearValidation(this);
            });
        });
    });

    // Password strength indicator
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(input => {
        input.addEventListener('input', function() {
            checkPasswordStrength(this);
        });
    });
}

// Field validation function
function validateField(field) {
    const value = field.value.trim();
    const feedback = field.parentNode.querySelector('.invalid-feedback');
    
    if (field.hasAttribute('required') && !value) {
        setInvalid(field, 'This field is required.');
        return false;
    }
    
    if (field.type === 'email' && value) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(value)) {
            setInvalid(field, 'Please enter a valid email address.');
            return false;
        }
    }
    
    if (field.type === 'tel' && value) {
        const phoneRegex = /^[\+]?[0-9\s\-\(\)]{10,}$/;
        if (!phoneRegex.test(value)) {
            setInvalid(field, 'Please enter a valid phone number.');
            return false;
        }
    }
    
    setValid(field);
    return true;
}

function setInvalid(field, message) {
    field.classList.add('is-invalid');
    field.classList.remove('is-valid');
    
    let feedback = field.parentNode.querySelector('.invalid-feedback');
    if (!feedback) {
        feedback = document.createElement('div');
        feedback.className = 'invalid-feedback';
        field.parentNode.appendChild(feedback);
    }
    feedback.textContent = message;
}

function setValid(field) {
    field.classList.add('is-valid');
    field.classList.remove('is-invalid');
}

function clearValidation(field) {
    field.classList.remove('is-invalid', 'is-valid');
}

// Password strength checker
function checkPasswordStrength(passwordField) {
    const password = passwordField.value;
    const strengthIndicator = document.getElementById('password-strength') || createPasswordStrengthIndicator(passwordField);
    
    if (password.length === 0) {
        strengthIndicator.innerHTML = '';
        return;
    }
    
    let strength = 0;
    let feedback = '';
    
    // Length check
    if (password.length >= 8) strength++;
    else feedback = 'Password should be at least 8 characters long. ';
    
    // Complexity checks
    if (/[a-z]/.test(password)) strength++;
    if (/[A-Z]/.test(password)) strength++;
    if (/[0-9]/.test(password)) strength++;
    if (/[^A-Za-z0-9]/.test(password)) strength++;
    
    const strengthText = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'][strength];
    const strengthClass = ['danger', 'danger', 'warning', 'info', 'success'][strength];
    
    strengthIndicator.innerHTML = `
        <div class="progress mt-1" style="height: 5px;">
            <div class="progress-bar bg-${strengthClass}" style="width: ${strength * 25}%"></div>
        </div>
        <small class="text-${strengthClass}">Strength: ${strengthText}</small>
        ${feedback ? `<small class="text-muted d-block">${feedback}</small>` : ''}
    `;
}

function createPasswordStrengthIndicator(passwordField) {
    const indicator = document.createElement('div');
    indicator.id = 'password-strength';
    indicator.className = 'mt-1';
    passwordField.parentNode.appendChild(indicator);
    return indicator;
}

// Marks calculation system
function initMarksCalculator() {
    const marksInputs = document.querySelectorAll('.marks-obtained, .total-marks');
    
    marksInputs.forEach(input => {
        input.addEventListener('input', function() {
            calculateStudentMarks(this);
        });
    });
}

function calculateStudentMarks(changedInput) {
    const studentId = changedInput.dataset.student;
    const subjectIndex = changedInput.dataset.subject;
    
    const obtainedInput = document.querySelector(`.marks-obtained[data-student="${studentId}"][data-subject="${subjectIndex}"]`);
    const totalInput = document.querySelector(`.total-marks[data-student="${studentId}"][data-subject="${subjectIndex}"]`);
    
    const obtained = parseFloat(obtainedInput.value) || 0;
    const total = parseFloat(totalInput.value) || 0;
    
    let percentage = 0;
    if (total > 0) {
        percentage = (obtained / total) * 100;
    }
    
    const grade = calculateGrade(percentage);
    
    // Update display
    const percentageCell = document.getElementById(`percentage_${studentId}_${subjectIndex}`);
    const gradeCell = document.getElementById(`grade_${studentId}_${subjectIndex}`);
    
    if (percentageCell) percentageCell.textContent = percentage.toFixed(2) + '%';
    if (gradeCell) gradeCell.textContent = grade;
    
    // Update student totals
    updateStudentTotals(studentId);
}

function calculateGrade(percentage) {
    // This should match the server-side grade calculation
    if (percentage >= 90) return 'A+';
    if (percentage >= 80) return 'A';
    if (percentage >= 70) return 'B';
    if (percentage >= 60) return 'C';
    if (percentage >= 50) return 'D';
    return 'F';
}

function updateStudentTotals(studentId) {
    let totalObtained = 0;
    let totalMarks = 0;
    
    const obtainedInputs = document.querySelectorAll(`.marks-obtained[data-student="${studentId}"]`);
    const totalInputs = document.querySelectorAll(`.total-marks[data-student="${studentId}"]`);
    
    obtainedInputs.forEach(input => {
        totalObtained += parseFloat(input.value) || 0;
    });
    
    totalInputs.forEach(input => {
        totalMarks += parseFloat(input.value) || 0;
    });
    
    const overallPercentage = totalMarks > 0 ? (totalObtained / totalMarks) * 100 : 0;
    const overallGrade = calculateGrade(overallPercentage);
    
    // Update totals display
    const totalObtainedElem = document.getElementById(`total_obtained_${studentId}`);
    const totalMarksElem = document.getElementById(`total_marks_${studentId}`);
    const overallPercentageElem = document.getElementById(`overall_percentage_${studentId}`);
    const overallGradeElem = document.getElementById(`overall_grade_${studentId}`);
    
    if (totalObtainedElem) totalObtainedElem.textContent = totalObtained.toFixed(2);
    if (totalMarksElem) totalMarksElem.textContent = totalMarks.toFixed(2);
    if (overallPercentageElem) overallPercentageElem.textContent = overallPercentage.toFixed(2) + '%';
    if (overallGradeElem) overallGradeElem.textContent = overallGrade;
}

// Print functionality
function initPrintFunctions() {
    // Add print buttons dynamically
    const printButtons = document.querySelectorAll('[data-print]');
    printButtons.forEach(button => {
        button.addEventListener('click', function() {
            const target = this.dataset.print;
            printElement(target);
        });
    });
    
    // Global print function
    window.printResult = function(rollNumber) {
        const originalTitle = document.title;
        document.title = `Result - ${rollNumber} - Al Zainab Science Academy`;
        window.print();
        document.title = originalTitle;
    };
}

function printElement(elementId) {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    const originalContents = document.body.innerHTML;
    const printContents = element.innerHTML;
    
    document.body.innerHTML = printContents;
    window.print();
    document.body.innerHTML = originalContents;
    
    // Refresh the page to restore functionality
    location.reload();
}

// Dashboard charts (simple implementation)
function initDashboardCharts() {
    // Check if we're on a dashboard page
    if (!document.querySelector('.dashboard-stats')) return;
    
    // Simple progress bar animations
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(bar => {
        const width = bar.style.width;
        bar.style.width = '0';
        setTimeout(() => {
            bar.style.transition = 'width 1s ease-in-out';
            bar.style.width = width;
        }, 100);
    });
}

// Responsive tables
function initResponsiveTables() {
    const tables = document.querySelectorAll('table');
    tables.forEach(table => {
        if (table.offsetWidth > table.parentNode.offsetWidth) {
            table.parentNode.classList.add('table-responsive');
        }
    });
}

// Smooth scrolling
function initSmoothScrolling() {
    const links = document.querySelectorAll('a[href^="#"]');
    links.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Search and filter functionality
function initSearchFilter() {
    const searchInputs = document.querySelectorAll('[data-search]');
    searchInputs.forEach(input => {
        input.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const target = this.dataset.search;
            const items = document.querySelectorAll(target);
            
            items.forEach(item => {
                const text = item.textContent.toLowerCase();
                if (text.includes(searchTerm)) {
                    item.style.display = '';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    });
}

// Modal enhancements
function initModalEnhancements() {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.addEventListener('show.bs.modal', function() {
            // Add loading state if needed
            const form = this.querySelector('form');
            if (form) {
                const submitBtn = form.querySelector('button[type="submit"]');
                if (submitBtn) {
                    form.addEventListener('submit', function() {
                        submitBtn.innerHTML = '<span class="loading"></span> Processing...';
                        submitBtn.disabled = true;
                    });
                }
            }
        });
        
        modal.addEventListener('hidden.bs.modal', function() {
            // Reset form when modal closes
            const form = this.querySelector('form');
            if (form) {
                form.reset();
                const submitBtn = form.querySelector('button[type="submit"]');
                if (submitBtn) {
                    submitBtn.innerHTML = submitBtn.dataset.originalText || submitBtn.textContent;
                    submitBtn.disabled = false;
                }
            }
        });
    });
}

// Date validation
function validateDate(dateString) {
    const regex = /^(0[1-9]|[12][0-9]|3[01])\/(0[1-9]|1[0-2])\/\d{4}$/;
    if (!regex.test(dateString)) return false;
    
    const parts = dateString.split('/');
    const day = parseInt(parts[0], 10);
    const month = parseInt(parts[1], 10);
    const year = parseInt(parts[2], 10);
    
    const date = new Date(year, month - 1, day);
    return date.getDate() === day && date.getMonth() === month - 1 && date.getFullYear() === year;
}

// Number formatting
function formatNumber(num, decimals = 2) {
    return parseFloat(num).toFixed(decimals);
}

// Debounce function for performance
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export functions for global use
window.AcademyUtils = {
    calculateGrade,
    formatNumber,
    validateDate,
    debounce,
    printResult: window.printResult
};

// Initialize all when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAll);
} else {
    initAll();
}

function initAll() {
    initAutoDismissAlerts();
    initFormValidations();
    initMarksCalculator();
    initPrintFunctions();
    initDashboardCharts();
    initResponsiveTables();
    initSmoothScrolling();
    initSearchFilter();
    initModalEnhancements();
}

// Error handling
window.addEventListener('error', function(e) {
    console.error('Application error:', e.error);
});

// Online/Offline detection
window.addEventListener('online', function() {
    showNotification('Connection restored', 'success');
});

window.addEventListener('offline', function() {
    showNotification('You are currently offline', 'warning');
});

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}