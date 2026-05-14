import hashlib
import secrets
import string
from datetime import datetime, timedelta
from typing import Optional, Tuple
import jwt
from jwt import encode as jwt_encode, decode as jwt_decode, ExpiredSignatureError

class Security:
    """Security utilities for token generation and verification"""

    SECRET_KEY = "your-secret-key-change-this-in-production"  # Should come from env
    ALGORITHM = "HS256"
    TOKEN_EXPIRE_HOURS = 24

    @classmethod
    def generate_token(cls, user_id: int, file_id: str = None) -> str:
        """Generate JWT token for secure access"""
        payload = {
            "user_id": user_id,
            "file_id": file_id,
            "exp": datetime.utcnow() + timedelta(hours=cls.TOKEN_EXPIRE_HOURS),
            "iat": datetime.utcnow()
        }
        return jwt_encode(payload, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def verify_token(cls, token: str) -> Tuple[bool, Optional[dict]]:
        """Verify JWT token and return payload"""
        try:
            payload = jwt_decode(token, cls.SECRET_KEY, algorithms=[cls.ALGORITHM])
            return True, payload
        except ExpiredSignatureError:
            return False, {"error": "Token expired"}
        except Exception as e:
            return False, {"error": str(e)}

    @staticmethod
    def generate_random_string(length: int = 8) -> str:
        """Generate random alphanumeric string"""
        chars = string.ascii_letters + string.digits
        return ''.join(secrets.choice(chars) for _ in range(length))

    @staticmethod
    def generate_file_token() -> str:
        """Generate unique file access token"""
        timestamp = str(int(datetime.utcnow().timestamp()))
        random = secrets.token_urlsafe(16)
        return hashlib.sha256(f"{timestamp}{random}".encode()).hexdigest()[:32]

    @staticmethod
    def hash_user_id(user_id: int) -> str:
        """Hash user ID for storage"""
        return hashlib.sha256(str(user_id).encode()).hexdigest()[:16]

    @staticmethod
    def obfuscate_file_id(file_id: str) -> str:
        """Obfuscate file ID for security"""
        # Simple encoding - can be enhanced
        from base64 import b64encode
        return b64encode(file_id.encode()).decode().rstrip("=")

    @staticmethod
    def deobfuscate_file_id(obf_id: str) -> str:
        """Deobfuscate file ID"""
        from base64 import b64decode
        padded = obf_id + "=" * (4 - len(obf_id) % 4)
        try:
            return b64decode(padded).decode()
        except:
            return None

    @staticmethod
    def sanitize_caption(caption: str, max_length: int = 1024) -> str:
        """Sanitize caption text"""
        if not caption:
            return ""
        # Remove potentially harmful characters
        caption = caption.replace("<", "&lt;").replace(">", "&gt;")
        if len(caption) > max_length:
            caption = caption[:max_length-3] + "..."
        return caption

    @staticmethod
    def validate_file_size(file_size: int, max_size: int) -> bool:
        """Validate file size"""
        return file_size <= max_size

    @staticmethod
    def format_size(size_bytes: int) -> str:
        """Format bytes to human readable"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"

    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Validate URL format"""
        from urllib.parse import urlparse
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False