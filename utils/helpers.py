import random
import string
from datetime import datetime
from typing import Optional, Dict, Any
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config.settings import Config

class UI:
    """UI helper for creating consistent inline keyboards"""

    # Color mappings
    COLORS = {
        "red": "🔴",
        "blue": "🔵",
        "green": "🟢",
        "yellow": "🟡",
        "white": "⚪",
        "purple": "🟣",
        "orange": "🟠"
    }

    # Emoji mapping for common actions
    EMOJIS = {
        "home": "🏠",
        "help": "❓",
        "premium": "👑",
        "settings": "⚙️",
        "back": "↩️",
        "refresh": "🔄",
        "join": "📢",
        "broadcast": "📡",
        "files": "📁",
        "batch": "📦",
        "stats": "📊",
        "admin": "🛡️",
        "owner": "👑",
        "channel": "📣",
        "link": "🔗",
        "lock": "🔒",
        "unlock": "🔓",
        "download": "⬇️",
        "upload": "⬆️",
        "user": "👤",
        "ban": "🚫",
        "check": "✅",
        "cross": "❌",
        "warning": "⚠️",
        "info": "ℹ️",
        "support": "💬",
        "about": "ℹ️"
    }

    @staticmethod
    def button(text: str, callback_data: str = None, url: str = None,
               color: str = "blue") -> Dict:
        """Create inline button with styling"""
        emoji = UI.COLORS.get(color, UI.COLORS["blue"])
        button = {"text": f"{emoji} {text}"}
        if callback_data:
            button["callback_data"] = callback_data
        elif url:
            button["url"] = url
        return button

    @staticmethod
    def row(*buttons) -> list:
        """Create button row"""
        return list(buttons)

    @staticmethod
    def keyboard(*rows) -> InlineKeyboardMarkup:
        """Create complete inline keyboard"""
        buttons = []
        for row in rows:
            buttons.append([UI._create_button(b) for b in row])
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def _create_button(btn: Dict) -> InlineKeyboardButton:
        """Convert dict to InlineKeyboardButton"""
        if "url" in btn:
            return InlineKeyboardButton(text=btn["text"], url=btn["url"])
        else:
            return InlineKeyboardButton(
                text=btn["text"],
                callback_data=btn.get("callback_data", "")
            )

    @staticmethod
    def start_keyboard(is_premium: bool = False, is_admin: bool = False,
                       is_subscribed: bool = True) -> InlineKeyboardMarkup:
        """Main start page keyboard"""
        rows = [
            [UI.button("Help", "help", color="blue"),
             UI.button("Premium", "premium" if not is_premium else "premium_info", color="green")],
            [UI.button("Refresh", "refresh", color="red"),
             UI.button("Join Channel", "join_channel", color="blue")],
            [UI.button("Support", "support", color="green"),
             UI.button("About", "about", color="red")]
        ]

        if is_admin:
            rows.insert(0, [UI.button("Admin Panel", "admin_panel", color="purple")])

        return UI.keyboard(*rows)

    @staticmethod
    def premium_keyboard(is_premium: bool) -> InlineKeyboardMarkup:
        """Premium purchase/usage keyboard"""
        if is_premium:
            return UI.keyboard(
                [UI.button("My Premium Status", "premium_status", color="green")],
                [UI.button("Renew Premium", "premium_renew", color="blue")],
                [UI.button("Contact Owner", "contact_owner", color="red")]
            )
        else:
            return UI.keyboard(
                [UI.button("Get Premium", "get_premium", color="green")],
                [UI.button("Premium Benefits", "premium_benefits", color="blue")],
                [UI.button("Contact Owner", "contact_owner", color="red")]
            )

    @staticmethod
    def admin_keyboard() -> InlineKeyboardMarkup:
        """Admin control panel keyboard"""
        return UI.keyboard(
            [UI.button("Generate Link", "cmd_genlink", color="green"),
             UI.button("Batch Upload", "cmd_batch", color="blue")],
            [UI.button("Broadcast", "cmd_broadcast", color="purple"),
             UI.button("Add Admin", "cmd_addadmin", color="yellow")],
            [UI.button("Force Sub Settings", "cmd_fsub", color="red"),
             UI.button("Bot Settings", "cmd_settings", color="white")],
            [UI.button("User Stats", "cmd_stats", color="blue"),
             UI.button("Back to Home", "start", color="green")]
        )

    @staticmethod
    def force_sub_keyboard(channels: list) -> InlineKeyboardMarkup:
        """Force subscription verification keyboard"""
        rows = []
        for channel in channels:
            username = channel.get("channel_username", "")
            if username:
                rows.append([UI.button(
                    f"Join {channel.get('title', 'Channel')}",
                    f"https://t.me/{username}",
                    url=True,
                    color="blue"
                )])
        rows.append([UI.button("Refresh Status", "check_fsub", color="green")])
        return UI.keyboard(*rows)

    @staticmethod
    def batch_keyboard(batch_id: str, is_premium: bool = True) -> InlineKeyboardMarkup:
        """Batch sharing keyboard"""
        rows = []
        if is_premium:
            rows.append([UI.button("Open Batch", f"batch_{batch_id}", color="green")])
        else:
            rows.append([UI.button("Get Premium to Access", "premium", color="red")])
        return UI.keyboard(*rows)

    @staticmethod
    def file_keyboard(file_id: str, is_premium: bool = True,
                      batch_id: str = None) -> InlineKeyboardMarkup:
        """Single file access keyboard"""
        rows = []
        if is_premium:
            rows.append([UI.button("Download/Stream", f"file_{file_id}", color="green")])
            if batch_id:
                rows.append([UI.button("View Full Batch", f"batch_{batch_id}", color="blue")])
        else:
            rows.append([UI.button("Get Premium to Access", "premium", color="red")])
        return UI.keyboard(*rows)

    @staticmethod
    def confirmation_keyboard(yes_callback: str, no_callback: str) -> InlineKeyboardMarkup:
        """Yes/No confirmation keyboard"""
        return UI.keyboard(
            [UI.button("Yes", yes_callback, color="green"),
             UI.button("No", no_callback, color="red")]
        )

    @staticmethod
    def pagination_keyboard(current_page: int, total_pages: int,
                            base_callback: str) -> InlineKeyboardMarkup:
        """Pagination navigation keyboard"""
        rows = []
        nav_buttons = []

        if current_page > 1:
            nav_buttons.append(UI.button("◀️ Prev", f"{base_callback}_page_{current_page-1}", color="blue"))

        nav_buttons.append(UI.button(f"Page {current_page}/{total_pages}", "status", color="white"))

        if current_page < total_pages:
            nav_buttons.append(UI.button("Next ▶️", f"{base_callback}_page_{current_page+1}", color="blue"))

        rows.append(nav_buttons)
        rows.append([UI.button("Close", "close", color="red")])

        return UI.keyboard(*rows)


