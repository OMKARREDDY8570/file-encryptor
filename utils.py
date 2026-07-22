import os
import time
import secrets
import string
from werkzeug.utils import secure_filename

def secure_delete(file_path: str, passes: int = 1) -> bool:
    """Overwrites file content with random bytes before unlinking for secure deletion."""
    if not file_path or not os.path.exists(file_path):
        return False
    
    try:
        size = os.path.getsize(file_path)
        with open(file_path, 'wb') as f:
            for _ in range(passes):
                f.seek(0)
                f.write(os.urandom(size))
                f.flush()
                os.fsync(f.fileno())
        os.remove(file_path)
        return True
    except Exception as e:
        print(f"Error securely deleting {file_path}: {e}")
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
        except Exception:
            return False

def generate_random_password(length: int = 16, include_uppercase: bool = True, include_digits: bool = True, include_symbols: bool = True) -> str:
    """Generates a cryptographically strong random password."""
    length = max(8, min(64, length))
    chars = string.ascii_lowercase
    if include_uppercase:
        chars += string.ascii_uppercase
    if include_digits:
        chars += string.digits
    if include_symbols:
        chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"

    # Ensure at least one char of each selected pool is present
    password = []
    password.append(secrets.choice(string.ascii_lowercase))
    if include_uppercase:
        password.append(secrets.choice(string.ascii_uppercase))
    if include_digits:
        password.append(secrets.choice(string.digits))
    if include_symbols:
        password.append(secrets.choice("!@#$%^&*()_+-=[]{}|;:,.<>?"))

    while len(password) < length:
        password.append(secrets.choice(chars))

    # Shuffle securely
    for i in range(len(password) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        password[i], password[j] = password[j], password[i]

    return "".join(password)

def format_file_size(size_in_bytes: int) -> str:
    """Formats bytes into human readable string (e.g. 2.4 MB)."""
    if size_in_bytes is None or size_in_bytes < 0:
        return "0 B"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_in_bytes < 1024.0:
            return f"{size_in_bytes:.2f} {unit}"
        size_in_bytes /= 1024.0
    return f"{size_in_bytes:.2f} PB"

def sanitize_filename(filename: str) -> str:
    """Sanitizes user filename and protects against path traversal attacks."""
    clean = secure_filename(filename)
    if not clean or clean.startswith('.'):
        clean = f"secure_file_{int(time.time())}"
    return clean

def cleanup_stale_files(folder_path: str, max_age_seconds: int = 3600):
    """Scans folder and securely removes files older than max_age_seconds."""
    if not os.path.exists(folder_path):
        return
    now = time.time()
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            try:
                file_age = now - os.path.getmtime(file_path)
                if file_age > max_age_seconds:
                    secure_delete(file_path)
            except Exception as e:
                print(f"Error cleaning up file {file_path}: {e}")
