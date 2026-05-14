from pyrogram.types import Message, CallbackQuery
from typing import Optional, Tuple, List
from functools import wraps
import asyncio

from utils.helpers import UI
from utils.logger import Logger

class Middleware:
    """Middleware handlers for access control"""

    def __init__(self, bot_manager):
        self.bot = bot_manager
        self.db = bot_manager.db
        self.logger = bot_manager.logger

    async def check_premium(self, user_id: int) -> Tuple[bool, Optional[dict]]:
        """Check if user has premium access"""
        is_premium = await self.db.is_premium(user_id)
        if is_premium:
            # Update last activity
            await self.db.update_user_activity(user_id)
            return True, await self.db.get_premium(user_id)
        return False, None

    async def check_force_sub(self, user_id: int) -> Tuple[bool, List[dict]]:
        """Check force subscription status"""
        channels = await self.db.get_fsub_channels()
        if not channels:
            return True, []

        bot = self.bot.bot
        not_subscribed = []

        for channel in channels:
            channel_id = channel["channel_id"]
            try:
                member = await bot.get_chat_member(channel_id, user_id)
                if member.status not in ["member", "administrator", "creator"]:
                    not_subscribed.append(channel)
            except Exception as e:
                self.logger.error(f"Error checking subscription: {e}")
                not_subscribed.append(channel)

        return len(not_subscribed) == 0, not_subscribed

    def require_premium(self, func):
        """Decorator to require premium access"""
        @wraps(func)
        async def wrapper(update, *args, **kwargs):
            user_id = update.from_user.id if hasattr(update, 'from_user') else update.message.from_user.id

            is_premium, prem_data = await self.check_premium(user_id)

            if not is_premium:
                from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

                keyboard = InlineKeyboardMarkup([
                    [InlineKeyboardButton("👑 Get Premium", callback_data="premium")],
                    [InlineKeyboardButton("📩 Contact Owner", url="https://t.me/A_Gatherers_isekai_In_Hindi")]
                ])

                msg_text = (
                    "❌ **Premium Access Required**\n\n"
                    "🔒 This feature is only available for premium users.\n\n"
                    "💎 Upgrade to premium to unlock:\n"
                    "• Unlimited file access\n"
                    "• Batch sharing\n"
                    "• Priority support\n"
                    "• No download restrictions\n\n"
                    "Click the button below to get premium!"
                )

                if hasattr(update, 'message'):
                    await update.message.reply(msg_text, reply_markup=keyboard)
                elif hasattr(update, 'callback_query'):
                    await update.callback_query.message.reply(msg_text, reply_markup=keyboard)

                return

            return await func(update, *args, **kwargs)
        return wrapper

    def require_admin(self, func):
        """Decorator to require admin privileges"""
        @wraps(func)
        async def wrapper(update, *args, **kwargs):
            user_id = update.from_user.id if hasattr(update, 'from_user') else update.message.from_user.id

            is_admin = await self.db.is_admin(user_id)
            is_owner = user_id == self.bot.config.OWNER_ID

            if not (is_admin or is_owner):
                from pyrogram.types import InlineKeyboardMarkup
                keyboard = InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 Back", callback_data="start")]
                ])

                if hasattr(update, 'message'):
                    await update.message.reply(
                        "⛔ You don't have permission to use this command.",
                        reply_markup=keyboard
                    )
                return

            return await func(update, *args, **kwargs)
        return wrapper

    def require_subscription(self, func):
        """Decorator to require force subscription"""
        @wraps(func)
        async def wrapper(update, *args, **kwargs):
            user_id = update.from_user.id if hasattr(update, 'from_user') else update.message.from_user.id

            # Owners bypass subscription check
            if user_id == self.bot.config.OWNER_ID:
                return await func(update, *args, **kwargs)

            is_subscribed, not_subscribed = await self.check_force_sub(user_id)

            if not is_subscribed and not_subscribed:
                from pyrogram.types import InlineKeyboardMarkup

                keyboard = UI.force_sub_keyboard([
                    {
                        "channel_id": c["channel_id"],
                        "channel_username": c["channel_username"],
                        "title": c["title"]
                    }
                    for c in not_subscribed
                ])

                msg_text = (
                    "🔒 **Subscription Required**\n\n"
                    "Please join our required channels to continue:\n\n"
                )

                if hasattr(update, 'message'):
                    await update.message.reply(msg_text, reply_markup=keyboard)
                elif hasattr(update, 'callback_query'):
                    await update.callback_query.answer("Join required channels first!", show_alert=True)
                    await update.callback_query.message.reply(msg_text, reply_markup=keyboard)

                return

            return await func(update, *args, **kwargs)
        return wrapper

    def owner_only(self, func):
        """Decorator for owner-only commands"""
        @wraps(func)
        async def wrapper(update, *args, **kwargs):
            user_id = update.from_user.id if hasattr(update, 'from_user') else update.message.from_user.id

            if user_id != self.bot.config.OWNER_ID:
                from pyrogram.types import InlineKeyboardMarkup
                keyboard = InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 Home", callback_data="start")]
                ])

                if hasattr(update, 'message'):
                    await update.message.reply(
                        "⛔ This command is owner-only.",
                        reply_markup=keyboard
                    )
                return

            return await func(update, *args, **kwargs)
        return wrapper


class RateLimiter:
    """Rate limiter using Redis or in-memory"""

    def __init__(self, redis_url: str = None):
        self.redis = None
        self.memory_store = {}
        if redis_url:
            try:
                import redis.asyncio as redis
                self.redis = redis.from_url(redis_url)
            except:
                pass

    async def is_limited(self, key: str, limit: int, period: int) -> bool:
        """Check if key is rate limited"""
        current = await self._increment(key, period)
        return current > limit

    async def _increment(self, key: str, period: int) -> int:
        """Increment counter with expiry"""
        if self.redis:
            pipe = self.redis.pipeline()
            await pipe.incr(key)
            await pipe.expire(key, period)
            result = await pipe.execute()
            return result[0]
        else:
            # In-memory fallback
            import time
            now = time.time()
            if key not in self.memory_store:
                self.memory_store[key] = []

            # Clean old timestamps
            self.memory_store[key] = [t for t in self.memory_store[key]
                                     if now - t < period]

            self.memory_store[key].append(now)
            return len(self.memory_store[key])