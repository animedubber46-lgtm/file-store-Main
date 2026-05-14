from pyrogram.types import Message
from pyrogram import filters

from utils.security import Security
from utils.logger import Logger
from database.db import Database

# Store batch session data (shared with batch handler)
batch_sessions = {}

async def media_handler(bot_manager, message: Message):
    """Handle all media uploads"""
    db = bot_manager.db
    user_id = message.from_user.id

    # Check if part of batch
    if user_id in batch_sessions:
        await _add_to_batch(bot_manager, message)
        return

    # Regular single file upload
    await _handle_single_media(bot_manager, message)


async def _handle_single_media(bot_manager, message: Message):
    """Process single media upload with protection"""
    db = bot_manager.db
    user_id = message.from_user.id

    media, file_type, file_name, file_size, mime_type = _extract_media_info(message)

    if not media:
        return

    # Validate size
    from config.settings import Config
    if file_size > Config.MAX_FILE_SIZE:
        await message.reply(
            f"❌ File too large. Max: {Security.format_size(Config.MAX_FILE_SIZE)}"
        )
        return

    # Generate secure token
    token_manager = bot_manager.token_manager
    access_token = token_manager.generate_access_token(user_id, media.file_id)

    # Store in database with protection
    await db.add_file(
        file_id=media.file_id,
        user_id=user_id,
        chat_id=message.chat.id,
        message_id=message.message_id,
        file_type=file_type,
        file_name=file_name,
        file_size=file_size,
        mime_type=mime_type,
        protected=True,
        token=access_token
    )

    await db.update_stats("files_shared", 1)

    caption = (
        f"✅ **File Securely Uploaded**\n\n"
        f"📁 **{file_name}**\n"
        f"📦 Type: {file_type.capitalize()}\n"
        f"💾 Size: {Security.format_size(file_size)}\n"
        f"🔐 Protected: Yes\n\n"
        f"📋 Use `/genlink` to create access link\n"
        f"📦 Or use `/batch` to add to batch"
    )

    await message.reply(caption)


async def _add_to_batch(bot_manager, message: Message):
    """Add media to active batch session"""
    user_id = message.from_user.id
    session = batch_sessions.get(user_id)

    if not session:
        return

    if len(session["files"]) >= 100:
        await message.reply("❌ Batch limit reached (100 files max).")
        return

    media, file_type, file_name, file_size, mime_type = _extract_media_info(message)

    if not media:
        await message.reply("❌ Unsupported media type.")
        return

    # Generate token
    token_manager = bot_manager.token_manager
    access_token = token_manager.generate_access_token(user_id, media.file_id)

    # Store file
    await bot_manager.db.db.files.insert_one({
        "file_id": media.file_id,
        "user_id": user_id,
        "chat_id": message.chat.id,
        "message_id": message.message_id,
        "file_type": file_type,
        "file_name": file_name,
        "file_size": file_size,
        "mime_type": mime_type,
        "is_premium_only": True,
        "access_token": access_token,
        "created_at": datetime.utcnow()
    })

    session["files"].append({
        "file_id": media.file_id,
        "file_type": file_type,
        "file_name": file_name,
        "file_size": file_size,
        "access_token": access_token,
        "message_id": message.message_id
    })

    await message.reply(
        f"📁 **Added to Batch** ({len(session['files'])}/100)\n"
        f"**{file_name}**\n"
        f"Size: {Security.format_size(file_size)}"
    )

    await bot_manager.db.update_stats("files_in_batches", 1)


def _extract_media_info(message: Message):
    """Extract media details from message"""
    media = None
    file_type = "document"
    file_name = "Unknown"
    file_size = 0
    mime_type = ""

    if message.video:
        media = message.video
        file_type = "video"
        file_name = media.file_name or f"video_{media.file_id[:8]}"
        file_size = media.file_size or 0
        mime_type = "video/mp4"

    elif message.document:
        media = message.document
        file_type = "document"
        file_name = media.file_name or f"doc_{media.file_id[:8]}"
        file_size = media.file_size or 0
        mime_type = media.mime_type or ""

    elif message.photo:
        media = message.photo
        file_type = "photo"
        file_name = f"photo_{media.file_id[:8]}.jpg"
        file_size = media.file_size or 0
        mime_type = "image/jpeg"

    elif message.audio:
        media = message.audio
        file_type = "audio"
        file_name = media.file_name or f"audio_{media.file_id[:8]}"
        file_size = media.file_size or 0
        mime_type = media.mime_type or "audio/mpeg"

    return media, file_type, file_name, file_size, mime_type


async def cancelbatch_command(bot_manager, message: Message):
    """Cancel active batch session"""
    user_id = message.from_user.id

    if user_id in batch_sessions:
        del batch_sessions[user_id]
        await message.reply("✅ Batch session cancelled.")
    else:
        await message.reply("❌ No active batch session.")