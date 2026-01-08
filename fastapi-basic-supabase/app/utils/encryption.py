from cryptography.fernet import Fernet
import base64
from typing import Optional

from app.config import settings


class FieldEncryption:
    """Field-level encryption utility."""

    def __init__(self):
        # Ensure the key is properly formatted
        key = settings.encryption_key
        if isinstance(key, str):
            key = key.encode()

        # If key is base64 encoded, decode it
        try:
            decoded_key = base64.urlsafe_b64decode(key)
            if len(decoded_key) == 32:
                key = decoded_key
        except Exception:
            pass

        # If key is not 32 bytes, generate from the provided key
        if len(key) != 32:
            key = base64.urlsafe_b64encode(key[:32].ljust(32, b"0"))
        else:
            key = base64.urlsafe_b64encode(key)

        self.cipher = Fernet(key)

    def encrypt(self, data: str) -> str:
        """Encrypt a string field."""
        if not data:
            return data

        encrypted_data = self.cipher.encrypt(data.encode())
        return base64.urlsafe_b64encode(encrypted_data).decode()

    def decrypt(self, encrypted_data: str) -> Optional[str]:
        """Decrypt a string field."""
        if not encrypted_data:
            return encrypted_data

        try:
            decoded_data = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted_data = self.cipher.decrypt(decoded_data)
            return decrypted_data.decode()
        except Exception:
            return None


# Global encryption instance
field_encryption = FieldEncryption()


def encrypt_field(data: str) -> str:
    """Encrypt a field value."""
    return field_encryption.encrypt(data)


def decrypt_field(encrypted_data: str) -> Optional[str]:
    """Decrypt a field value."""
    return field_encryption.decrypt(encrypted_data)
