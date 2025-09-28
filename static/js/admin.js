// Admin Panel JavaScript
let currentSection = 'overview';

// Force hard refresh to clear cache
if (performance.navigation.type === 1) {
    console.log('Page refreshed, clearing cache');
    if ('caches' in window) {
        caches.keys().then(function(names) {
            for (let name of names) {
                caches.delete(name);
            }
        });
    }
}

// Initialize the dashboard
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing dashboard...');
    setupEventListeners();
    
    // Load data asynchronously without blocking
    setTimeout(() => {
        loadAnalytics();
        loadCandidates();
    }, 100);
});

// Event Listeners
function setupEventListeners() {
    // Quiz form submission
    document.getElementById('quiz-form').addEventListener('submit', function(e) {
        e.preventDefault();
        createQuiz();
    });
    
    // Shortlist form submission
    document.getElementById('shortlist-form').addEventListener('submit', function(e) {
        e.preventDefault();
        shortlistCandidates();
    });
}

// Navigation
function showSection(section) {
    // Hide all sections
    document.querySelectorAll('.content-section').forEach(el => {
        el.style.display = 'none';
    });
    
    // Remove active class from all nav items
    document.querySelectorAll('.list-group-item').forEach(el => {
        el.classList.remove('active');
    });
    
    // Show selected section
    document.getElementById(section + '-section').style.display = 'block';
    
    // Add active class to selected nav item
    event.target.classList.add('active');
    
    currentSection = section;
    
    // Load section-specific data
    if (section === 'candidates') {
        loadCandidates();
    } else if (section === 'analytics') {
        loadAnalytics();
    } else if (section === 'quiz') {
        loadQuizzes();
    }
}

// Load analytics data
async function loadAnalytics() {
    console.log('Loading analytics...');
    try {
        const response = await fetch('/admin/analytics');
        console.log('Analytics response status:', response.status);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('Analytics data:', data);
        
        // Safely update elements
        const updateElement = (id, value) => {
            const element = document.getElementById(id);
            if (element) {
                element.textContent = value;
            } else {
                console.warn(`Element with id '${id}' not found`);
            }
        };
        
        updateElement('total-candidates', data.total_candidates || 0);
        updateElement('quiz-completed', data.quiz_completed || 0);
        updateElement('shortlisted', data.shortlisted || 0);
        updateElement('video-submitted', data.video_submitted || 0);
        updateElement('completion-rate', (data.completion_rate || 0).toFixed(1) + '%');
        updateElement('shortlist-rate', (data.shortlist_rate || 0).toFixed(1) + '%');
        updateElement('avg-quiz-score', data.average_quiz_score || 'N/A');
        updateElement('avg-video-score', data.average_video_score || 'N/A');
        
        console.log('Analytics loaded successfully');
    } catch (error) {
        console.error('Error loading analytics:', error);
        // Don't show alert on initial load, just log the error
        console.log('Analytics will be retried when user navigates to that section');
    }
}

// Load candidates
async function loadCandidates() {
    console.log('Loading candidates...');
    try {
        const response = await fetch('/admin/candidates');
        console.log('Candidates response status:', response.status);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('Candidates data:', data);
        displayCandidates(data.candidates || []);
        console.log('Candidates loaded successfully');
    } catch (error) {
        console.error('Error loading candidates:', error);
        // Don't show alert on initial load, just log the error
        console.log('Candidates will be retried when user navigates to that section');
    }
}

