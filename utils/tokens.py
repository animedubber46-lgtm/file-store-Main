import hashlib
import hmac
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
from cryptography.fernet import Fernet
import base64

class TokenManager:
    """Secure token generation and validation system"""

    def __init__(self, secret_key: bytes = None):
        # Use provided key or default
        if secret_key is None:
            secret_key = b"default-secret-key-change-in-production-32bytes-long"
        # Ensure 32-byte key for Fernet
        if isinstance(secret_key, str):
            secret_key = secret_key.encode()
        self.key = base64.urlsafe_b64encode(secret_key.ljust(32, b'\0')[:32])
        self.cipher = Fernet(self.key)
        self.encryption_key = secret_key

    @classmethod
    def from_config(cls, config):
        """Create TokenManager from Config object"""
        return cls(config.SECRET_KEY.encode())

    def generate_access_token(self, user_id: int, file_id: str = None,
                            lifetime_hours: int = 24) -> str:
        """Generate encrypted access token"""
        payload = {
            "uid": user_id,
            "fid": file_id,
            "exp": (datetime.utcnow() + timedelta(hours=lifetime_hours)).timestamp(),
            "iat": datetime.utcnow().timestamp(),
            "nonce": hashlib.sha256(str(datetime.utcnow().timestamp()).encode()).hexdigest()[:8]
        }

        payload_bytes = json.dumps(payload).encode()
        encrypted = self.cipher.encrypt(payload_bytes)
        token = base64.urlsafe_b64encode(encrypted).decode()
        return token

    def verify_token(self, token: str) -> Tuple[bool, Optional[Dict]]:
        """Verify and decrypt token"""
        try:
            encrypted = base64.urlsafe_b64decode(token.encode())
            payload_bytes = self.cipher.decrypt(encrypted)
            payload = json.loads(payload_bytes)

            # Check expiration
            if payload["exp"] < datetime.utcnow().timestamp():
                return False, {"error": "Token expired"}

            return True, payload
        except Exception as e:
            return False, {"error": f"Invalid token: {str(e)}"}

    def generate_short_token(self, length: int = 8) -> str:
        """Generate short random token for file IDs"""
        import secrets
        import string
        chars = string.ascii_uppercase + string.digits
        return ''.join(secrets.choice(chars) for _ in range(length))

    def generate_file_token(self, file_id: str) -> str:
        """Generate HMAC-signed file token"""
        message = f"{file_id}{datetime.utcnow().timestamp()}".encode()
        signature = hmac.new(self.encryption_key, message, hashlib.sha256).hexdigest()[:16]
        return f"{file_id}:{signature}"

    def verify_file_token(self, token: str) -> Tuple[bool, str]:
        """Verify file token and return original file_id if valid"""
        try:
            file_id, signature = token.split(":")
            expected = hmac.new(self.encryption_key,
                               f"{file_id}".encode(),
                               hashlib.sha256).hexdigest()[:16]
            if hmac.compare_digest(signature, expected):
                return True, file_id
            return False, None
        except:
            return False, None

    @staticmethod
    def generate_batch_token(batch_id: str, user_id: int) -> str:
        """Generate batch access token"""
        from utils.helpers import generate_batch_id
        return f"BATCH_{batch_id}_{user_id}_{int(datetime.utcnow().timestamp())}"

    def hash_user_access(self, user_id: int) -> str:
        """Create consistent hash for user access tracking"""
        return hashlib.sha256(f"{user_id}_{self.encryption_key.decode()}".encode()).hexdigest()[:32]