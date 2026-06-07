document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const body = document.getElementById('app-body');
    const splashScreen = document.getElementById('splash-screen');
    const appContainer = document.getElementById('app-container');
    const currentModeText = document.getElementById('current-mode');
    const homeLink = document.getElementById('home-link');
    const themeToggle = document.getElementById('theme-toggle');

    // Theme logic
    let isLightMode = localStorage.getItem('theme') === 'light';
    if (isLightMode) {
        document.body.classList.add('light-theme');
        themeToggle.textContent = '🌙 Dark Mode';
    }

    themeToggle.addEventListener('click', () => {
        document.body.classList.toggle('light-theme');
        isLightMode = document.body.classList.contains('light-theme');
        localStorage.setItem('theme', isLightMode ? 'light' : 'dark');
        themeToggle.textContent = isLightMode ? '🌙 Dark Mode' : '☀️ Day Mode';
    });

    // Developer Modal
    const devBtn = document.getElementById('dev-btn');
    const devModal = document.getElementById('dev-modal');
    const devClose = document.getElementById('dev-close');

    devBtn.addEventListener('click', () => {
        devModal.classList.toggle('hidden');
    });

    devClose.addEventListener('click', () => {
        devModal.classList.add('hidden');
    });

    // Views
    const homeView = document.getElementById('home-view');
    const fakenewsView = document.getElementById('fakenews-view');
    const deepfakeView = document.getElementById('deepfake-view');
    const views = [homeView, fakenewsView, deepfakeView];

    // Cards
    const cardFakenews = document.getElementById('card-fakenews');
    const cardDeepfake = document.getElementById('card-deepfake');
    const backBtns = document.querySelectorAll('.back-btn');

    // Fake News Elements
    const newsInput = document.getElementById('news-input');
    const btnCheckNews = document.getElementById('btn-check-news');
    const newsResult = document.getElementById('news-result');
    const newsLoading = document.getElementById('news-loading');
    const newsOutput = document.getElementById('news-output');
    const newsLabel = document.getElementById('news-label');
    const newsConfidence = document.getElementById('news-confidence');

    // Deepfake Elements
    const uploadArea = document.getElementById('upload-area');
    const imageUpload = document.getElementById('image-upload');
    const imagePreview = document.getElementById('image-preview');
    const btnCheckImage = document.getElementById('btn-check-image');
    const imageResult = document.getElementById('image-result');
    const imageLoading = document.getElementById('image-loading');
    const imageOutput = document.getElementById('image-output');
    const imageLabel = document.getElementById('image-label');
    const imageConfidence = document.getElementById('image-confidence');

    // State
    let selectedImageFile = null;

    // Splash Screen Transition
    setTimeout(() => {
        splashScreen.classList.remove('active-view');
        setTimeout(() => {
            splashScreen.style.display = 'none';
            appContainer.classList.remove('hidden');
            appContainer.classList.add('fade-in');
            switchView(homeView, 'Dashboard');
        }, 400); // Wait for opacity transition
    }, 2500); // Splash screen duration

    // Navigation Logic
    function switchView(targetView, modeText) {
        views.forEach(v => {
            v.classList.remove('active-view');
            setTimeout(() => { if (!v.classList.contains('active-view')) v.classList.add('hidden'); }, 300);
        });

        setTimeout(() => {
            targetView.classList.remove('hidden');
            // small delay to allow display:block to apply before animating opacity
            setTimeout(() => targetView.classList.add('active-view'), 20);
        }, 300);

        currentModeText.textContent = modeText;
        document.documentElement.style.setProperty('--bg-color', '#05010f'); // reset background variable
    }

    cardFakenews.addEventListener('click', () => switchView(fakenewsView, 'Fake News Detection'));
    cardDeepfake.addEventListener('click', () => switchView(deepfakeView, 'Deepfake Detection'));
    homeLink.addEventListener('click', () => switchView(homeView, 'Dashboard'));
    backBtns.forEach(btn => btn.addEventListener('click', () => switchView(homeView, 'Dashboard')));

    // --- FAKE NEWS DETECTION LOGIC ---
    btnCheckNews.addEventListener('click', async () => {
        const text = newsInput.value.trim();
        if (!text) {
            alert('Please enter some news text to detect.');
            return;
        }

        // UI Loading State
        newsResult.classList.remove('hidden');
        newsResult.className = 'result-box'; // reset classes
        newsLoading.classList.remove('hidden');
        newsOutput.classList.add('hidden');
        btnCheckNews.disabled = true;

        try {
            const response = await fetch('/api/detect/fake-news', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text })
            });
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Failed to detect news.');
            }

            // Processing result
            newsLoading.classList.add('hidden');
            newsOutput.classList.remove('hidden');
            
            if (data.label === 'Fake News') {
                newsLabel.textContent = 'This news appears to be Fake';
                newsResult.classList.add('fake');
                document.documentElement.style.setProperty('--bg-color', '#1f0206');
            } else {
                newsLabel.textContent = 'This news appears to be Authentic';
                newsResult.classList.add('real');
                document.documentElement.style.setProperty('--bg-color', '#031405');
            }
            newsConfidence.textContent = `Confidence: ${(data.confidence * 100).toFixed(2)}%`;

        } catch (error) {
            newsLoading.classList.add('hidden');
            alert(`Error: ${error.message}`);
            console.error(error);
        } finally {
            btnCheckNews.disabled = false;
        }
    });

    // --- DEEPFAKE DETECTION LOGIC ---
    uploadArea.addEventListener('click', () => imageUpload.click());

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            handleImageUpload(e.dataTransfer.files[0]);
        }
    });

    imageUpload.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleImageUpload(e.target.files[0]);
        }
    });

    function handleImageUpload(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please upload a valid image file.');
            return;
        }
        selectedImageFile = file;
        
        // Show Preview
        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            imagePreview.classList.remove('hidden');
            uploadArea.querySelector('p').classList.add('hidden');
        };
        reader.readAsDataURL(file);

        btnCheckImage.disabled = false;
    }

    btnCheckImage.addEventListener('click', async () => {
        if (!selectedImageFile) return;

        // UI Loading State
        imageResult.classList.remove('hidden');
        imageResult.className = 'result-box';
        imageLoading.classList.remove('hidden');
        imageOutput.classList.add('hidden');
        btnCheckImage.disabled = true;

        const formData = new FormData();
        formData.append('file', selectedImageFile);

        try {
            const response = await fetch('/api/detect/deepfake', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Failed to detect deepfake.');
            }

            // Processing result
            imageLoading.classList.add('hidden');
            imageOutput.classList.remove('hidden');
            
            if (data.label === 'Deepfake') {
                imageLabel.textContent = 'This image appears to be a Deepfake';
                imageResult.classList.add('fake');
                document.documentElement.style.setProperty('--bg-color', '#1f0206');
            } else {
                imageLabel.textContent = 'This image appears to be Authentic';
                imageResult.classList.add('real');
                document.documentElement.style.setProperty('--bg-color', '#031405');
            }
            imageConfidence.textContent = `Confidence: ${(data.confidence * 100).toFixed(2)}%`;

        } catch (error) {
            imageLoading.classList.add('hidden');
            alert(`Error: ${error.message}`);
            console.error(error);
        } finally {
            btnCheckImage.disabled = false;
        }
    });
});
