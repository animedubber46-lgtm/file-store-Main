from pyrogram.types import Message
from pyrogram import filters
import random
import asyncio

from config.settings import Config
from utils.helpers import UI, BotMessages, Formatter
from utils.middleware import Middleware
from utils.logger import Logger

async def start_command(bot_manager, message: Message):
    """Handle /start command"""
    db = bot_manager.db
    user = message.from_user
    user_id = user.id

    # Check if user is banned
    if await db.is_banned(user_id):
        await message.reply("❌ You are banned from using this bot.")
        return

    # Add user to database
    await db.add_user(
        user_id=user_id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )

    # Check if user is premium
    is_premium = await db.is_premium(user_id)

    # Check force subscription
    fsub_channels = await db.get_fsub_channels()
    is_subscribed = True

    if fsub_channels:
        is_subscribed, _ = await Middleware(bot_manager).check_force_sub(user_id)

    # Send welcome image
    welcome_img = BotMessages.welcome_image_url()

    try:
        await message.reply_photo(
            photo=welcome_img,
            caption=BotMessages.WELCOME_CAPTION,
            reply_markup=UI.start_keyboard(is_premium, False, is_subscribed)
        )
    except Exception as e:
        # Fallback to text only
        await message.reply(
            BotMessages.WELCOME_CAPTION,
            reply_markup=UI.start_keyboard(is_premium, False, is_subscribed)
        )

    # Log user start
    asyncio.create_task(bot_manager.logger.log_action(
        action="start",
        user_id=user_id,
        username=user.username or "N/A"
    ))

    # Update stats
    await db.update_stats("start_count", 1)


async def help_command(bot_manager, message: Message):
    """Handle /help command"""
    help_text = (
        "📖 **Bot Commands & Usage**\n\n"
        "**User Commands:**\n"
        "• `/start` - Start the bot\n"
        "• `/help` - Show this help message\n\n"

        "**Premium Users Only:**\n"
        "• `/genlink` - Generate secure link for replied media\n"
        "• `/batch` - Create batch of files\n"
        "• `/custombatch` - Custom batch with title\n\n"

        "**Admin Commands:**\n"
        "• `/addadmin <user_id>` - Add admin (owner only)\n"
        "• `/premium <user_id> [days]` - Give premium access\n"
        "• `/broadcast` - Send message to all users\n"
        "• `/fsub <channel>` - Add force-sub channel\n"
        "• `/rsub <channel>` - Remove force-sub channel\n"
        "• `/settings` - Bot settings\n\n"

        "**Features:**\n"
        "🔐 Secure file sharing with hidden sources\n"
        "👑 Premium-only content access\n"
        "📢 Force subscription system\n"
        "📦 Batch file sharing\n"
        "📡 Broadcast to all users\n"
        "🎬 Stream videos without download\n"
        "⏱️ Auto-expiring temporary links\n\n"

        "**Need help?** Contact @A_Gatherers_isekai_In_Hindi"
    )

    await message.reply(help_text)