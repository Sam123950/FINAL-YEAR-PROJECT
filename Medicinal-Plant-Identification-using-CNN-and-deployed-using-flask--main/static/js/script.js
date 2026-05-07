// JavaScript for Medicinal Plant Identification App

let liveStream = null;

document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    const fileInput = document.getElementById('fileInput');
    const imagePreview = document.getElementById('imagePreview');
    const previewImg = document.getElementById('previewImg');
    const errorAlert = document.getElementById('errorAlert');
    const errorMessage = document.getElementById('errorMessage');
    const successMessage = document.getElementById('successMessage');
    const resultsSection = document.getElementById('resultsSection');
    const btnText = document.getElementById('btnText');
    const loadingSpinner = document.getElementById('loadingSpinner');

    // Setup live camera scanning if elements exist
    setupLiveScanning();

    // Preview image on file selection
    fileInput.addEventListener('change', function(e) {
        const file = this.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function(event) {
                previewImg.src = event.target.result;
                imagePreview.classList.remove('d-none');
            };
            reader.readAsDataURL(file);
        }
    });

    // Handle form submission
    uploadForm.addEventListener('submit', function(e) {
        e.preventDefault();

        // Clear previous alerts
        errorAlert.classList.add('d-none');
        successMessage.classList.add('d-none');
        resultsSection.classList.add('d-none');

        const file = fileInput.files[0];
        if (!file) {
            showError('Please select an image file');
            return;
        }

        // Show loading state
        btnText.textContent = 'Processing...';
        loadingSpinner.classList.remove('d-none');
        uploadForm.querySelector('button[type="submit"]').disabled = true;

        // Create FormData and send to server
        const formData = new FormData();
        formData.append('file', file);

        fetch('/predict', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showError(data.error);
            } else {
                displayResults(data);
                showSuccess('Plant identified successfully!');
                scrollToResults();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showError('An unexpected error occurred. Please try again.');
        })
        .finally(() => {
            // Reset loading state
            btnText.textContent = 'Identify Plant';
            loadingSpinner.classList.add('d-none');
            uploadForm.querySelector('button[type="submit"]').disabled = false;
        });
    });

    // Display error message
    function showError(message) {
        errorMessage.textContent = message;
        errorAlert.classList.remove('d-none');
    }

    // Display success message
    function showSuccess(message) {
        successMessage.textContent = message;
        successMessage.classList.remove('d-none');
    }

    // Display prediction results
    function displayResults(data) {
        const confidence = parseFloat(data.confidence);
        
        document.getElementById('plantName').textContent = data.plant_name;
        document.getElementById('confidence').textContent = data.confidence;
        document.getElementById('medicinalUses').textContent = data.medicinal_uses;
        document.getElementById('properties').textContent = data.properties;
        document.getElementById('benefits').textContent = data.benefits;
        document.getElementById('resultImg').src = data.image_url;

        // Update progress bar
        const confidenceValue = parseFloat(data.confidence);
        const confidenceBar = document.getElementById('confidenceBar');
        confidenceBar.style.width = confidenceValue + '%';
        confidenceBar.textContent = data.confidence;

        // Set progress bar color based on confidence
        confidenceBar.classList.remove('bg-danger', 'bg-warning', 'bg-success');
        if (confidenceValue >= 80) {
            confidenceBar.classList.add('bg-success');
        } else if (confidenceValue >= 60) {
            confidenceBar.classList.add('bg-warning');
        } else {
            confidenceBar.classList.add('bg-danger');
        }

        // Show results section
        resultsSection.classList.remove('d-none');
    }

    // Scroll to results section
    function scrollToResults() {
        setTimeout(() => {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 300);
    }

    // Setup live camera scanning
    function setupLiveScanning() {
        const captureBtn = document.getElementById('captureBtn');
        const stopCameraBtn = document.getElementById('stopCameraBtn');
        const cameraFeed = document.getElementById('cameraFeed');
        const cameraPermissionError = document.getElementById('cameraPermissionError');

        // Check if camera elements exist on this page
        if (!captureBtn || !cameraFeed) {
            console.log('[live-scan] Camera elements not found on this page');
            return;
        }

        // Initialize camera on page load
        const initCamera = async () => {
            if (liveStream) return;
            try {
                console.log('[live-scan] requesting camera');
                liveStream = await navigator.mediaDevices.getUserMedia({
                    video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 960 } },
                    audio: false
                });
                if (cameraFeed) {
                    cameraFeed.srcObject = liveStream;
                    cameraFeed.style.display = 'block';
                }
                if (cameraPermissionError) {
                    cameraPermissionError.classList.add('d-none');
                }
                console.log('[live-scan] camera started');
            } catch (err) {
                console.error('[live-scan] camera error:', err);
                if (cameraPermissionError) {
                    cameraPermissionError.classList.remove('d-none');
                }
            }
        };

        // Initialize camera immediately when setupLiveScanning runs
        initCamera();

        // Capture image from camera
        captureBtn.addEventListener('click', () => {
            const canvas = document.getElementById('captureCanvas');
            if (!cameraFeed || !canvas) {
                console.warn('[live-scan] cameraFeed or canvas missing');
                return;
            }
            
            // Check if video is ready
            if (!cameraFeed.videoWidth || !cameraFeed.videoHeight) {
                console.warn('[live-scan] video dimensions not ready');
                alert('Camera not ready yet. Please wait a moment and try again.');
                return;
            }

            const ctx = canvas.getContext('2d');
            canvas.width = cameraFeed.videoWidth;
            canvas.height = cameraFeed.videoHeight;
            ctx.drawImage(cameraFeed, 0, 0);
            
            const imageData = canvas.toDataURL('image/jpeg');
            console.log('[live-scan] image captured, sending to server');
            predictFromCamera(imageData);
        });

        // Stop camera
        if (stopCameraBtn) {
            stopCameraBtn.addEventListener('click', () => {
                if (liveStream) {
                    liveStream.getTracks().forEach(track => track.stop());
                    liveStream = null;
                    console.log('[live-scan] camera stopped');
                }
                if (cameraFeed) cameraFeed.style.display = 'none';
            });
        }
    }

    // Predict from camera image
    function predictFromCamera(imageData) {
        const captureBtn = document.getElementById('captureBtn');
        if (!captureBtn) return console.warn('[live-scan] capture button missing');
        const originalText = captureBtn.innerHTML;
        captureBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status"></span>Processing...';
        captureBtn.disabled = true;

        fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image: imageData })
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error: ' + data.error);
            } else {
                displayResults(data);
                showSuccess('Plant identified from camera!');
                scrollToResults();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error identifying plant');
        })
        .finally(() => {
            captureBtn.innerHTML = originalText;
            captureBtn.disabled = false;
        });
    }

    // Keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Press 'R' to reload
        if (e.key === 'r' || e.key === 'R') {
            if (document.activeElement.tagName !== 'INPUT') {
                location.reload();
            }
        }
    });
});

// Smooth scroll behavior
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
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
