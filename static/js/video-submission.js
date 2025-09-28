// Video Submission JavaScript
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    loadSubmissionInfo();
});

// Event Listeners
function setupEventListeners() {
    // Form submission
    document.getElementById('video-submission-form').addEventListener('submit', function(e) {
        e.preventDefault();
        showSubmissionModal();
    });
    
    // URL validation
    document.getElementById('video-url').addEventListener('input', function() {
        validateVideoURL(this.value);
    });
}

// Load submission information
async function loadSubmissionInfo() {
    try {
        // This would typically load the prompt and deadline from the server
        // For now, we'll use default values
        const prompt = "Tell us about yourself, your interest in this internship, and why you would be a great fit for our team. Please keep your response to 2-3 minutes and be specific about your relevant experience and skills.";
        document.getElementById('video-prompt-text').textContent = prompt;
        
        // Set deadline (this would come from the server)
        const deadline = new Date();
        deadline.setDate(deadline.getDate() + 7); // 7 days from now
        document.getElementById('deadline-info').textContent = `Please submit your video by ${deadline.toLocaleDateString()} at ${deadline.toLocaleTimeString()}`;
        
    } catch (error) {
        console.error('Error loading submission info:', error);
    }
}

// Validate video URL
function validateVideoURL(url) {
    const urlInput = document.getElementById('video-url');
    const validDomains = ['drive.google.com', 'youtube.com', 'youtu.be', 'vimeo.com', 'dropbox.com'];
    
    if (url) {
        try {
            const urlObj = new URL(url);
            const domain = urlObj.hostname.toLowerCase();
            
            const isValid = validDomains.some(validDomain => 
                domain.includes(validDomain)
            );
            
            if (isValid) {
                urlInput.classList.remove('is-invalid');
                urlInput.classList.add('is-valid');
            } else {
                urlInput.classList.remove('is-valid');
                urlInput.classList.add('is-invalid');
            }
        } catch (e) {
            urlInput.classList.remove('is-valid');
            urlInput.classList.add('is-invalid');
        }
    } else {
        urlInput.classList.remove('is-valid', 'is-invalid');
    }
}

// Show submission confirmation modal
function showSubmissionModal() {
    const email = document.getElementById('candidate-email').value;
    const videoUrl = document.getElementById('video-url').value;
    
    // Validate form
    if (!email || !videoUrl) {
        showAlert('Please fill in all required fields', 'warning');
        return;
    }
    
    // Validate email format
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        showAlert('Please enter a valid email address', 'warning');
        return;
    }
    
    // Validate video URL
    if (!document.getElementById('video-url').classList.contains('is-valid')) {
        showAlert('Please enter a valid Google Drive public link or other supported platform URL', 'warning');
        return;
    }
    
    // Show confirmation modal
    document.getElementById('confirm-url').textContent = videoUrl;
    const modal = new bootstrap.Modal(document.getElementById('submissionModal'));
    modal.show();
}

// Submit video
async function submitVideo() {
    const email = document.getElementById('candidate-email').value;
    const videoUrl = document.getElementById('video-url').value;
    
    // Close confirmation modal
    const modal = bootstrap.Modal.getInstance(document.getElementById('submissionModal'));
    modal.hide();
    
    // Show loading modal
    const loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
    loadingModal.show();
    
    try {
        // Find candidate by email
        const candidateResponse = await fetch(`/api/candidate-by-email?email=${encodeURIComponent(email)}`);
        const candidateData = await candidateResponse.json();
        
        if (!candidateData.success) {
            throw new Error(candidateData.message || 'Candidate not found');
        }
        
        const candidateId = candidateData.candidate_id;
        
        // Submit video
        const response = await fetch('/submit-video', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                candidate_id: candidateId,
                video_url: videoUrl
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Show success message
            loadingModal.hide();
            showSuccessMessage();
        } else {
            throw new Error(result.message || 'Error submitting video');
        }
        
    } catch (error) {
        console.error('Error submitting video:', error);
        loadingModal.hide();
        showAlert(error.message || 'Error submitting video. Please try again.', 'danger');
    }
}

// Show success message
function showSuccessMessage() {
    const successHtml = `
        <div class="card text-center">
            <div class="card-body">
                <i class="fas fa-check-circle fa-3x text-success mb-3"></i>
                <h4 class="text-success">Video Submitted Successfully!</h4>
                <p class="text-muted">Thank you for your submission. We will review your video and notify you of the next steps via email.</p>
                <div class="alert alert-info">
                    <h6><i class="fas fa-info-circle me-2"></i>What's Next?</h6>
                    <p class="mb-0">
                        Your video has been received and will be evaluated. We will contact you with the results and next steps.
                    </p>
                </div>
            </div>
        </div>
    `;
    
    // Replace the form with success message
    document.querySelector('.col-lg-8').innerHTML = successHtml;
}

// Show alert
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Auto-save form data
function autoSaveForm() {
    const formData = {
        email: document.getElementById('candidate-email').value,
        videoUrl: document.getElementById('video-url').value
    };
    
    localStorage.setItem('videoSubmissionForm', JSON.stringify(formData));
}

// Load saved form data
function loadSavedForm() {
    const savedData = localStorage.getItem('videoSubmissionForm');
    if (savedData) {
        try {
            const formData = JSON.parse(savedData);
            document.getElementById('candidate-email').value = formData.email || '';
            document.getElementById('video-url').value = formData.videoUrl || '';
        } catch (e) {
            console.error('Error loading saved form data:', e);
        }
    }
}

// Save form data on input
document.addEventListener('input', function(e) {
    if (e.target.id === 'candidate-email' || e.target.id === 'video-url') {
        autoSaveForm();
    }
});

// Load saved data on page load
document.addEventListener('DOMContentLoaded', function() {
    loadSavedForm();
});

// Clear saved data on successful submission
function clearSavedForm() {
    localStorage.removeItem('videoSubmissionForm');
}
