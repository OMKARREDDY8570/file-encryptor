# Cipher Studio

A private file protection and recovery workspace built with Python Flask, Cryptography (AES-256-GCM), HTML, CSS, and JavaScript.

## Features
- **AES-256-GCM Authenticated Encryption**: Implements PBKDF2HMAC key derivation with 100,000 iterations, cryptographically secure random 16-byte salts, 12-byte nonces, and GCM authentication tags.
- **Integrity Verification**: Automatic pre/post SHA-256 hash calculation for zero data corruption guarantee.
- **Modern responsive UI**: Dark and light themes, file drag-and-drop, and a subtle cursor effect that respects reduced-motion preferences.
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

## Deploy on Render

This repository includes a Render Blueprint in `render.yaml`.

1. In Render, choose **New → Blueprint** and connect this GitHub repository.
2. Select the branch you want to deploy (for example, `main`).
3. Review the `secure-file-encryptor` web service and deploy the Blueprint.

Render installs dependencies with `pip install -r requirements.txt` and starts the app with `gunicorn app:app`. The Blueprint generates a `SECRET_KEY` and sets the upload limit. Pushes to the connected branch can then trigger deployments.

The app falls back to SQLite when `DATABASE_URL` is not set. Render's default filesystem is ephemeral, so local database contents and uploaded files are not durable across service replacement or restart. Configure a persistent disk and/or a managed PostgreSQL database for data that must persist; the app already supports `DATABASE_URL`.

---

## ❤️ Support My Work

If you find this project useful, consider supporting its development.

[![Donate with Razorpay](https://img.shields.io/badge/Donate-Razorpay-blue?style=for-the-badge&logo=razorpay)](https://razorpay.me/@omkarreddy)
