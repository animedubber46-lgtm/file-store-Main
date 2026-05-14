import os
from dotenv import load_dotenv

# Load .env and OVERRIDE any existing env vars (fixes conflicts)
load_dotenv(override=True)

class Config:
    """Configuration manager for bot settings"""

    # API Credentials
    API_ID: int = int(os.getenv("API_ID", 0))
    API_HASH: str = os.getenv("API_HASH", "")
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")

    # Owner ID
    OWNER_ID: int = int(os.getenv("OWNER_ID", 0))

    # Database
    MONGO_URI: str = os.getenv("MONGO_URI", "")

    # Log Channel
    LOG_CHANNEL: int = int(os.getenv("LOG_CHANNEL", 0))

    # Bot Settings
    BOT_USERNAME: str = os.getenv("BOT_USERNAME", "")
    BOT_NAME: str = os.getenv("BOT_NAME", "Premium File Share Bot")

    # Optional
    REDIS_URL: str = os.getenv("REDIS_URL", "")
    THUMBNAIL_URL: str = os.getenv("THUMBNAIL_URL", "")

    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", os.urandom(32).hex())

    # File size limit (2GB)
    MAX_FILE_SIZE: int = 2 * 1024 * 1024 * 1024

    # Allowed file types
    ALLOWED_MIME_TYPES = [
        "video/", "image/", "audio/",
        "application/pdf", "application/zip",
        "application/x-rar-compressed",
        "application/x-7z-compressed",
        "text/plain", "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ]

    # Welcome images for random selection
    WELCOME_IMAGES = [
        "https://t4.ftcdn.net/jpg/18/54/74/05/360_F_1854740501_5CCCcI174xoDRAzQMDdsUTXBWpQovZbK.jpg",
        "https://img.freepik.com/free-photo/anime-style-group-boys-spending-time-together-enjoying-their-friendship_23-2151479344.jpg",
        "https://4kwallpapers.com/images/wallpapers/the-shorekeeper-5120x3662-25523.jpg",
        "https://4kwallpapers.com/images/walls/thumbs_2t/24840.jpg",
        "https://4kwallpapers.com/images/walls/thumbs_2t/23044.jpg",
        "https://4kwallpapers.com/images/walls/thumbs_2t/22996.jpg"
    ]

    # Button color codes
    COLORS = {
        "red": "🔴",
        "blue": "🔵",
        "green": "🟢",
        "yellow": "🟡",
        "white": "⚪"
    }

    def validate(self):
        """Validate all required configuration variables"""
        required_vars = {
            "API_ID": self.API_ID,
            "API_HASH": self.API_HASH,
            "BOT_TOKEN": self.BOT_TOKEN,
            "OWNER_ID": self.OWNER_ID,
            "MONGO_URI": self.MONGO_URI,
            "LOG_CHANNEL": self.LOG_CHANNEL
        }

        missing = [key for key, value in required_vars.items()
                   if value is None or value == 0 or value == ""]

        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

        return True