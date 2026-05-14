from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram import filters
import asyncio
import uuid
from datetime import datetime

from utils.helpers import UI, BotMessages, Formatter
from utils.security import Security
from utils.tokens import TokenManager
from utils.middleware import Middleware
from utils.logger import Logger
from database.db import Database
from config.settings import Config

# Store replied media in temp
pending_genlink = {}

async def genlink_command(bot_manager, message: Message):
    """Generate secure link for replied media"""
    db = bot_manager.db
    user_id = message.from_user.id

    # Check if replying to media
    if not message.reply_to_message:
        await message.reply(
            "**Generate Secure Link**\n\n"
            "Reply to a video, photo, or document with `/genlink` to create a secure access link.\n\n"
            "Example:\n"
            "1. Send or forward a video\n"
            "2. Reply to it: `/genlink`"
        )
        return

    # Check if the replied message has media
    replied = message.reply_to_message
    media = None
    file_type = "document"
    file_name = "Unknown"
    file_size = 0
    mime_type = ""

    if replied.video:
        media = replied.video
        file_type = "video"
        file_name = media.file_name or f"video_{media.file_id[:8]}"
        file_size = media.file_size or 0
        mime_type = "video/mp4"
    elif replied.document:
        media = replied.document
        file_type = "document"
        file_name = media.file_name or f"doc_{media.file_id[:8]}"
        file_size = media.file_size or 0
        mime_type = media.mime_type or ""
    elif replied.photo:
        media = replied.photo
        file_type = "photo"
        file_name = f"photo_{media.file_id[:8]}.jpg"
        file_size = media.file_size or 0
        mime_type = "image/jpeg"
    elif replied.audio:
        media = replied.audio
        file_type = "audio"
        file_name = media.file_name or f"audio_{media.file_id[:8]}"
        file_size = media.file_size or 0
        mime_type = media.mime_type or "audio/mpeg"

    if not media:
        await message.reply("❌ No media found in the replied message.")
        return

    # Validate file size
    if file_size > Config.MAX_FILE_SIZE:
        await message.reply(
            f"❌ File too large. Maximum allowed: {Security.format_size(Config.MAX_FILE_SIZE)}"
        )
        return

    # Generate secure token
    token_manager = bot_manager.token_manager
    access_token = token_manager.generate_access_token(user_id, media.file_id)

    # Store file info in database
    await db.add_file(
        file_id=media.file_id,
        user_id=user_id,
        chat_id=message.chat.id,
        message_id=replied.message_id,
        file_type=file_type,
        file_name=file_name,
        file_size=file_size,
        mime_type=mime_type,
        protected=True,
        token=access_token
    )

    # Create access link
    bot_username = bot_manager.bot.me.username
    access_link = f"https://t.me/{bot_username}?start={access_token}"

    # Create response message
    caption = (
        f"✅ **Secure Link Generated**\n\n"
        f"📁 **File:** `{file_name}`\n"
        f"📦 **Type:** `{file_type.capitalize()}`\n"
        f"💾 **Size:** `{Formatter.file_size(file_size)}`\n"
        f"🔐 **Protected:** Yes\n\n"
        f"🔗 **Access Link:**\n`{access_link}`\n\n"
        f"⚠️ Link expires in 24 hours.\n"
        f"👑 Premium users can stream directly."
    )

    # Inline buttons
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔗 Open Link", url=access_link)],
        [InlineKeyboardButton("👑 Get Premium", callback_data="premium")],
        [InlineKeyboardButton("🔄 Regenerate", callback_data="regenerate_link")]
    ])

    await message.reply(caption, reply_markup=keyboard)

    # Stats update
    await db.update_stats("links_generated", 1)
    await bot_manager.logger.log_file_upload(user_id, file_name, file_size, media.file_id)


async def regenerate_link_callback(bot_manager, callback_query):
    """Regenerate link for file"""
    user_id = callback_query.from_user.id

    # Get user's latest file
    files = await bot_manager.db.get_user_files(user_id)
    if not files:
        await callback_query.answer("No file found to regenerate.", show_alert=True)
        return

    latest_file = files[-1]

    # Generate new token
    token_manager = bot_manager.token_manager
    new_token = token_manager.generate_access_token(user_id, latest_file["file_id"])

    # Update file record
    await bot_manager.db.db.files.update_one(
        {"file_id": latest_file["file_id"]},
        {"$set": {"access_token": new_token}}
    )

    bot_username = bot_manager.bot.me.username
    new_link = f"https://t.me/{bot_username}?start={new_token}"

    await callback_query.message.edit_text(
        f"✅ **Link Regenerated**\n\n"
        f"🔗 **New Link:**\n`{new_link}`\n\n"
        f"⚠️ Old link is now invalid.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔗 Copy Link", url=new_link)],
            [InlineKeyboardButton("🔄 Regenerate Again", callback_data="regenerate_link")]
        ])
    )
    await callback_query.answer()