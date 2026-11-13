/**
 * Secure File Encryptor - Main JavaScript Engine
 */

document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initDragAndDrop();
    initPasswordStrength();
    initPasswordGenerators();
    initFormProgress();
    initHistoryActions();
    initCursorOilEffect();
});

/* Decorative pointer treatment; does not interact with file or form behavior. */
function initCursorOilEffect() {
    const layer = document.getElementById('cursorOilLayer');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!layer || reducedMotion || !window.matchMedia('(pointer: fine)').matches) return;

    let lastSplash = 0;
    document.addEventListener('pointermove', (event) => {
        if (event.pointerType !== 'mouse') return;

        const now = performance.now();
        if (now - lastSplash < 55) return;
        lastSplash = now;

        const splash = document.createElement('span');
        splash.className = 'oil-splash';
        splash.style.left = `${event.clientX}px`;
        splash.style.top = `${event.clientY}px`;
        splash.style.setProperty('--splash-angle', `${Math.random() * 360}deg`);
        splash.style.setProperty('--splash-size', `${5 + Math.random() * 9}px`);
        layer.appendChild(splash);
        splash.addEventListener('animationend', () => splash.remove(), { once: true });
    }, { passive: true });
}

/* ==========================================
   1. Theme Management
   ========================================== */
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);

    const themeBtn = document.getElementById('themeToggleBtn');
    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(newTheme);
            showToast(`Switched to ${newTheme} mode`, 'info');
        });
    }
}

function updateThemeIcon(theme) {
    const iconEl = document.getElementById('themeIcon');
    if (iconEl) {
        iconEl.textContent = theme === 'dark' ? '🌙' : '☀️';
    }
}

/* ==========================================
   2. Toast Notification Engine
   ========================================== */
function showToast(message, type = 'info') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    const icon = type === 'success' ? '✅' : type === 'error' ? '❌' : type === 'warning' ? '⚠️' : 'ℹ️';
    toast.innerHTML = `<span>${icon}</span> <div>${message}</div>`;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

/* ==========================================
   3. Drag & Drop File Upload
   ========================================== */
function initDragAndDrop() {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');

    if (!dropzone || !fileInput) return;

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => dropzone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => dropzone.classList.remove('dragover'), false);
    });

    dropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelection(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelection(e.target.files[0]);
        }
    });

    dropzone.addEventListener('click', () => fileInput.click());
}

function handleFileSelection(file) {
    const infoCard = document.getElementById('fileInfoCard');
    const nameEl = document.getElementById('infoFilename');
    const sizeEl = document.getElementById('infoSize');
    const typeEl = document.getElementById('infoType');
    const hashEl = document.getElementById('infoHash');

    if (nameEl) nameEl.textContent = file.name;
    if (sizeEl) sizeEl.textContent = formatBytes(file.size);
    if (typeEl) typeEl.textContent = file.name.split('.').pop().toUpperCase() || 'BINARY';
    if (hashEl) hashEl.textContent = 'Calculating SHA-256...';

    if (infoCard) infoCard.classList.add('active');

    // Calculate SHA-256 via API
    const formData = new FormData();
    formData.append('file', file);

    fetch('/upload', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.success && hashEl) {
            hashEl.textContent = data.sha256;
        } else if (hashEl) {
            hashEl.textContent = 'Computed locally';
        }
    })
    .catch(() => {
        if (hashEl) hashEl.textContent = 'Unavailable';
    });
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/* ==========================================
   4. Password Strength Engine
   ========================================== */
function initPasswordStrength() {
    const passwordInput = document.getElementById('passwordInput');
    const strengthBar = document.getElementById('strengthBar');
    const toggleBtn = document.getElementById('togglePasswordBtn');

    if (toggleBtn && passwordInput) {
        toggleBtn.addEventListener('click', () => {
            const isPassword = passwordInput.type === 'password';
            passwordInput.type = isPassword ? 'text' : 'password';
            toggleBtn.textContent = isPassword ? '👁️‍🗨️' : '👁️';
        });
    }

    if (passwordInput && strengthBar) {
        passwordInput.addEventListener('input', (e) => {
            const pwd = e.target.value;
            const score = calculatePasswordStrength(pwd);

            strengthBar.className = 'strength-bar';
            if (pwd.length === 0) return;

            if (score <= 2) strengthBar.classList.add('strength-weak');
            else if (score === 3) strengthBar.classList.add('strength-medium');
            else if (score === 4) strengthBar.classList.add('strength-strong');
            else strengthBar.classList.add('strength-excellent');
        });
    }
}