// Display candidates in table
function displayCandidates(candidates) {
    console.log('Displaying candidates:', candidates);
    
    const tbody = document.getElementById('candidates-table');
    if (!tbody) {
        console.error('Candidates table body not found!');
        return;
    }
    
    // Clear existing content
    tbody.innerHTML = '';
    console.log('Cleared table body');
    
    if (!candidates || candidates.length === 0) {
        console.log('No candidates to display');
        return;
    }
    
    candidates.forEach((candidate, index) => {
        console.log(`Creating row ${index + 1} for candidate:`, candidate);
        
        const row = document.createElement('tr');
        
        let statusBadge = '';
        if (candidate.video_submitted) {
            statusBadge = '<span class="badge status-video-submitted">Video Submitted</span>';
        } else if (candidate.shortlisted) {
            statusBadge = '<span class="badge status-shortlisted">Shortlisted</span>';
        } else if (candidate.quiz_completed) {
            statusBadge = '<span class="badge status-quiz-completed">Quiz Completed</span>';
        } else {
            statusBadge = '<span class="badge bg-secondary">Pending</span>';
        }
        
        row.innerHTML = `
            <td>
                <input type="checkbox" class="candidate-checkbox" value="${candidate.id}" onchange="updateBulkDeleteButton()">
            </td>
            <td>${candidate.name}</td>
            <td>${candidate.email}</td>
            <td>${candidate.quiz_score || 0}</td>
            <td>${statusBadge}</td>
            <td>
                <button class="btn btn-sm btn-outline-primary me-1" onclick="viewCandidate(${candidate.id})">
                    <i class="fas fa-eye"></i>
                </button>
                <button class="btn btn-sm btn-outline-danger" onclick="deleteCandidate(${candidate.id}, '${candidate.name}')">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        
        tbody.appendChild(row);
        console.log(`Added row ${index + 1} to table`);
    });
    
    console.log(`Successfully displayed ${candidates.length} candidates`);
}

// Filter candidates
function filterCandidates() {
    const filter = document.getElementById('candidate-filter').value;
    const status = filter || null;
    
    fetch(`/admin/candidates?status=${status}`)
        .then(response => response.json())
        .then(data => displayCandidates(data.candidates))
        .catch(error => {
            console.error('Error filtering candidates:', error);
            showAlert('Error filtering candidates', 'danger');
        });
}

// Show upload modal
function showUploadModal() {
    const modal = new bootstrap.Modal(document.getElementById('uploadModal'));
    modal.show();
}

// Refresh candidates data
async function refreshCandidates() {
    console.log('Manually refreshing candidates...');
    await loadCandidates();
    await loadAnalytics();
    showAlert('Data refreshed successfully!', 'success');
}

// Load quizzes
async function loadQuizzes() {
    console.log('Loading quizzes...');
    try {
        const response = await fetch('/admin/quizzes');
        console.log('Quizzes response status:', response.status);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('Quizzes data:', data);
        displayQuizzes(data.quizzes || []);
        console.log('Quizzes loaded successfully');
    } catch (error) {
        console.error('Error loading quizzes:', error);
        showAlert('Error loading quizzes', 'danger');
    }
}

// Display quizzes
function displayQuizzes(quizzes) {
    console.log('Displaying quizzes:', quizzes);
    
    const container = document.getElementById('quizzes-list');
    if (!container) {
        console.error('Quizzes container not found!');
        return;
    }
    
    if (!quizzes || quizzes.length === 0) {
        container.innerHTML = '<p class="text-muted">No quizzes created yet.</p>';
        return;
    }
    
    let html = '';
    quizzes.forEach((quiz, index) => {
        html += `
            <div class="card mb-3">
                <div class="card-body">
                    <div class="row">
                        <div class="col-md-1">
                            <input type="checkbox" class="quiz-checkbox" value="${quiz.id}" onchange="updateBulkDeleteQuizButton()">
                        </div>
                        <div class="col-md-7">
                            <h6 class="card-title">${quiz.topic || 'Untitled Quiz'}</h6>
                            <p class="card-text">
                                <small class="text-muted">
                                    Questions: ${quiz.num_questions || 'N/A'} | 
                                    Difficulty: ${quiz.difficulty || 'N/A'} | 
                                    Created: ${new Date(quiz.created_at).toLocaleDateString()}
                                </small>
                            </p>
                            ${quiz.additional_info ? `<p class="card-text">${quiz.additional_info}</p>` : ''}
                        </div>
                        <div class="col-md-4 text-end">
                            <button class="btn btn-outline-primary btn-sm me-2" onclick="viewQuiz(${quiz.id})">
                                <i class="fas fa-eye me-1"></i>View
                            </button>
                            <button class="btn btn-outline-success btn-sm me-2" onclick="sendQuizToCandidates(${quiz.id})">
                                <i class="fas fa-paper-plane me-1"></i>Send
                            </button>
                            <button class="btn btn-outline-danger btn-sm" onclick="deleteQuiz(${quiz.id}, '${quiz.topic}')">
                                <i class="fas fa-trash me-1"></i>Delete
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
    console.log(`Successfully displayed ${quizzes.length} quizzes`);
}

// Format quiz content for display
function formatQuizContent(questions) {
    console.log('formatQuizContent called with:', typeof questions, questions);
    
    if (!questions) {
        return '<p class="text-muted">No questions available</p>';
    }
    
    try {
        // Try to parse as JSON first
        const parsedQuestions = JSON.parse(questions);
        console.log('Parsed questions:', parsedQuestions);
        
        // Handle both direct array and object with questions property
        let questionsArray = null;
        if (Array.isArray(parsedQuestions)) {
            questionsArray = parsedQuestions;
            console.log('Direct array format');
        } else if (parsedQuestions && Array.isArray(parsedQuestions.questions)) {
            questionsArray = parsedQuestions.questions;
            console.log('Object with questions property format');
        }
        
        if (questionsArray) {
            console.log('Processing questions array:', questionsArray);
            let html = '';
            questionsArray.forEach((q, index) => {
                console.log(`Processing question ${index + 1}:`, q);
                html += `
                    <div class="mb-4 p-3 border rounded">
                        <h6>Question ${index + 1}:</h6>
                        <p><strong>${q.question}</strong></p>
                        <div class="ms-3">
                            ${(q.options || []).map((option, optIndex) => 
                                `<div>${String.fromCharCode(65 + optIndex)}) ${option}</div>`
                            ).join('')}
                        </div>
                        <div class="mt-2">
                            <small class="text-success"><strong>Correct Answer: ${String.fromCharCode(65 + q.correct_answer)}) ${q.options[q.correct_answer]}</strong></small>
                            ${q.explanation ? `<br><small class="text-info">Explanation: ${q.explanation}</small>` : ''}
                        </div>
                    </div>
                `;
            });
            console.log('Generated HTML:', html);
            return html;
        }
    } catch (e) {
        // If not JSON, treat as plain text
        console.log('Questions not in JSON format, displaying as text:', e);
    }
    
    // Fallback: display as plain text
    return `<pre>${questions}</pre>`;
}

// View quiz details
async function viewQuiz(quizId) {
    console.log('Viewing quiz:', quizId);
    // Open quiz in a new page
    window.open(`/admin/quiz-view?id=${quizId}`, '_blank');
}

// Send quiz to all candidates
async function sendQuizToAllCandidates() {
    console.log('Sending quiz to all candidates...');
    
    if (!confirm('Are you sure you want to send quiz invitation emails to ALL candidates?')) {
        return;
    }
    
    try {
        const response = await fetch('/admin/send-quiz-emails', {
            method: 'POST'
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        console.log('Send quiz result:', result);
        
        if (result.success) {
            showAlert(`Successfully sent quiz emails to ${result.emails_sent} candidates`, 'success');
        } else {
            showAlert(result.message || 'Failed to send quiz emails', 'danger');
        }
    } catch (error) {
        console.error('Error sending quiz emails:', error);
        showAlert('Error sending quiz emails', 'danger');
    }
}

// Send specific quiz to candidates
async function sendQuizToCandidates(quizId) {
    console.log('Sending quiz to candidates:', quizId);
    
    if (!confirm('Are you sure you want to send this quiz to all candidates?')) {
        return;
    }
    
    try {
        const response = await fetch(`/admin/send-quiz-emails/${quizId}`, {
            method: 'POST'
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        console.log('Send quiz result:', result);
        
        if (result.success) {
            showAlert(`Successfully sent quiz emails to ${result.emails_sent} candidates`, 'success');
        } else {
            showAlert(result.message || 'Failed to send quiz emails', 'danger');
        }
    } catch (error) {
        console.error('Error sending quiz emails:', error);
        showAlert('Error sending quiz emails', 'danger');
    }
}

// Upload candidates
async function uploadCandidates() {
    console.log('Upload button clicked!');
    
    const fileInput = document.getElementById('csv-file');
    const file = fileInput.files[0];
    
    console.log('File input:', fileInput);
    console.log('Selected file:', file);
    
    if (!file) {
        console.log('No file selected');
        showAlert('Please select a CSV file', 'warning');
        return;
    }
    
    console.log('Creating FormData...');
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        console.log('Sending request to /admin/upload-candidates');
        const response = await fetch('/admin/upload-candidates', {
            method: 'POST',
            body: formData,
            cache: 'no-cache'
        });
        
        console.log('Response status:', response.status);
        console.log('Response ok:', response.ok);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('Response error:', errorText);
            throw new Error(`HTTP error! status: ${response.status} - ${errorText}`);
        }
        
        const result = await response.json();
        console.log('Response result:', result);
        
        if (result.success) {
            showAlert(`Successfully processed ${result.processed_count} candidates`, 'success');
            
            // Force refresh of data
            console.log('Refreshing data after successful upload...');
            
            // Clear the file input
            document.getElementById('csv-file').value = '';
            
            // Force refresh both data and UI
            await loadCandidates();
            await loadAnalytics();
            
            // Force UI update by switching sections
            const currentSection = document.querySelector('.content-section[style*="block"]');
            if (currentSection) {
                currentSection.style.display = 'none';
                setTimeout(() => {
                    currentSection.style.display = 'block';
                }, 100);
            }
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('uploadModal'));
            modal.hide();
            
            console.log('Data refresh completed');
        } else {
            showAlert(result.message || 'Upload failed', 'danger');
        }
    } catch (error) {
        console.error('Error uploading candidates:', error);
        showAlert(`Error uploading candidates: ${error.message}`, 'danger');
    }
}

// Create quiz
async function createQuiz() {
    const topic = document.getElementById('quiz-topic').value;
    const additionalInfo = document.getElementById('additional-info').value;
    const numQuestions = document.getElementById('num-questions').value;
    const difficulty = document.getElementById('difficulty').value;
    
    const formData = new FormData();
    formData.append('topic', topic);
    formData.append('additional_info', additionalInfo);
    formData.append('num_questions', numQuestions);
    formData.append('difficulty', difficulty);
    
    try {
        const response = await fetch('/admin/create-quiz', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('Quiz created successfully!', 'success');
            document.getElementById('quiz-form').reset();
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('Error creating quiz:', error);
        showAlert('Error creating quiz', 'danger');
    }
}

// Shortlist candidates
async function shortlistCandidates() {
    const percentage = document.getElementById('shortlist-percentage').value;
    const deadline = document.getElementById('video-deadline').value;
    
    const formData = new FormData();
    formData.append('percentage', percentage);
    formData.append('video_deadline', deadline);
    
    try {
        const response = await fetch('/admin/shortlist-candidates', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(`Shortlisted ${result.shortlisted_count} candidates and sent ${result.rejection_count} rejection emails`, 'success');
            loadCandidates();
            loadAnalytics();
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('Error shortlisting candidates:', error);
        showAlert('Error shortlisting candidates', 'danger');
    }
}

// Update grading prompt
async function updateGradingPrompt() {
    const prompt = document.getElementById('grading-prompt').value;
    
    const formData = new FormData();
    formData.append('prompt', prompt);
    
    try {
        const response = await fetch('/admin/set-grading-prompt', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('Grading prompt updated successfully!', 'success');
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('Error updating grading prompt:', error);
        showAlert('Error updating grading prompt', 'danger');
    }
}

// View candidate details
function viewCandidate(candidateId) {
    // This would open a modal or navigate to candidate details
    console.log('View candidate:', candidateId);
}

// Show alert
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the top of the main content
    const mainContent = document.querySelector('.col-md-9');
    mainContent.insertBefore(alertDiv, mainContent.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Calculate quiz scores
async function calculateScores() {
    try {
        const response = await fetch('/admin/calculate-scores', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(`Scores calculated for ${result.total_candidates} candidates`, 'success');
        } else {
            showAlert(`Error: ${result.message}`, 'danger');
        }
    } catch (error) {
        console.error('Error calculating scores:', error);
        showAlert('Error calculating scores', 'danger');
    }
}

// Shortlist candidates
async function shortlistCandidates() {
    if (!confirm('Are you sure you want to shortlist the top 10% of candidates? This will send video submission invitations.')) {
        return;
    }
    
    try {
        const response = await fetch('/admin/shortlist-candidates', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ top_percentage: 10.0 })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(`Shortlisted ${result.shortlisted_count} candidates. Video invitations sent to ${result.video_invitations_sent} candidates.`, 'success');
        } else {
            showAlert(`Error: ${result.message}`, 'danger');
        }
    } catch (error) {
        console.error('Error shortlisting candidates:', error);
        showAlert('Error shortlisting candidates', 'danger');
    }
}

// View shortlisting results
async function viewShortlistingResults() {
    try {
        const response = await fetch('/admin/shortlisting-results');
        const result = await response.json();
        
        if (result.success) {
            const stats = result.statistics;
            const shortlisted = result.shortlisted_candidates;
            
            let message = `Shortlisting Results:\n`;
            message += `Total Candidates: ${stats.total_candidates}\n`;
            message += `Completed Quiz: ${stats.completed_quiz}\n`;
            message += `Shortlisted: ${stats.shortlisted}\n`;
            message += `Average Score: ${stats.average_score}%\n`;
            message += `Highest Score: ${stats.highest_score}%\n`;
            message += `Lowest Score: ${stats.lowest_score}%`;
            
            if (shortlisted.length > 0) {
                message += `\n\nShortlisted Candidates:\n`;
                shortlisted.forEach((candidate, index) => {
                    message += `${index + 1}. ${candidate.name} (${candidate.email}) - ${candidate.percentage}%\n`;
                });
            }
            
            alert(message);
        } else {
            showAlert(`Error: ${result.message}`, 'danger');
        }
    } catch (error) {
        console.error('Error getting shortlisting results:', error);
        showAlert('Error getting shortlisting results', 'danger');
    }
}

// Delete functions
async function deleteCandidate(candidateId, candidateName) {
    if (!confirm(`Are you sure you want to delete candidate "${candidateName}"? This action cannot be undone.`)) {
        return;
    }
    
    try {
        const response = await fetch(`/admin/candidate/${candidateId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
            await loadCandidates(); // Refresh the list
        } else {
            showAlert(`Error: ${result.message}`, 'danger');
        }
    } catch (error) {
        console.error('Error deleting candidate:', error);
        showAlert('Error deleting candidate', 'danger');
    }
}

async function deleteQuiz(quizId, quizTopic) {
    if (!confirm(`Are you sure you want to delete quiz "${quizTopic}"? This action cannot be undone.`)) {
        return;
    }
    
    try {
        const response = await fetch(`/admin/quiz/${quizId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
            await loadQuizzes(); // Refresh the list
        } else {
            showAlert(`Error: ${result.message}`, 'danger');
        }
    } catch (error) {
        console.error('Error deleting quiz:', error);
        showAlert('Error deleting quiz', 'danger');
    }
}

// Bulk delete functions
async function bulkDeleteCandidates() {
    const checkboxes = document.querySelectorAll('.candidate-checkbox:checked');
    const candidateIds = Array.from(checkboxes).map(cb => parseInt(cb.value));
    
    if (candidateIds.length === 0) {
        showAlert('Please select candidates to delete', 'warning');
        return;
    }
    
    if (!confirm(`Are you sure you want to delete ${candidateIds.length} selected candidates? This action cannot be undone.`)) {
        return;
    }
    
    try {
        const response = await fetch('/admin/candidates/bulk', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(candidateIds)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
            await loadCandidates(); // Refresh the list
        } else {
            showAlert(`Error: ${result.message}`, 'danger');
        }
    } catch (error) {
        console.error('Error bulk deleting candidates:', error);
        showAlert('Error bulk deleting candidates', 'danger');
    }
}

async function bulkDeleteQuizzes() {
    const checkboxes = document.querySelectorAll('.quiz-checkbox:checked');
    const quizIds = Array.from(checkboxes).map(cb => parseInt(cb.value));
    
    if (quizIds.length === 0) {
        showAlert('Please select quizzes to delete', 'warning');
        return;
    }
    
    if (!confirm(`Are you sure you want to delete ${quizIds.length} selected quizzes? This action cannot be undone.`)) {
        return;
    }
    
    try {
        const response = await fetch('/admin/quizzes/bulk', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(quizIds)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
            await loadQuizzes(); // Refresh the list
        } else {
            showAlert(`Error: ${result.message}`, 'danger');
        }
    } catch (error) {
        console.error('Error bulk deleting quizzes:', error);
        showAlert('Error bulk deleting quizzes', 'danger');
    }
}

// Update bulk delete button visibility
function updateBulkDeleteButton() {
    const checkboxes = document.querySelectorAll('.candidate-checkbox:checked');
    const button = document.getElementById('bulk-delete-candidates-btn');
    
    if (checkboxes.length > 0) {
        button.style.display = 'inline-block';
    } else {
        button.style.display = 'none';
    }
}

function updateBulkDeleteQuizButton() {
    const checkboxes = document.querySelectorAll('.quiz-checkbox:checked');
    const button = document.getElementById('bulk-delete-quizzes-btn');
    
    if (checkboxes.length > 0) {
        button.style.display = 'inline-block';
    } else {
        button.style.display = 'none';
    }
}

// Toggle all candidates checkbox
function toggleAllCandidates() {
    const selectAll = document.getElementById('select-all-candidates');
    const checkboxes = document.querySelectorAll('.candidate-checkbox');
    
    checkboxes.forEach(checkbox => {
        checkbox.checked = selectAll.checked;
    });
    
    updateBulkDeleteButton();
}
