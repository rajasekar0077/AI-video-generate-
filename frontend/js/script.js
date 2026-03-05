// Configuration
const API_BASE_URL = '/api';
const POLL_INTERVAL = 3000; // 3 seconds

// DOM Elements
const videoForm = document.getElementById('videoForm');
const promptInput = document.getElementById('prompt');
const providerSelect = document.getElementById('provider');
const durationSlider = document.getElementById('durationSlider');
const durationInput = document.getElementById('duration');
const submitBtn = document.getElementById('submitBtn');
const charCount = document.getElementById('charCount');
const statusCard = document.getElementById('statusCard');
const errorCard = document.getElementById('errorCard');
const successCard = document.getElementById('successCard');

let currentJobId = null;
let pollingInterval = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    updateModelVisibility();
    loadConfiguration();
    checkHealthStatus();
});

function setupEventListeners() {
    videoForm.addEventListener('submit', handleFormSubmit);
    promptInput.addEventListener('input', updateCharCount);
    durationSlider.addEventListener('input', syncDuration);
    durationInput.addEventListener('input', syncDuration);
    providerSelect.addEventListener('change', updateModelVisibility);
    
    document.getElementById('checkStatusBtn')?.addEventListener('click', checkJobStatus);
    document.getElementById('newVideoBtn')?.addEventListener('click', resetForm);
}

function updateCharCount() {
    const count = promptInput.value.length;
    charCount.textContent = count;
    
    if (count > 1000) {
        promptInput.value = promptInput.value.substring(0, 1000);
        charCount.textContent = 1000;
    }
}

function syncDuration() {
    const value = durationSlider.value;
    durationInput.value = value;
}

function updateModelVisibility() {
    const modelField = document.getElementById('modelField');
    if (providerSelect.value === 'runway') {
        modelField.style.display = 'flex';
    } else {
        modelField.style.display = 'none';
    }
}

async function handleFormSubmit(e) {
    e.preventDefault();
    
    const prompt = promptInput.value.trim();
    const provider = providerSelect.value;
    const duration = parseInt(durationInput.value);
    const model = document.getElementById('model')?.value || 'gen4.5';
    
    if (!prompt) {
        showError('Please enter a video description');
        return;
    }
    
    // Disable form
    setFormDisabled(true);
    hideError();
    hideSuccess();
    
    try {
        const response = await fetch(`${API_BASE_URL}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                prompt,
                provider,
                duration,
                model
            })
        });
        
        const data = await response.json();
        
        if (data.success && data.data) {
            currentJobId = data.data.job_id;
            showStatus(data.data);
            startPolling();
            showSuccess(data.message, `Job ID: ${currentJobId}`);
        } else {
            showError(data.message || 'Failed to generate video');
            setFormDisabled(false);
        }
    } catch (error) {
        console.error('Error:', error);
        showError(`Error: ${error.message}`);
        setFormDisabled(false);
    }
}

async function checkJobStatus() {
    if (!currentJobId) {
        showError('No job ID available');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/status/${currentJobId}`);
        const data = await response.json();
        
        if (data.success && data.data) {
            updateStatusDisplay(data.data);
        } else {
            showError(data.message || 'Failed to check status');
        }
    } catch (error) {
        console.error('Error:', error);
        showError(`Error: ${error.message}`);
    }
}

function startPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
    }
    
    pollingInterval = setInterval(checkJobStatus, POLL_INTERVAL);
}

function stopPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
}

function showStatus(jobData) {
    document.getElementById('jobId').textContent = jobData.job_id;
    document.getElementById('statusProvider').textContent = jobData.provider || 'Unknown';
    document.getElementById('statusPrompt').textContent = jobData.prompt || 'N/A';
    
    statusCard.classList.remove('hidden');
    statusCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function updateStatusDisplay(statusData) {
    const statusText = document.getElementById('statusText');
    const status = statusData.status;
    
    // Update status badge
    statusText.textContent = status.charAt(0).toUpperCase() + status.slice(1);
    statusText.className = 'status-badge status-' + status;
    
    // Stop polling if job is complete or failed
    if (status === 'completed' || status === 'failed') {
        stopPolling();
        if (status === 'completed') {
            showSuccess('✅ Video generation completed!', 'Your video is ready for download.');
        } else {
            showError('Video generation failed. Please try again.');
        }
    }
}

function showError(message) {
    document.getElementById('errorMessage').textContent = message;
    errorCard.classList.remove('hidden');
    errorCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function hideError() {
    errorCard.classList.add('hidden');
}

function showSuccess(message, detail = '') {
    document.getElementById('successMessage').textContent = message;
    if (detail) {
        document.getElementById('successDetail').textContent = detail;
    }
    successCard.classList.remove('hidden');
}

function hideSuccess() {
    successCard.classList.add('hidden');
}

function setFormDisabled(disabled) {
    const inputs = videoForm.querySelectorAll('input, textarea, select, button');
    inputs.forEach(input => {
        input.disabled = disabled;
    });
    
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoader = submitBtn.querySelector('.btn-loader');
    
    if (disabled) {
        btnText.classList.add('hidden');
        btnLoader.classList.remove('hidden');
    } else {
        btnText.classList.remove('hidden');
        btnLoader.classList.add('hidden');
    }
}

function resetForm() {
    videoForm.reset();
    durationSlider.value = 5;
    durationInput.value = 5;
    charCount.textContent = '0';
    statusCard.classList.add('hidden');
    hideError();
    hideSuccess();
    stopPolling();
    currentJobId = null;
    setFormDisabled(false);
    promptInput.focus();
}

async function loadConfiguration() {
    try {
        const response = await fetch(`${API_BASE_URL}/config`);
        const data = await response.json();
        
        if (data.success && data.data) {
            const config = data.data;
            const configInfo = document.getElementById('configInfo');
            
            configInfo.innerHTML = `
                <strong>Video Settings:</strong><br>
                Resolution: ${config.video_width}x${config.video_height}<br>
                Max Duration: ${config.max_video_length}s<br>
                Frame Rate: ${config.fps} FPS<br>
                <br>
                <strong>Providers:</strong><br>
                ${config.supported_providers.map(p => `• ${p}`).join('<br>')}
            `;
        }
    } catch (error) {
        console.error('Failed to load configuration:', error);
    }
}

async function checkHealthStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        if (data.status !== 'healthy') {
            showError('⚠️ Backend service is not responding properly');
        }
    } catch (error) {
        console.error('Health check failed:', error);
        showError('⚠️ Unable to connect to the backend service. Please ensure it is running on port 5000.');
    }
}

// Utility function to format timestamps
function formatTime(timestamp) {
    return new Date(timestamp).toLocaleString();
}

// Add keyboard shortcut: Ctrl+Enter to submit
document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter' && statusCard.style.display === 'none') {
        const activeElement = document.activeElement;
        if (activeElement === promptInput) {
            videoForm.dispatchEvent(new Event('submit'));
        }
    }
});