function calculatePasswordStrength(password) {
    let score = 0;
    if (!password) return 0;
    if (password.length >= 8) score++;
    if (password.length >= 12) score++;
    if (/[A-Z]/.test(password)) score++;
    if (/[0-9]/.test(password)) score++;
    if (/[^A-Za-z0-9]/.test(password)) score++;
    return score;
}

/* ==========================================
   5. Password Generator Handler
   ========================================== */
function initPasswordGenerators() {
    const genBtn = document.getElementById('generatePasswordBtn');
    const passwordInput = document.getElementById('passwordInput');

    if (genBtn && passwordInput) {
        genBtn.addEventListener('click', (e) => {
            e.preventDefault();
            fetch('/api/password?length=16')
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        passwordInput.value = data.password;
                        passwordInput.type = 'text';
                        passwordInput.dispatchEvent(new Event('input'));
                        
                        // Copy to clipboard automatically
                        navigator.clipboard.writeText(data.password).then(() => {
                            showToast('Generated strong password & copied to clipboard!', 'success');
                        });
                    }
                })
                .catch(() => showToast('Failed to generate password', 'error'));
        });
    }
}

/* ==========================================
   6. AJAX Form Progress Engine
   ========================================== */
function initFormProgress() {
    const cryptoForm = document.getElementById('cryptoForm');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressPercent = document.getElementById('progressPercent');
    const resultBox = document.getElementById('resultBox');

    if (!cryptoForm) return;

    cryptoForm.addEventListener('submit', (e) => {
        e.preventDefault();

        const formData = new FormData(cryptoForm);
        const actionUrl = cryptoForm.getAttribute('action');

        if (!formData.get('file') || formData.get('file').size === 0) {
            showToast('Please select a file first.', 'error');
            return;
        }

        if (!formData.get('password')) {
            showToast('Password is required.', 'error');
            return;
        }

        if (progressContainer) progressContainer.style.display = 'block';
        if (resultBox) resultBox.style.display = 'none';

        const xhr = new XMLHttpRequest();
        xhr.open('POST', actionUrl, true);
        xhr.setRequestHeader('X-Requested-With', 'XMLHttpRequest');

        xhr.upload.onprogress = (e) => {
            if (e.lengthComputable) {
                const percent = Math.round((e.loaded / e.total) * 100);
                if (progressBarFill) progressBarFill.style.width = percent + '%';
                if (progressPercent) progressPercent.textContent = percent + '%';
            }
        };

        xhr.onload = () => {
            if (xhr.status >= 200 && xhr.status < 300) {
                try {
                    const resp = JSON.parse(xhr.responseText);
                    if (resp.success) {
                        showToast('Operation completed successfully!', 'success');
                        if (resultBox) {
                            resultBox.style.display = 'block';
                            const downloadBtn = document.getElementById('downloadResultBtn');
                            if (downloadBtn) {
                                downloadBtn.href = resp.download_url;
                            }
                        }
                    } else {
                        showToast(resp.error || 'Operation failed.', 'error');
                    }
                } catch (err) {
                    showToast('Unexpected server response.', 'error');
                }
            } else {
                try {
                    const resp = JSON.parse(xhr.responseText);
                    showToast(resp.error || 'Request failed.', 'error');
                } catch (err) {
                    showToast('Operation error.', 'error');
                }
            }
        };

        xhr.onerror = () => showToast('Network connection error.', 'error');
        xhr.send(formData);
    });
}

/* ==========================================
   7. History Table Action Handlers
   ========================================== */
function initHistoryActions() {
    const clearBtn = document.getElementById('clearHistoryBtn');
    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            if (!confirm('Are you sure you want to wipe all history? Physical files will be deleted.')) return;

            fetch('/history/clear', {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    showToast(data.message, 'success');
                    setTimeout(() => window.location.reload(), 800);
                }
            });
        });
    }
}
