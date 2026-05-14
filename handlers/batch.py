from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram import filters
import asyncio
import uuid
from datetime import datetime

from utils.security import Security
from database.db import Database
from config.settings import Config
from .media import batch_sessions, _extract_media_info

# bot_manager reference will be passed

async def batch_command(bot_manager, message: Message):
    """Start batch upload"""
    user_id = message.from_user.id

    if user_id in batch_sessions:
        await message.reply(
            "⚠️ You already have an active batch.\n"
            "Complete it or `/cancelbatch`."
        )
        return

    batch_sessions[user_id] = {
        "files": [],
        "title": None,
        "started_at": datetime.utcnow()
    }

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Done", callback_data="batch_done")],
        [InlineKeyboardButton("❌ Cancel", callback_data="batch_cancel")],
        [InlineKeyboardButton("📝 Set Title", callback_data="batch_title")]
    ])

    await message.reply(
        "📦 **Batch Upload**\n\n"
        "Send all files to include.\n"
        "• Videos, photos, docs supported\n"
        "• Max 100 files\n\n"
        "Click **Done** when finished.",
        reply_markup=keyboard
    )


async def custombatch_command(bot_manager, message: Message):
    """Start batch with custom title"""
    user_id = message.from_user.id

    if user_id in batch_sessions:
        await message.reply("⚠️ Active batch. Use `/cancelbatch` first.")
        return

    args = message.text.split(maxsplit=1)
    title = args[1][:100] if len(args) > 1 else "My Batch"

    batch_sessions[user_id] = {
        "files": [],
        "title": title,
        "started_at": datetime.utcnow(),
        "custom": True
    }

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Done", callback_data="batch_done")],
        [InlineKeyboardButton("❌ Cancel", callback_data="batch_cancel")],
        [InlineKeyboardButton("✏️ Change Title", callback_data="batch_title")]
    ])

    await message.reply(
        f"📦 **Batch: {title}**\n\n"
        "Send files then click Done.",
        reply_markup=keyboard
    )


async def handle_batch_callback(bot_manager, callback_query: CallbackQuery):
    """Handle batch UI callbacks"""
    user_id = callback_query.from_user.id
    data = callback_query.data

    if user_id not in batch_sessions:
        await callback_query.answer("No active batch.", show_alert=True)
        return

    session = batch_sessions[user_id]

    if data == "batch_done":
        if not session["files"]:
            await callback_query.message.edit_text("❌ Empty batch. Add files first.")
            return

        # Create batch
        batch_id = str(uuid.uuid4())[:8]
        tokens = []

        for file in session["files"]:
            tokens.append({
                "file_id": file["file_id"],
                "token": file["access_token"]
            })

        title = session.get("title") or f"Batch {datetime.now().strftime('%Y%m%d_%H%M')}"

        total_size = sum(f["file_size"] for f in session["files"])

        await bot_manager.db.db.batches.insert_one({
            "batch_id": batch_id,
            "user_id": user_id,
            "title": title,
            "files": tokens,
            "file_count": len(tokens),
            "created_at": datetime.utcnow()
        })

        await bot_manager.db.update_stats("batches_created", 1)

        bot_username = bot_manager.bot.me.username
        batch_link = f"https://t.me/{bot_username}?start=batch_{batch_id}"

        file_list = "\n".join([f"• `{f['file_name']}`" for f in session["files"][:10]])
        if len(session["files"]) > 10:
            file_list += f"\n• ... and {len(session['files']) - 10} more"

        await callback_query.message.edit_text(
            f"✅ **Batch Created**\n\n"
            f"📦 Title: {title}\n"
            f"📁 Files: {len(session['files'])}\n"
            f"💾 Size: {Security.format_size(total_size)}\n\n"
            f"**Files:**\n{file_list}\n\n"
            f"🔗 Link:\n`{batch_link}`\n\n"
            f"⚠️ Expires in 24h. Premium users only."
        )

        del batch_sessions[user_id]

    elif data == "batch_cancel":
        await callback_query.message.edit_text("❌ Batch cancelled.")
        del batch_sessions[user_id]

    elif data == "batch_title":
        await callback_query.message.edit_text(
            "✍️ **Set Title**\n\n"
            "Reply with your batch title."
        )
        batch_sessions[user_id]["awaiting_title"] = True

    await callback_query.answer()


# Re-export cancelbatch from media
async def cancelbatch_command(bot_manager, message: Message):
    """Cancel batch session"""
    from .media import cancelbatch_command as media_cancelbatch
    await media_cancelbatch(bot_manager, message)