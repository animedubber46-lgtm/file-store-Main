import logging
from datetime import datetime
from typing import Optional, Dict, Any
from pyrogram.types import Message
from pyrogram import Client
import asyncio

class Logger:
    """Advanced logger with Telegram channel integration"""

    def __init__(self, log_channel_id: int):
        self.log_channel_id = log_channel_id
        self.logger = logging.getLogger("bot")
        self._pending_logs = []

        # File handler
        handler = logging.FileHandler("bot.log", encoding='utf-8')
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

    async def log_to_channel(self, message: str, parse_mode: str = "markdown"):
        """Send log message to Telegram log channel"""
        try:
            from bot.client import bot_manager
            if bot_manager and bot_manager.bot:
                await bot_manager.bot.send_message(
                    chat_id=self.log_channel_id,
                    text=f"[{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}] {message}",
                    parse_mode=parse_mode
                )
        except Exception as e:
            self.logger.error(f"Failed to send log to channel: {e}")

    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)
        asyncio.create_task(self.log_to_channel(f"ℹ️ INFO: {message}"))

    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
        asyncio.create_task(self.log_to_channel(f"⚠️ WARNING: {message}"))

    def error(self, message: str, exc_info: bool = False):
        """Log error message"""
        self.logger.error(message, exc_info=exc_info)
        asyncio.create_task(self.log_to_channel(f"❌ ERROR: {message}"))

    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)

    def critical(self, message: str):
        """Log critical error"""
        self.logger.critical(message)
        asyncio.create_task(self.log_to_channel(f"🚨 CRITICAL: {message}", parse_mode="html"))

    async def log_action(self, action: str, user_id: int, username: str = None,
                        details: Dict = None, admin_id: int = None):
        """Log admin/user action with details"""
        log_msg = (
            f"**Action:** {action}\n"
            f"**User:** `{user_id}` (@{username or 'N/A'})"
        )
        if admin_id:
            log_msg += f"\n**Admin:** `{admin_id}`"
        if details:
            log_msg += f"\n**Details:** `{details}`"

        await self.log_to_channel(log_msg)

    async def log_file_upload(self, user_id: int, file_name: str,
                              file_size: int, file_id: str):
        """Log file upload"""
        size_mb = file_size / (1024 * 1024)
        await self.log_to_channel(
            f"📁 **File Uploaded**\n"
            f"User: `{user_id}`\n"
            f"File: `{file_name}`\n"
            f"Size: `{size_mb:.2f} MB`\n"
            f"ID: `{file_id}`"
        )

    async def log_broadcast(self, sent: int, failed: int, total: int, admin_id: int):
        """Log broadcast statistics"""
        await self.log_to_channel(
            f"📡 **Broadcast Completed**\n"
            f"Admin: `{admin_id}`\n"
            f"Total: `{total}`\n"
            f"Sent: `{sent}`\n"
            f"Failed: `{failed}`"
        )

    async def log_premium_change(self, user_id: int, action: str,
                                 duration: int = None, added_by: int = None):
        """Log premium status change"""
        log_msg = f"👑 **Premium {action.title()}**\nUser: `{user_id}`"
        if duration:
            log_msg += f"\nDuration: `{duration} days`"
        if added_by:
            log_msg += f"\nBy: `{added_by}`"
        await self.log_to_channel(log_msg)

    async def log_error(self, error: Exception, context: str = None, user_id: int = None):
        """Log error with context"""
        error_msg = f"❌ **ERROR**\n{type(error).__name__}: {str(error)}"
        if context:
            error_msg += f"\nContext: {context}"
        if user_id:
            error_msg += f"\nUser: `{user_id}`"
        await self.log_to_channel(error_msg)

    def get_recent_logs(self, lines: int = 50) -> list:
        """Get recent log entries"""
        try:
            with open("bot.log", "r", encoding='utf-8') as f:
                logs = f.readlines()
                return logs[-lines:] if len(logs) > lines else logs
        except FileNotFoundError:
            return ["No logs found"]