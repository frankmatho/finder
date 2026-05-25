let currentImageData = null;
let currentMediaType = null;
let currentResult = null;
let stream = null;

// ─── TAB SWITCHING ───────────────────────────────────────
function switchTab(tab) {
    document.getElementById('uploadTab').classList.toggle('active', tab === 'upload');
    document.getElementById('cameraTab').classList.toggle('active', tab === 'camera');
    document.getElementById('uploadSection').style.display = tab === 'upload' ? 'block' : 'none';
    document.getElementById('cameraSection').style.display = tab === 'camera' ? 'block' : 'none';
    resetPreview();
    if (tab !== 'camera' && stream) stopCamera();
}

// ─── FILE UPLOAD ─────────────────────────────────────────
document.getElementById('fileInput').addEventListener('change', function (e) {
    const file = e.target.files[0];
    if (file) loadFile(file);
});

const dropZone = document.getElementById('dropZone');

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file) loadFile(file);
});

dropZone.addEventListener('click', () => document.getElementById('fileInput').click());

function loadFile(file) {
    const reader = new FileReader();
    reader.onload = (e) => {
        const dataUrl = e.target.result;
        currentMediaType = file.type || 'image/jpeg';
        currentImageData = dataUrl;
        showPreview(dataUrl);
    };
    reader.readAsDataURL(file);
}

// ─── CAMERA ──────────────────────────────────────────────
async function startCamera() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
        document.getElementById('video').srcObject = stream;
        document.getElementById('startCamera').style.display = 'none';
        document.getElementById('captureBtn').style.display = 'inline-block';
    } catch (err) {
        alert('Could not access camera: ' + err.message);
    }
}

function capturePhoto() {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    const dataUrl = canvas.toDataURL('image/jpeg');
    currentImageData = dataUrl;
    currentMediaType = 'image/jpeg';
    stopCamera();
    showPreview(dataUrl);
    document.getElementById('retakeBtn').style.display = 'inline-block';
    document.getElementById('captureBtn').style.display = 'none';
}

function retakePhoto() {
    resetPreview();
    document.getElementById('retakeBtn').style.display = 'none';
    document.getElementById('startCamera').style.display = 'inline-block';
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(t => t.stop());
        stream = null;
    }
}

// ─── PREVIEW ─────────────────────────────────────────────
function showPreview(dataUrl) {
    document.getElementById('preview').src = dataUrl;
    document.getElementById('previewContainer').style.display = 'block';
}

function resetPreview() {
    currentImageData = null;
    currentResult = null;
    document.getElementById('previewContainer').style.display = 'none';
    document.getElementById('resultCard').style.display = 'none';
    document.getElementById('loadingCard').style.display = 'none';
    document.getElementById('saveMessage').textContent = '';
}

// ─── IDENTIFY ────────────────────────────────────────────
async function identifySpecies() {
    if (!currentImageData) {
        alert('Please select or capture an image first.');
        return;
    }

    document.getElementById('previewContainer').style.display = 'none';
    document.getElementById('resultCard').style.display = 'none';
    document.getElementById('loadingCard').style.display = 'block';

    try {
        const response = await fetch('/identify', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                image_data: currentImageData,
                media_type: currentMediaType
            })
        });

        const result = await response.json();

        if (result.error) {
            alert('Error: ' + result.error);
            document.getElementById('loadingCard').style.display = 'none';
            document.getElementById('previewContainer').style.display = 'block';
            return;
        }

        currentResult = result;
        showResult(result);

    } catch (err) {
        alert('Something went wrong. Please try again.');
        document.getElementById('loadingCard').style.display = 'none';
        document.getElementById('previewContainer').style.display = 'block';
    }
}

function showResult(result) {
    document.getElementById('loadingCard').style.display = 'none';
    document.getElementById('resSpecies').textContent = result.species || '-';
    document.getElementById('resCategory').textContent = result.category || '-';
    document.getElementById('resHabitat').textContent = result.habitat || '-';
    document.getElementById('resConfidence').textContent = result.confidence || '-';
    document.getElementById('resFunFact').textContent = result.fun_fact || '-';
    document.getElementById('resultCard').style.display = 'block';
}

// ─── SAVE ─────────────────────────────────────────────────
async function saveSighting() {
    if (!currentResult) return;

    try {
        const response = await fetch('/save', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                result: currentResult,
                image_path: 'web_upload'
            })
        });

        const data = await response.json();
        document.getElementById('saveMessage').textContent = '✅ ' + data.message;

    } catch (err) {
        document.getElementById('saveMessage').textContent = '❌ Could not save sighting.';
    }
}

// ─── RESET ───────────────────────────────────────────────
function resetApp() {
    resetPreview();
    document.getElementById('fileInput').value = '';
    switchTab('upload');
}