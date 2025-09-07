// DOM Elements
const startCameraBtn = document.getElementById('startCameraBtn');
const startDetectionBtn = document.getElementById('startDetectionBtn');
const stopCameraBtn = document.getElementById('stopCameraBtn');
const testAudioBtn = document.getElementById('testAudioBtn');
const videoFeed = document.getElementById('videoFeed');
const loadingSpinner = document.getElementById('loadingSpinner');
const noFeedMessage = document.getElementById('noFeedMessage');
const detectionStats = document.getElementById('detectionStats');
const detectedObjects = document.getElementById('detectedObjects');
const detectionHistory = document.getElementById('detectionHistory');

// State variables
let isCameraActive = false;
let isDetectionActive = false;
let detectionInterval = null;
let feedInterval = null;
let detectionHistoryData = [];

// Event Listeners
startCameraBtn.addEventListener('click', startCamera);
startDetectionBtn.addEventListener('click', startDetection);
stopCameraBtn.addEventListener('click', stopCamera);
testAudioBtn.addEventListener('click', testAudio);

// Start camera function
async function startCamera() {
    try {
        console.log('Starting camera...');
        showLoading(true);
        
        const response = await fetch('/api/start_camera', {
            method: 'POST'
        });
        
        const data = await response.json();
        console.log('Camera start response:', data);
        
        if (response.ok) {
            isCameraActive = true;
            updateButtonStates();
            startVideoFeed();
            showLoading(false);
            console.log('Camera started successfully');
        } else {
            throw new Error(data.detail || 'Failed to start camera');
        }
    } catch (error) {
        console.error('Error starting camera:', error);
        showLoading(false);
        alert('Error starting camera: ' + error.message);
    }
}

// Start detection function
async function startDetection() {
    try {
        console.log('Starting detection...');
        const response = await fetch('/api/start_detection', {
            method: 'POST'
        });
        
        const data = await response.json();
        console.log('Detection start response:', data);
        
        if (response.ok) {
            isDetectionActive = true;
            updateButtonStates();
            startDetectionUpdates();
            console.log('Detection started successfully');
        } else {
            throw new Error(data.detail || 'Failed to start detection');
        }
    } catch (error) {
        console.error('Error starting detection:', error);
        alert('Error starting detection: ' + error.message);
    }
}

// Stop camera function
async function stopCamera() {
    try {
        console.log('Stopping camera...');
        const response = await fetch('/api/stop_camera', {
            method: 'POST'
        });
        
        const data = await response.json();
        console.log('Camera stop response:', data);
        
        if (response.ok) {
            isCameraActive = false;
            isDetectionActive = false;
            updateButtonStates();
            stopVideoFeed();
            stopDetectionUpdates();
            clearFeed();
            clearDetectionHistory();
            console.log('Camera stopped successfully');
        } else {
            throw new Error(data.detail || 'Failed to stop camera');
        }
    } catch (error) {
        console.error('Error stopping camera:', error);
        alert('Error stopping camera: ' + error.message);
    }
}

// Test audio function
async function testAudio() {
    try {
        console.log('Testing audio...');
        const response = await fetch('/api/test_audio?text=Object detection system is ready', {
            method: 'POST'
        });
        
        const data = await response.json();
        console.log('Audio test response:', data);
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to test audio');
        }
        
        console.log(data.message);
    } catch (error) {
        console.error('Error testing audio:', error);
        alert('Error testing audio: ' + error.message);
    }
}

// Start video feed
function startVideoFeed() {
    console.log('Starting video feed updates');
    if (feedInterval) {
        clearInterval(feedInterval);
    }
    
    // Update more frequently for smoother video
    feedInterval = setInterval(updateVideoFeed, 50); // Update every 50ms
}

// Stop video feed
function stopVideoFeed() {
    console.log('Stopping video feed updates');
    if (feedInterval) {
        clearInterval(feedInterval);
        feedInterval = null;
    }
}

// Update video feed
function updateVideoFeed() {
    // Update video feed when either camera or detection is active
    if (isCameraActive || isDetectionActive) {
        // Add a timestamp to prevent caching
        const timestamp = new Date().getTime();
        const url = `/api/current_frame?timestamp=${timestamp}`;
        
        // Create a new image to test the URL first
        const img = new Image();
        img.onload = function() {
            // Only update if the image loaded successfully
            videoFeed.src = url;
            videoFeed.classList.remove('d-none');
            noFeedMessage.classList.add('d-none');
        };
        img.onerror = function() {
            // Don't show error for individual failed frames, as this is expected during startup
            console.debug('Failed to load frame, likely camera not ready yet');
        };
        img.src = url;
    }
}

