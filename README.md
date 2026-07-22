# Secure File Encryptor 🛡️🔒

A high-performance, modern web application for military-grade file encryption and decryption built with Python Flask, Cryptography (AES-256-GCM), and pure HTML5/CSS3/JavaScript (Glassmorphism design).

## Features
- **AES-256-GCM Authenticated Encryption**: Implements PBKDF2HMAC key derivation with 100,000 iterations, cryptographically secure random 16-byte salts, 12-byte nonces, and GCM authentication tags.
- **Integrity Verification**: Automatic pre/post SHA-256 hash calculation for zero data corruption guarantee.
- **Glassmorphism UI**: Ultra-modern, responsive interface with CSS custom properties, smooth transitions, drag & drop zones, and dynamic dark/light themes.
- **Security Utilities**: Built-in entropy-driven password generator, live password strength meter, secure multi-pass file overwriting on deletion.
- **Zero Passwords Stored**: Key derivation happens in-memory only. No encryption keys or passwords are ever logged or saved to database.
- **Render Ready**: Native `render.yaml` and `Procfile` support out of the box.

## Setup & Running Locally

### On Windows:
```cmd
py -m pip install -r requirements.txt
py app.py
```

### On Linux / macOS:
```bash
pip install -r requirements.txt
python app.py
```

Open in browser: `http://localhost:5000`

## Production Deployment on Render
Deploy directly to Render with standard Python runtime:
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
