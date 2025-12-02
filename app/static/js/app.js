const app = {
    state: {
        step: 1,
        peopleCount: 1,
        selectedMovie: null,
        selectedVariation: null,
        photos: [],
        stream: null,
        movies: []
    },

    init() {
        // No longer loading posters on init
    },

    async loadMovies() {
        try {
            const response = await fetch('/api/posters'); // Endpoint name kept for compatibility, returns movies
            const data = await response.json();
            this.state.movies = data.movies;
            const grid = document.getElementById('poster-grid');

            // Filter movies based on people count
            const filteredMovies = this.state.movies.filter(m => m.faces === this.state.peopleCount);

            if (filteredMovies.length === 0) {
                grid.innerHTML = '<p>Nenhum filme encontrado para essa quantidade de pessoas.</p>';
                return;
            }

            grid.innerHTML = filteredMovies.map(movie => `
                <div class="poster-card" onclick="app.selectMovie('${movie.id}')">
                    <img src="/static/posters/${movie.cover}" alt="${movie.title}" onerror="this.src='https://placehold.co/200x300?text=${movie.title}'">
                    <p>${movie.title}</p>
                </div>
            `).join('');
        } catch (error) {
            console.error('Error loading movies:', error);
        }
    },

    setPeopleCount(count) {
        this.state.peopleCount = count;
        this.nextStep(); // Go to Camera
        this.startCamera();
    },

    async startCamera() {
        try {
            this.state.stream = await navigator.mediaDevices.getUserMedia({ video: true });
            const video = document.getElementById('video');
            video.srcObject = this.state.stream;

            this.updateCameraTitle();
        } catch (error) {
            console.error('Error accessing camera:', error);
            alert('Erro ao acessar a câmera. Verifique as permissões.');
        }
    },

    updateCameraTitle() {
        const current = this.state.photos.length;
        const needed = this.state.peopleCount;

        if (current < needed) {
            document.getElementById('camera-title').innerText =
                `Tire a foto da ${current + 1}ª pessoa`;
            document.getElementById('btn-capture').style.display = 'inline-block';
            document.getElementById('btn-next-step').style.display = 'none';
        } else {
            document.getElementById('camera-title').innerText = "Fotos capturadas!";
            document.getElementById('btn-capture').style.display = 'none';
            document.getElementById('btn-next-step').style.display = 'inline-block';

            if (needed === 2) {
                document.getElementById('btn-swap-order').style.display = 'inline-block';
            }
        }

        // Show/Hide Split Capture button
        if (needed === 2 && current === 0) {
            document.getElementById('btn-split-capture').style.display = 'inline-block';
        } else {
            document.getElementById('btn-split-capture').style.display = 'none';
        }
    },

    capturePhoto() {
        const video = document.getElementById('video');
        const canvas = document.getElementById('canvas');
        const context = canvas.getContext('2d');

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        context.drawImage(video, 0, 0);

        canvas.toBlob(blob => {
            const url = URL.createObjectURL(blob);
            this.state.photos.push({ blob, url });
            this.updatePhotoPreview();
            this.updateCameraTitle();
        }, 'image/jpeg');
    },

    captureSinglePhotoSplit() {
        const video = document.getElementById('video');
        const canvas = document.getElementById('canvas');
        const context = canvas.getContext('2d');

        const width = video.videoWidth;
        const height = video.videoHeight;
        const halfWidth = width / 2;

        // Capture Left Half
        canvas.width = halfWidth;
        canvas.height = height;
        context.drawImage(video, 0, 0, halfWidth, height, 0, 0, halfWidth, height);

        canvas.toBlob(blob1 => {
            const url1 = URL.createObjectURL(blob1);
            this.state.photos.push({ blob: blob1, url: url1 });

            // Capture Right Half
            context.drawImage(video, halfWidth, 0, halfWidth, height, 0, 0, halfWidth, height);

            canvas.toBlob(blob2 => {
                const url2 = URL.createObjectURL(blob2);
                this.state.photos.push({ blob: blob2, url: url2 });

                this.updatePhotoPreview();
                this.updateCameraTitle();
            }, 'image/jpeg');

        }, 'image/jpeg');
    },

    updatePhotoPreview() {
        const container = document.getElementById('captured-photos');
        container.innerHTML = this.state.photos.map((photo, index) => `
            <div style="position: relative;">
                <img src="${photo.url}" class="photo-thumb">
                <span style="position: absolute; top: -5px; left: -5px; background: var(--primary); color: white; border-radius: 50%; width: 20px; height: 20px; display: flex; align-items: center; justify-content: center; font-size: 12px;">${index + 1}</span>
            </div>
        `).join('');
    },

    swapPhotos() {
        if (this.state.photos.length === 2) {
            this.state.photos.reverse();
            this.updatePhotoPreview();
        }
    },

    goToPosterSelection() {
        this.stopCamera();
        this.nextStep(); // Go to Movie Selection
        this.loadMovies();
    },

    selectMovie(movieId) {
        this.state.selectedMovie = this.state.movies.find(m => m.id === movieId);
        this.showVariations(movieId); // Changed from loadVariations()
        this.nextStep(); // Go to Variation Selection
    },

    showVariations(movieId) {
        const movie = this.state.movies.find(m => m.id === movieId);
        if (!movie) return;

        this.state.selectedMovie = movie;

        // Render Photo Preview if 2 people
        const previewContainer = document.getElementById('variation-photo-preview');
        if (this.state.peopleCount === 2) {
            previewContainer.style.display = 'block';
            this.updateVariationPhotoPreview();
        } else {
            previewContainer.style.display = 'none';
        }

        const grid = document.getElementById('variations-grid'); // Changed ID from variation-grid
        grid.innerHTML = movie.variations.map(v => `
            <div class="poster-card" onclick="app.selectVariation('${v.id}')">
                <img src="/static/posters/${v.image}" alt="${v.title}">
                <p>${v.title}</p>
            </div>
        `).join('');

        // this.showStep('step-variation'); // Replaced with nextStep() to match existing flow
    },

    updateVariationPhotoPreview() {
        const container = document.getElementById('variation-photos');
        container.innerHTML = this.state.photos.map((photo, index) => `
            <div class="photo-card" style="text-align: center;">
                <img src="${photo.url}" class="photo-thumb" alt="Foto ${index + 1}">
                <p style="margin-top: 5px; font-size: 0.9rem;">Posição ${index + 1}</p>
            </div>
        `).join('');
    },

    swapPhotosInVariation() {
        if (this.state.photos.length === 2) {
            // Swap elements in array
            [this.state.photos[0], this.state.photos[1]] = [this.state.photos[1], this.state.photos[0]];
            this.updateVariationPhotoPreview();
            // Also update the main camera preview just in case user goes back
            this.updatePhotoPreview();
        }
    },

    selectVariation(variationId) {
        this.state.selectedVariation = variationId;
        this.processSwap();
    },

    async processSwap() {
        const formData = new FormData();
        formData.append('poster_id', this.state.selectedVariation); // Sending variation ID as poster_id
        formData.append('person_count', this.state.peopleCount);

        // Get Multiswap Toggle State
        const useMultiswap = document.getElementById('use-multiswap')?.checked || false;
        formData.append('use_multiswap', useMultiswap);

        this.state.photos.forEach((photo, index) => {
            formData.append('user_images', photo.blob, `person_${index}.jpg`);
        });

        // Go to Result
        this.nextStep();
        const resultImg = document.getElementById('result-image');
        const loading = document.getElementById('loading');
        resultImg.style.display = 'none';
        loading.style.display = 'block';

        try {
            const response = await fetch('/api/swap', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();

            if (data.success) {
                resultImg.src = data.result_url;
                resultImg.style.display = 'block';
                document.getElementById('download-link').href = data.result_url;
            } else {
                alert('Erro ao criar poster: ' + data.message);
                this.prevStep(); // Back to Variation Selection
            }
        } catch (error) {
            console.error('Error processing swap:', error);
            alert('Erro de conexão.');
            this.prevStep();
        } finally {
            loading.style.display = 'none';
        }
    },

    nextStep() {
        document.querySelector(`#step-${this.getStepName(this.state.step)}`).classList.remove('active');
        this.state.step++;
        document.querySelector(`#step-${this.getStepName(this.state.step)}`).classList.add('active');
    },

    prevStep() {
        const currentStepName = this.getStepName(this.state.step);
        document.querySelector(`#step-${currentStepName}`).classList.remove('active');

        this.state.step--;
        const prevStepName = this.getStepName(this.state.step);
        document.querySelector(`#step-${prevStepName}`).classList.add('active');

        // Handle specific step logic when going back
        if (prevStepName === 'camera') {
            this.startCamera();
            this.state.photos = [];
            this.updatePhotoPreview();
            this.updateCameraTitle();
            document.getElementById('btn-swap-order').style.display = 'none';
        } else if (prevStepName === 'people') {
            this.stopCamera();
        }
    },

    getStepName(step) {
        const steps = { 1: 'people', 2: 'camera', 3: 'poster', 4: 'variation', 5: 'result' };
        return steps[step];
    },

    stopCamera() {
        if (this.state.stream) {
            this.state.stream.getTracks().forEach(track => track.stop());
            this.state.stream = null;
        }
    },

    reset() {
        location.reload();
    }
};

// Initialize
document.addEventListener('DOMContentLoaded', () => app.init());
