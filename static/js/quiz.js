// Quiz Interface JavaScript
let timeRemaining = 0;
let timerInterval = null;
let quizSubmitted = false;

// Initialize quiz when page loads
document.addEventListener('DOMContentLoaded', function() {
    const timeLimit = parseInt(document.getElementById('time-limit').value);
    timeRemaining = timeLimit * 60; // Convert to seconds
    
    startTimer();
    setupEventListeners();
    updateProgressBar();
});

// Event Listeners
function setupEventListeners() {
    // Form submission
    document.getElementById('quiz-form').addEventListener('submit', function(e) {
        e.preventDefault();
        showSubmitModal();
    });
    
    // Answer selection tracking
    document.querySelectorAll('input[type="radio"]').forEach(input => {
        input.addEventListener('change', function() {
            updateProgressBar();
        });
    });
    
    // Prevent page refresh/close during quiz
    window.addEventListener('beforeunload', function(e) {
        if (!quizSubmitted) {
            e.preventDefault();
            e.returnValue = '';
        }
    });
}

// Timer functionality
function startTimer() {
    timerInterval = setInterval(function() {
        timeRemaining--;
        updateTimerDisplay();
        updateProgressBar();
        
        if (timeRemaining <= 0) {
            clearInterval(timerInterval);
            autoSubmitQuiz();
        }
    }, 1000);
}

function updateTimerDisplay() {
    const minutes = Math.floor(timeRemaining / 60);
    const seconds = timeRemaining % 60;
    const timerElement = document.getElementById('timer');
    
    timerElement.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
    
    // Add warning styles
    if (timeRemaining <= 300) { // 5 minutes
        timerElement.classList.add('timer-critical');
    } else if (timeRemaining <= 600) { // 10 minutes
        timerElement.classList.add('timer-warning');
    }
}

function updateProgressBar() {
    const timeLimit = parseInt(document.getElementById('time-limit').value);
    const totalSeconds = timeLimit * 60;
    const progress = (timeRemaining / totalSeconds) * 100;
    
    document.getElementById('progress-bar').style.width = `${progress}%`;
    
    // Change color based on time remaining
    const progressBar = document.getElementById('progress-bar');
    if (timeRemaining <= 300) {
        progressBar.classList.remove('bg-primary');
        progressBar.classList.add('bg-danger');
    } else if (timeRemaining <= 600) {
        progressBar.classList.remove('bg-primary');
        progressBar.classList.add('bg-warning');
    }
}

// Show submit confirmation modal
function showSubmitModal() {
    const answeredQuestions = getAnsweredQuestions();
    const totalQuestions = document.querySelectorAll('.question-card').length;
    
    const summary = document.getElementById('submission-summary');
    summary.innerHTML = `
        <div class="alert alert-info">
            <strong>Submission Summary:</strong><br>
            Questions answered: ${answeredQuestions} out of ${totalQuestions}<br>
            Time remaining: ${Math.floor(timeRemaining / 60)}:${(timeRemaining % 60).toString().padStart(2, '0')}
        </div>
    `;
    
    const modal = new bootstrap.Modal(document.getElementById('submitModal'));
    modal.show();
}

// Submit quiz
async function submitQuiz() {
    if (quizSubmitted) return;
    
    quizSubmitted = true;
    clearInterval(timerInterval);
    
    // Show loading modal
    const loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
    loadingModal.show();
    
    try {
        const responses = getQuizResponses();
        const candidateEmail = document.getElementById('candidate-email').value;
        const quizId = document.getElementById('quiz-id').value;
        
        const response = await fetch('/submit-quiz', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                candidate_email: candidateEmail,
                quiz_id: parseInt(quizId),
                responses: responses
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Redirect to results page
            window.location.href = `/quiz-completed/${candidateId}`;
        } else {
            showAlert(result.message, 'danger');
            loadingModal.hide();
        }
    } catch (error) {
        console.error('Error submitting quiz:', error);
        showAlert('Error submitting quiz. Please try again.', 'danger');
        loadingModal.hide();
    }
}

// Auto-submit when time runs out
function autoSubmitQuiz() {
    if (quizSubmitted) return;
    
    showAlert('Time is up! Your quiz will be submitted automatically.', 'warning');
    setTimeout(() => {
        submitQuiz();
    }, 2000);
}

// Get quiz responses
function getQuizResponses() {
    const responses = [];
    const totalQuestions = document.querySelectorAll('.question-card').length;
    
    for (let i = 0; i < totalQuestions; i++) {
        const selectedOption = document.querySelector(`input[name="question_${i}"]:checked`);
        responses.push(selectedOption ? parseInt(selectedOption.value) : -1);
    }
    
    return responses;
}

// Get number of answered questions
function getAnsweredQuestions() {
    let answered = 0;
    const totalQuestions = document.querySelectorAll('.question-card').length;
    
    for (let i = 0; i < totalQuestions; i++) {
        const selectedOption = document.querySelector(`input[name="question_${i}"]:checked`);
        if (selectedOption) answered++;
    }
    
    return answered;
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

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Prevent F5 refresh
    if (e.key === 'F5') {
        e.preventDefault();
        showAlert('Please use the submit button to complete your quiz.', 'warning');
    }
    
    // Prevent Ctrl+R
    if (e.ctrlKey && e.key === 'r') {
        e.preventDefault();
        showAlert('Please use the submit button to complete your quiz.', 'warning');
    }
});

// Disable right-click context menu
document.addEventListener('contextmenu', function(e) {
    e.preventDefault();
});

// Disable text selection
document.addEventListener('selectstart', function(e) {
    e.preventDefault();
});

// Disable drag and drop
document.addEventListener('dragstart', function(e) {
    e.preventDefault();
});
