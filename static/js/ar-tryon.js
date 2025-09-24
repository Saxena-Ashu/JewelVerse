// AR Try-On JavaScript functionality
let video, canvas, ctx;
let isStreaming = false;
let animationId;
let jewelryData = null;
let lastProcessTime = 0;
const PROCESS_INTERVAL = 100; // Process every 100ms (10 FPS) to avoid overload

function initARTryOn(data) {
    jewelryData = data;
    
    // Get DOM elements
    video = document.getElementById('video');
    canvas = document.getElementById('overlay-canvas');
    ctx = canvas.getContext('2d');
    
    const startBtn = document.getElementById('start-camera');
    const stopBtn = document.getElementById('stop-camera');
    
    // Set up event listeners
    startBtn.addEventListener('click', startCamera);
    stopBtn.addEventListener('click', stopCamera);
    
    // Initialize canvas size
    video.addEventListener('loadedmetadata', function() {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
    });
}

async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: { ideal: 640 },
                height: { ideal: 480 },
                facingMode: 'user'
            }
        });
        
        video.srcObject = stream;
        video.play();
        
        isStreaming = true;
        document.getElementById('start-camera').disabled = true;
        document.getElementById('stop-camera').disabled = false;
        
        // Start processing frames
        processFrames();
        
    } catch (error) {
        console.error('Error accessing camera:', error);
        alert('Unable to access camera. Please ensure camera permissions are granted.');
    }
}

function stopCamera() {
    if (video.srcObject) {
        video.srcObject.getTracks().forEach(track => track.stop());
    }
    
    isStreaming = false;
    
    if (animationId) {
        cancelAnimationFrame(animationId);
    }
    
    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    document.getElementById('start-camera').disabled = false;
    document.getElementById('stop-camera').disabled = true;
}

function processFrames() {
    if (!isStreaming) {
        return;
    }
    
    const currentTime = Date.now();
    if (currentTime - lastProcessTime < PROCESS_INTERVAL) {
        // Schedule next frame without processing
        animationId = requestAnimationFrame(processFrames);
        return;
    }
    
    lastProcessTime = currentTime;
    
    // Capture frame from video
    const tempCanvas = document.createElement('canvas');
    const tempCtx = tempCanvas.getContext('2d');
    
    tempCanvas.width = video.videoWidth;
    tempCanvas.height = video.videoHeight;
    tempCtx.drawImage(video, 0, 0);
    
    // Convert to base64 for sending to server
    const imageData = tempCanvas.toDataURL('image/jpeg', 0.5);
    
    // Send frame to server for processing
    sendFrameForProcessing(imageData)
        .then(landmarks => {
            // Clear previous overlays
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            // Draw jewelry overlays based on landmarks
            drawJewelryOverlay(landmarks);
        })
        .catch(error => {
            console.error('Frame processing error:', error);
        });
    
    // Schedule next frame
    animationId = requestAnimationFrame(processFrames);
}

async function sendFrameForProcessing(imageData) {
    try {
        const response = await fetch('/api/process-frame', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                image: imageData,
                jewelry_type: jewelryData.type
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            return result.landmarks;
        } else {
            throw new Error(result.error || 'Processing failed');
        }
    } catch (error) {
        console.error('API request failed:', error);
        return [];
    }
}

function drawJewelryOverlay(landmarks) {
    if (!landmarks || landmarks.length === 0) return;
    
    landmarks.forEach(landmark => {
        const x = landmark.x * canvas.width;
        const y = landmark.y * canvas.height;
        
        // Draw based on jewelry type and landmark type
        switch (jewelryData.type) {
            case 'rings':
                if (landmark.type === 'ring_finger') {
                    drawRing(x, y);
                }
                break;
                
            case 'earrings':
                if (landmark.type === 'left_ear' || landmark.type === 'right_ear') {
                    drawEarring(x, y);
                }
                break;
                
            case 'necklaces':
                if (landmark.type === 'neck') {
                    drawNecklace(x, y);
                }
                break;
                
            case 'bracelets':
                if (landmark.type === 'wrist') {
                    drawBracelet(x, y);
                }
                break;
        }
    });
}

function drawRing(x, y) {
    ctx.save();
    
    // Draw a simple ring representation
    ctx.strokeStyle = '#FFD700';
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.arc(x, y, 15, 0, 2 * Math.PI);
    ctx.stroke();
    
    // Add sparkle effect
    ctx.fillStyle = '#FFFF00';
    ctx.beginPath();
    ctx.arc(x - 10, y - 8, 3, 0, 2 * Math.PI);
    ctx.fill();
    
    ctx.restore();
}

function drawEarring(x, y) {
    ctx.save();
    
    // Draw earring
    ctx.fillStyle = '#C0C0C0';
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, 2 * Math.PI);
    ctx.fill();
    
    // Add dangling part
    ctx.strokeStyle = '#C0C0C0';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(x, y + 8);
    ctx.lineTo(x, y + 25);
    ctx.stroke();
    
    // Add end decoration
    ctx.fillStyle = '#FFD700';
    ctx.beginPath();
    ctx.arc(x, y + 25, 5, 0, 2 * Math.PI);
    ctx.fill();
    
    ctx.restore();
}

function drawNecklace(x, y) {
    ctx.save();
    
    // Draw necklace chain
    ctx.strokeStyle = '#FFD700';
    ctx.lineWidth = 6;
    ctx.beginPath();
    
    // Draw curved chain
    const chainWidth = canvas.width * 0.3;
    ctx.moveTo(x - chainWidth/2, y);
    ctx.quadraticCurveTo(x, y + 50, x + chainWidth/2, y);
    ctx.stroke();
    
    // Draw pendant
    ctx.fillStyle = '#FF6B6B';
    ctx.beginPath();
    ctx.ellipse(x, y + 40, 12, 18, 0, 0, 2 * Math.PI);
    ctx.fill();
    
    // Add sparkle
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(x - 4, y + 35, 2, 0, 2 * Math.PI);
    ctx.fill();
    
    ctx.restore();
}

function drawBracelet(x, y) {
    ctx.save();
    
    // Draw bracelet around wrist
    ctx.strokeStyle = '#C0C0C0';
    ctx.lineWidth = 12;
    ctx.beginPath();
    ctx.ellipse(x, y, 40, 25, 0, 0, 2 * Math.PI);
    ctx.stroke();
    
    // Add decorative elements
    for (let i = 0; i < 8; i++) {
        const angle = (i / 8) * 2 * Math.PI;
        const gemX = x + Math.cos(angle) * 40;
        const gemY = y + Math.sin(angle) * 25;
        
        ctx.fillStyle = '#FF6B6B';
        ctx.beginPath();
        ctx.arc(gemX, gemY, 4, 0, 2 * Math.PI);
        ctx.fill();
    }
    
    ctx.restore();
}

// Utility function to create jewelry overlay from image (for future enhancement)
function drawJewelryImage(imagePath, x, y, width, height, rotation = 0) {
    const img = new Image();
    img.onload = function() {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rotation);
        ctx.drawImage(img, -width/2, -height/2, width, height);
        ctx.restore();
    };
    img.src = '/static/images/' + imagePath;
}