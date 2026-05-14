from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram import filters
import asyncio
from datetime import datetime

from utils.helpers import UI
from utils.logger import Logger
from database.db import Database

# Store broadcast sessions
broadcast_sessions = {}


async def broadcast_command(bot_manager, message: Message):
    """Start broadcast to all users (admin only)"""
    db = bot_manager.db
    user_id = message.from_user.id

    # Check admin permission
    if not await db.is_admin(user_id):
        await message.reply("⛔ Admin only command.")
        return

    if user_id in broadcast_sessions:
        await message.reply(
            "⚠️ You have an active broadcast session.\n"
            "Complete it or use `/cancelbroadcast` to cancel."
        )
        return

    broadcast_sessions[user_id] = {
        "step": "waiting_message",
        "started_at": datetime.now()
    }

    await message.reply(
        "📡 **Broadcast Message**\n\n"
        "Send the message you want to broadcast (text, photo, video, or document).\n\n"
        "This will be sent to all bot users."
    )


async def cancelbroadcast_command(bot_manager, message: Message):
    """Cancel broadcast session"""
    user_id = message.from_user.id

    if user_id in broadcast_sessions:
        del broadcast_sessions[user_id]
        await message.reply("✅ Broadcast cancelled.")
    else:
        await message.reply("❌ No active broadcast session.")


async def handle_broadcast_message(bot_manager, message: Message):
    """Process broadcast media/text"""
    user_id = message.from_user.id

    if user_id not in broadcast_sessions:
        return

    session = broadcast_sessions[user_id]

    if session["step"] != "waiting_message":
        return

    # Store broadcast content
    session["content"] = {
        "text": message.text or message.caption or "",
        "media_type": None,
        "media_file_id": None,
        "parse_mode": message.parse_mode or "markdown"
    }

    if message.photo:
        session["content"]["media_type"] = "photo"
        session["content"]["media_file_id"] = message.photo.file_id
    elif message.video:
        session["content"]["media_type"] = "video"
        session["content"]["media_file_id"] = message.video.file_id
    elif message.document:
        session["content"]["media_type"] = "document"
        session["content"]["media_file_id"] = message.document.file_id

    session["step"] = "waiting_confirmation"

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Confirm Broadcast", callback_data="broadcast_confirm")],
        [InlineKeyboardButton("❌ Cancel", callback_data="broadcast_cancel")]
    ])

    preview = (
        f"📡 **Broadcast Preview**\n\n"
        f"{session['content']['text'] or '[Media]'}\n\n"
        f"⚠️ This will be sent to ALL users.\n"
        f"Continue?"
    )

    if message.photo:
        await message.reply_photo(
            photo=message.photo.file_id,
            caption=preview,
            reply_markup=keyboard
        )
    else:
        await message.reply(preview, reply_markup=keyboard)


async def handle_broadcast_callback(bot_manager, callback_query):
    """Handle broadcast confirmation"""
    user_id = callback_query.from_user.id

    if user_id not in broadcast_sessions:
        await callback_query.answer("No active broadcast session.", show_alert=True)
        return

    session = broadcast_sessions[user_id]
    data = callback_query.data

    if data == "broadcast_cancel":
        await callback_query.message.edit_text("❌ Broadcast cancelled.")
        del broadcast_sessions[user_id]
        await callback_query.answer()
        return

    if data == "broadcast_confirm":
        await callback_query.message.edit_text("📡 Broadcasting... Please wait.")

        # Get all non-banned users
        all_users = await bot_manager.db.db.users.find({"is_banned": False}).to_list(None)
        total = len(all_users)
        sent = 0
        failed = 0

        content = session["content"]
        bot = bot_manager.bot

        for user in all_users:
            try:
                target_id = user["user_id"]

                if content["media_type"] == "photo":
                    await bot.send_photo(
                        chat_id=target_id,
                        photo=content["media_file_id"],
                        caption=content["text"],
                        parse_mode=content["parse_mode"]
                    )
                elif content["media_type"] == "video":
                    await bot.send_video(
                        chat_id=target_id,
                        video=content["media_file_id"],
                        caption=content["text"],
                        parse_mode=content["parse_mode"]
                    )
                elif content["media_type"] == "document":
                    await bot.send_document(
                        chat_id=target_id,
                        document=content["media_file_id"],
                        caption=content["text"],
                        parse_mode=content["parse_mode"]
                    )
                else:
                    await bot.send_message(
                        chat_id=target_id,
                        text=content["text"],
                        parse_mode=content["parse_mode"]
                    )

                sent += 1
                await asyncio.sleep(0.05)  # Rate limit

            except Exception as e:
                failed += 1

        blocked = total - sent - failed

        result_msg = (
            f"✅ **Broadcast Completed**\n\n"
            f"📊 Total: `{total}`\n"
            f"✓ Sent: `{sent}`\n"
            f"✗ Failed: `{failed}`\n"
            f"🚫 Blocked: `{blocked}`"
        )

        await callback_query.message.edit_text(result_msg)

        # Update stats
        await bot_manager.db.update_stats("broadcasts_sent", 1)
        await bot_manager.logger.log_broadcast(sent, failed, total, user_id)

        del broadcast_sessions[user_id]
        await callback_query.answer()