class BotMessages:
    """Message helper with styled text"""

    @staticmethod
    def header(text: str, emoji: str = "ℹ️") -> str:
        """Create formatted header message"""
        return f"{emoji} **{text}**\n\n"

    @staticmethod
    def section(title: str, content: str) -> str:
        """Create section with title and content"""
        return f"**{title}**\n{content}\n\n"

    @staticmethod
    def error(text: str) -> str:
        """Error message"""
        return f"❌ **Error**\n{text}"

    @staticmethod
    def success(text: str) -> str:
        """Success message"""
        return f"✅ **Success**\n{text}"

    @staticmethod
    def warning(text: str) -> str:
        """Warning message"""
        return f"⚠️ **Warning**\n{text}"

    @staticmethod
    def premium_badge(is_premium: bool) -> str:
        """Premium status badge"""
        return "👑 Premium" if is_premium else "🆓 Free"

    @staticmethod
    def format_user_info(user) -> str:
        """Format user information"""
        return (f"**User Info**\n"
                f"ID: `{user.id}`\n"
                f"Username: @{user.username or 'N/A'}\n"
                f"Name: {user.first_name or 'N/A'}\n"
                f"Premium: {BotMessages.premium_badge(user.is_premium) if hasattr(user, 'is_premium') else 'N/A'}")

    @staticmethod
    def format_stats(stats: Dict) -> str:
        """Format statistics message"""
        return (f"📊 **Bot Statistics**\n\n"
                f"👥 Total Users: `{stats.get('users', 0):,}`\n"
                f"👑 Premium Users: `{stats.get('premium_users', 0):,}`\n"
                f"📁 Files Shared: `{stats.get('files_shared', 0):,}`\n"
                f"📦 Batches Created: `{stats.get('batches_created', 0):,}`\n"
                f"📡 Broadcasts Sent: `{stats.get('broadcasts_sent', 0):,}`\n"
                f"⏱️ Uptime: `{stats.get('uptime', 'N/A')}`")

    @staticmethod
    def welcome_image_url() -> str:
        """Get random welcome image"""
        return random.choice(Config.WELCOME_IMAGES)

    WELCOME_CAPTION = (f"✨ Welcome to Premium Anime File Share Bot ✨\n\n"
                       f"🔐 Secure Premium Streaming\n"
                       f"📁 Protected File Sharing\n"
                       f"🎬 Watch Videos Without Forward Access\n"
                       f"⚡ Fast & Secure Links\n"
                       f"👑 Premium Access Required\n\n"
                       f"Use the buttons below to continue.")


class Formatter:
    """Text formatting utilities"""

    @staticmethod
    def code(text: str) -> str:
        """Wrap text in code block"""
        return f"`{text}`"

    @staticmethod
    def bold(text: str) -> str:
        """Bold text"""
        return f"**{text}**"

    @staticmethod
    def italic(text: str) -> str:
        """Italic text"""
        return f"*{text}*"

    @staticmethod
    def underline(text: str) -> str:
        """Underline text"""
        return f"__{text}__"

    @staticmethod
    def spoiler(text: str) -> str:
        """Spoiler (hidden) text"""
        return f"||{text}||"

    @staticmethod
    def file_size(size_bytes: int) -> str:
        """Format file size"""
        from utils.security import Security
        return Security.format_size(size_bytes)

    @staticmethod
    def time_ago(dt) -> str:
        """Relative time from datetime"""
        now = datetime.utcnow()
        diff = now - dt

        if diff.days > 30:
            return f"{diff.days // 30} months ago"
        elif diff.days > 0:
            return f"{diff.days} days ago"
        elif diff.seconds > 3600:
            return f"{diff.seconds // 3600} hours ago"
        elif diff.seconds > 60:
            return f"{diff.seconds // 60} minutes ago"
        else:
            return "just now"


def generate_batch_id() -> str:
    """Generate unique batch ID"""
    timestamp = str(int(datetime.utcnow().timestamp()))
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"BATCH_{timestamp}_{random_str}"


def parse_button_data(data: str) -> tuple:
    """Parse callback button data"""
    parts = data.split("_")
    action = parts[0] if parts else ""
    args = parts[1:] if len(parts) > 1 else []
    return action, args