// Clear feed
function clearFeed() {
    console.log('Clearing video feed');
    videoFeed.src = '';
    videoFeed.classList.add('d-none');
    noFeedMessage.classList.remove('d-none');
}

// Start detection updates
function startDetectionUpdates() {
    console.log('Starting detection updates');
    if (detectionInterval) {
        clearInterval(detectionInterval);
    }
    
    // Update more frequently for responsive UI
    detectionInterval = setInterval(updateDetections, 300); // Update every 300ms
}

// Stop detection updates
function stopDetectionUpdates() {
    console.log('Stopping detection updates');
    if (detectionInterval) {
        clearInterval(detectionInterval);
        detectionInterval = null;
    }
}

// Update detections
async function updateDetections() {
    try {
        const response = await fetch('/api/current_detections');
        const data = await response.json();
        
        if (response.ok) {
            updateDetectionStats(data.detections);
            updateDetectedObjects(data.detections);
            updateDetectionHistory(data.detections);
        } else {
            console.error('Error fetching detections:', data.detail);
        }
    } catch (error) {
        console.error('Error updating detections:', error);
    }
}

// Update detection stats
function updateDetectionStats(detections) {
    if (!detections || detections.length === 0) {
        detectionStats.innerHTML = '<p class="text-muted">No detections</p>';
        return;
    }
    
    const uniqueObjects = new Set(detections.map(d => d.class)).size;
    const avgConfidence = detections.reduce((sum, d) => sum + d.confidence, 0) / detections.length;
    
    detectionStats.innerHTML = `
        <div class="stats-card">
            <div class="stats-number">${detections.length}</div>
            <div>Total Detections</div>
        </div>
        <div class="stats-card">
            <div class="stats-number">${uniqueObjects}</div>
            <div>Unique Objects</div>
        </div>
        <div class="stats-card">
            <div class="stats-number">${(avgConfidence * 100).toFixed(1)}%</div>
            <div>Avg Confidence</div>
        </div>
    `;
}

// Update detected objects
function updateDetectedObjects(detections) {
    if (!detections || detections.length === 0) {
        detectedObjects.innerHTML = '<p class="text-muted">No objects detected</p>';
        return;
    }
    
    // Group detections by class
    const grouped = {};
    detections.forEach(detection => {
        if (!grouped[detection.class]) {
            grouped[detection.class] = [];
        }
        grouped[detection.class].push(detection);
    });
    
    let html = '';
    for (const [className, objects] of Object.entries(grouped)) {
        html += `
            <div class="detection-item">
                <strong>${className}</strong>: ${objects.length} detected
                <div>
                    ${objects.map(obj => 
                        `<span class="object-badge">${(obj.confidence * 100).toFixed(1)}%</span>`
                    ).join('')}
                </div>
            </div>
        `;
    }
    
    detectedObjects.innerHTML = html;
}

// Update detection history
function updateDetectionHistory(detections) {
    if (!detections || detections.length === 0) {
        return; // Don't update history if no detections
    }
    
    // Add new detections to history
    const timestamp = new Date().toLocaleTimeString();
    detections.forEach(detection => {
        detectionHistoryData.push({
            ...detection,
            timestamp: timestamp
        });
    });
    
    // Keep only the last 50 detections to prevent memory issues
    if (detectionHistoryData.length > 50) {
        detectionHistoryData = detectionHistoryData.slice(-50);
    }
    
    // Update the history display
    let html = '';
    // Display in reverse order (newest first)
    for (let i = detectionHistoryData.length - 1; i >= 0; i--) {
        const item = detectionHistoryData[i];
        html += `
            <div class="detection-history-item">
                <span class="history-time">[${item.timestamp}]</span>
                <strong>${item.class}</strong> 
                <span class="history-confidence">${(item.confidence * 100).toFixed(1)}%</span>
            </div>
        `;
    }
    
    detectionHistory.innerHTML = html || '<p class="text-muted">No detection history</p>';
}

// Clear detection history
function clearDetectionHistory() {
    detectionHistoryData = [];
    detectionHistory.innerHTML = '<p class="text-muted">Detection history will appear here</p>';
}

// Update button states
function updateButtonStates() {
    startCameraBtn.disabled = isCameraActive;
    startDetectionBtn.disabled = !isCameraActive || isDetectionActive;
    stopCameraBtn.disabled = !isCameraActive;
    testAudioBtn.disabled = !isCameraActive;
}

// Show/hide loading spinner
function showLoading(show) {
    if (show) {
        loadingSpinner.classList.remove('d-none');
        noFeedMessage.classList.add('d-none');
    } else {
        loadingSpinner.classList.add('d-none');
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard initialized');
    updateButtonStates();
});