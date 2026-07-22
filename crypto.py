import os
import hashlib
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC_HEADER = b'SFE1'  # Secure File Encryptor v1 Header Magic Bytes
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32          # AES-256

class CryptoEngine:
    @staticmethod
    def derive_key(password: str, salt: bytes, iterations: int = 100000) -> bytes:
        """Derives a 256-bit AES key from password and salt using PBKDF2HMAC-SHA256."""
        if isinstance(password, str):
            password = password.encode('utf-8')
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=KEY_SIZE,
            salt=salt,
            iterations=iterations,
        )
        return kdf.derive(password)

    @staticmethod
    def calculate_sha256(file_path: str) -> str:
        """Computes SHA-256 hash of a file efficiently in chunks."""
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            while chunk := f.read(65536):
                sha256.update(chunk)
        return sha256.hexdigest()

    @staticmethod
    def calculate_bytes_sha256(data: bytes) -> str:
        """Computes SHA-256 hash of raw byte data."""
        return hashlib.sha256(data).hexdigest()

    @classmethod
    def encrypt_file(cls, input_path: str, output_path: str, password: str) -> dict:
        """
        Encrypts file at input_path with password using AES-256-GCM.
        Saves output to output_path and returns file metadata.
        """
        salt = os.urandom(SALT_SIZE)
        nonce = os.urandom(NONCE_SIZE)
        key = cls.derive_key(password, salt)
        aesgcm = AESGCM(key)

        original_hash = cls.calculate_sha256(input_path)
        original_size = os.path.getsize(input_path)

        with open(input_path, 'rb') as f_in:
            plaintext = f_in.read()

        # AESGCM encrypt appends 16-byte authentication tag to ciphertext
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)

        with open(output_path, 'wb') as f_out:
            f_out.write(MAGIC_HEADER)
            f_out.write(salt)
            f_out.write(nonce)
            f_out.write(ciphertext)

        encrypted_size = os.path.getsize(output_path)
        encrypted_hash = cls.calculate_sha256(output_path)

        return {
            'original_size': original_size,
            'encrypted_size': encrypted_size,
            'original_hash': original_hash,
            'encrypted_hash': encrypted_hash
        }

    @classmethod
    def decrypt_file(cls, input_path: str, output_path: str, password: str) -> dict:
        """
        Decrypts file at input_path with password using AES-256-GCM.
        Validates magic header, salt, nonce, and tag. Raises ValueError on wrong password/tampered file.
        """
        with open(input_path, 'rb') as f_in:
            header = f_in.read(len(MAGIC_HEADER))
            if header != MAGIC_HEADER:
                raise ValueError("Invalid file format. File is not an SFE encrypted archive or is corrupted.")

            salt = f_in.read(SALT_SIZE)
            nonce = f_in.read(NONCE_SIZE)
            ciphertext = f_in.read()

        if len(salt) != SALT_SIZE or len(nonce) != NONCE_SIZE:
            raise ValueError("Corrupted file header or truncated file.")

        key = cls.derive_key(password, salt)
        aesgcm = AESGCM(key)

        try:
            plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        except Exception:
            raise ValueError("Decryption failed! Incorrect password or corrupted payload tag.")

        with open(output_path, 'wb') as f_out:
            f_out.write(plaintext)

        decrypted_size = os.path.getsize(output_path)
        decrypted_hash = cls.calculate_sha256(output_path)

        return {
            'decrypted_size': decrypted_size,
            'decrypted_hash': decrypted_hash
        }
