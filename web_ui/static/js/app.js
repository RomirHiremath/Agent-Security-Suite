// AgenticSentryKit Web UI JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize file upload drag and drop
    initFileUpload();
    
    // Initialize form validation
    initFormValidation();
    
    // Initialize interactive elements
    initInteractiveElements();
});

function initFileUpload() {
    const fileInput = document.getElementById('file');
    const uploadArea = document.querySelector('.file-upload-area');
    
    if (fileInput && uploadArea) {
        // Drag and drop functionality
        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                updateFileDisplay(files[0]);
            }
        });
        
        // File input change
        fileInput.addEventListener('change', function(e) {
            if (e.target.files.length > 0) {
                updateFileDisplay(e.target.files[0]);
            }
        });
    }
}

function updateFileDisplay(file) {
    const fileName = document.querySelector('.file-name');
    if (fileName) {
        fileName.textContent = file.name;
        fileName.style.display = 'block';
    }
}

function initFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

function initInteractiveElements() {
    // Add click handlers for collapsible sections
    const collapsibleElements = document.querySelectorAll('[data-bs-toggle="collapse"]');
    collapsibleElements.forEach(element => {
        element.addEventListener('click', function() {
            const target = document.querySelector(this.getAttribute('data-bs-target'));
            if (target) {
                target.classList.toggle('show');
            }
        });
    });
    
    // Add copy to clipboard functionality
    const copyButtons = document.querySelectorAll('.copy-btn');
    copyButtons.forEach(button => {
        button.addEventListener('click', function() {
            const text = this.getAttribute('data-copy');
            navigator.clipboard.writeText(text).then(() => {
                showToast('Copied to clipboard!', 'success');
            });
        });
    });
}

function showToast(message, type = 'info') {
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    // Add to toast container
    let toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }
    
    toastContainer.appendChild(toast);
    
    // Show toast
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove from DOM after hiding
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}

// Utility functions
function formatRiskScore(score) {
    if (score >= 70) return { class: 'text-danger', label: 'High Risk' };
    if (score >= 40) return { class: 'text-warning', label: 'Medium Risk' };
    return { class: 'text-success', label: 'Low Risk' };
}

function formatSeverity(severity) {
    const severityMap = {
        'critical': { class: 'danger', icon: 'fas fa-exclamation-triangle' },
        'high': { class: 'warning', icon: 'fas fa-exclamation-circle' },
        'medium': { class: 'info', icon: 'fas fa-info-circle' },
        'low': { class: 'secondary', icon: 'fas fa-info' }
    };
    return severityMap[severity] || { class: 'secondary', icon: 'fas fa-question' };
}

// API functions
async function analyzeData(data) {
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Error analyzing data:', error);
        throw error;
    }
}

// Form helpers
function validateJSON(jsonString) {
    try {
        JSON.parse(jsonString);
        return true;
    } catch (e) {
        return false;
    }
}

function formatJSON(obj) {
    return JSON.stringify(obj, null, 2);
}

// Export functions for global use
window.AgenticSentryKit = {
    showToast,
    formatRiskScore,
    formatSeverity,
    analyzeData,
    validateJSON,
    formatJSON
};
