from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram import filters
import asyncio

from config.settings import Config
from utils.helpers import UI
from utils.middleware import Middleware
from utils.logger import Logger
from database.db import Database

# Store pending fsub operations
pending_fsub = {}

async def fsub_command(bot_manager, message: Message):
    """Add force-sub channel (owner/admin)"""
    db = bot_manager.db
    user_id = message.from_user.id

    # Only owner can manage fsub
    if user_id != Config.OWNER_ID:
        await message.reply("⛔ Owner only command.")
        return

    args = message.text.split()[1:]

    if not args:
        await message.reply(
            "📢 **Force-Sub Management**\n\n"
            "Usage:\n"
            "• `/fsub add CHANNEL_ID USERNAME` - Add channel\n"
            "• `/fsub remove CHANNEL_ID` - Remove channel\n"
            "• `/fsub list` - List all channels\n\n"
            "Example:\n"
            "`/fsub add -100123456789 mychannel`"
        )
        return

    action = args[0].lower()

    if action == "add" and len(args) >= 3:
        channel_id = args[1]
        channel_username = args[2].replace("@", "")

        try:
            # Get channel info
            chat = await bot_manager.bot.get_chat(channel_username)

            await db.add_fsub_channel(
                channel_id=channel_id,
                channel_username=channel_username,
                title=chat.title,
                is_required=True
            )

            await message.reply(
                f"✅ Added force-sub channel:\n"
                f"**{chat.title}**\n"
                f"ID: `{channel_id}`\n"
                f"Username: @{channel_username}"
            )

        except Exception as e:
            await message.reply(f"❌ Error: {str(e)}")

    elif action == "remove" and len(args) >= 2:
        channel_id = args[1]
        await db.remove_fsub_channel(channel_id)
        await message.reply(f"✅ Removed channel `{channel_id}`")

    elif action == "list":
        channels = await db.get_fsub_channels()
        if not channels:
            await message.reply("📢 No force-sub channels configured.")
            return

        channel_list = "\n".join([
            f"• **{c['title']}**\n  ID: `{c['channel_id']}`\n  @{c['channel_username']}"
            for c in channels
        ])

        await message.reply(f"📢 **Force-Sub Channels:**\n\n{channel_list}")

    else:
        await message.reply("❌ Invalid usage. Use `/fsub` for help.")


async def rsub_command(bot_manager, message: Message):
    """Remove force-sub channel"""
    await fsub_command(bot_manager, message)  # Reuse same handler


async def handle_fsub_callback(bot_manager, callback_query):
    """Handle force-sub related callbacks"""
    data = callback_query.data
    user_id = callback_query.from_user.id

    if data == "check_fsub":
        # Re-check subscription
        is_subscribed, not_subscribed = await Middleware(bot_manager).check_force_sub(user_id)

        if is_subscribed:
            await callback_query.answer("✅ You're subscribed!", show_alert=True)
            # Delete the force-sub message
            await callback_query.message.delete()
        else:
            channels_text = "\n".join([f"• @{c['channel_username']}" for c in not_subscribed])
            await callback_query.answer(
                f"❌ Not subscribed to:\n{channels_text}",
                show_alert=True
            )

    elif data == "skip_fsub":
        # Only for premium users - skip force-sub
        is_premium, _ = await Middleware(bot_manager).check_premium(user_id)
        if is_premium:
            await callback_query.message.delete()
            await callback_query.answer("✅ Skipped (Premium)")
        else:
            await callback_query.answer("❌ Premium required to skip", show_alert=True)