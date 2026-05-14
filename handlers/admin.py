from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram import filters
import asyncio

from utils.helpers import UI, BotMessages, Formatter
from utils.middleware import Middleware
from utils.security import Security
from utils.logger import Logger
from utils.tokens import TokenManager
from config.settings import Config

# Store temp data during operations
temp_data = {}

async def premium_command(bot_manager, message: Message):
    """Give/remove premium access (owner only)"""
    db = bot_manager.db
    logger = bot_manager.logger

    # Parse command
    args = message.text.split()[1:]

    if not args:
        usage = (
            "**Premium Management**\n\n"
            "Usage:\n"
            "• `/premium USER_ID [DAYS]` - Give premium\n"
            "• `/premium USER_ID -Remove` - Remove premium\n\n"
            "Example:\n"
            "`/premium 123456789 30` → 30 days premium"
        )
        await message.reply(usage)
        return

    try:
        user_id = int(args[0])
        duration = 30  # Default 30 days

        if len(args) > 1:
            if args[1] == "-Remove" or args[1] == "remove":
                # Remove premium
                await db.remove_premium(user_id)
                await message.reply(
                    f"✅ Removed premium from user `{user_id}`"
                )
                await logger.log_premium_change(user_id, "removed")
            else:
                duration = int(args[1])
                # Add premium
                await db.add_premium(
                    user_id=user_id,
                    duration_days=duration,
                    added_by=message.from_user.id
                )
                await message.reply(
                    f"✅ Granted premium to user `{user_id}` for {duration} days"
                )
                await logger.log_premium_change(user_id, "granted", duration, message.from_user.id)
    except ValueError:
        await message.reply("❌ Invalid user ID. Use numeric ID.")
    except Exception as e:
        await message.reply(f"❌ Error: {str(e)}")
        logger.error(f"Premium command error: {e}")


async def addadmin_command(bot_manager, message: Message):
    """Add admin (owner only)"""
    db = bot_manager.db
    logger = bot_manager.logger

    args = message.text.split()[1:]

    if not args:
        await message.reply(
            "**Add Admin**\n\n"
            "Usage: `/addadmin USER_ID`\n"
            "Example: `/addadmin 123456789`"
        )
        return

    try:
        user_id = int(args[0])

        # Check user exists
        user = await db.get_user(user_id)
        if not user:
            await message.reply("❌ User not found in database.")
            return

        await db.add_admin(
            user_id=user_id,
            added_by=message.from_user.id,
            permissions=["genlink", "broadcast", "batch", "fsub"]
        )

        # Notify the new admin
        try:
            await bot_manager.bot.send_message(
                user_id,
                "🎉 **You are now an admin!**\n\n"
                "You have access to admin commands:\n"
                "• `/genlink` - Generate secure links\n"
                "• `/batch` - Batch sharing\n"
                "• `/broadcast` - Send messages\n"
                "• `/fsub` - Manage force-sub\n\n"
                "Use `/help` for more info."
            )
        except:
            pass

        await message.reply(
            f"✅ User `{user_id}` is now an admin"
        )
        await logger.log_action(
            action="add_admin",
            user_id=user_id,
            admin_id=message.from_user.id
        )
    except ValueError:
        await message.reply("❌ Invalid user ID.")
    except Exception as e:
        await message.reply(f"❌ Error: {str(e)}")
        logger.error(f"Add admin error: {e}")


async def ban_command(bot_manager, message: Message):
    """Ban user (admin only)"""
    db = bot_manager.db
    logger = bot_manager.logger

    if not await db.is_admin(message.from_user.id):
        await message.reply("⛔ Admin only command.")
        return

    args = message.text.split()[1:]

    if not args:
        await message.reply("Usage: `/ban USER_ID [REASON]`")
        return

    try:
        user_id = int(args[0])
        reason = " ".join(args[1:]) if len(args) > 1 else "No reason provided"

        await db.ban_user(user_id, reason)

        await message.reply(f"✅ Banned user `{user_id}`")
        await logger.log_action("ban", {"user_id": user_id, "reason": reason},
                               message.from_user.id)
    except ValueError:
        await message.reply("❌ Invalid user ID.")


async def unban_command(bot_manager, message: Message):
    """Unban user (admin only)"""
    db = bot_manager.db
    args = message.text.split()[1:]

    if not args:
        await message.reply("Usage: `/unban USER_ID`")
        return

    try:
        user_id = int(args[0])
        await db.unban_user(user_id)
        await message.reply(f"✅ Unbanned user `{user_id}`")
    except ValueError:
        await message.reply("❌ Invalid user ID.")


# Additional admin commands can be added here