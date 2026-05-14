from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram import filters
import re

from utils.helpers import UI, BotMessages, Formatter, parse_button_data
from utils.security import Security
from utils.middleware import Middleware
from utils.logger import Logger

async def handle_callback(bot_manager, callback_query: CallbackQuery):
    """Main callback router"""
    db = bot_manager.db
    user_id = callback_query.from_user.id
    data = callback_query.data

    # Acknowledge callback immediately
    await callback_query.answer()

    # Check if user is banned
    if await db.is_banned(user_id):
        await callback_query.answer("You are banned.", show_alert=True)
        return

    # Update user activity
    await db.update_user_activity(user_id)

    # Route callback
    if data == "start":
        await _handle_start(bot_manager, callback_query)
    elif data == "help":
        await _handle_help(bot_manager, callback_query)
    elif data == "premium":
        await _handle_premium(bot_manager, callback_query)
    elif data == "premium_info":
        await _handle_premium_info(bot_manager, callback_query)
    elif data == "refresh":
        await _handle_refresh(bot_manager, callback_query)
    elif data == "join_channel":
        await _handle_join_channel(bot_manager, callback_query)
    elif data == "support":
        await _handle_support(bot_manager, callback_query)
    elif data == "about":
        await _handle_about(bot_manager, callback_query)
    elif data == "contact_owner":
        await _handle_contact_owner(callback_query)
    elif data == "get_premium":
        await _handle_get_premium(bot_manager, callback_query)
    elif data == "admin_panel":
        await _handle_admin_panel(bot_manager, callback_query)
    # Add more handlers...

    # Force sub callbacks
    elif data == "check_fsub":
        from handlers.fsub import handle_fsub_callback
        await handle_fsub_callback(bot_manager, callback_query)

    # Batch callbacks
    elif data.startswith("batch_"):
        from handlers.batch import handle_batch_callback
        await handle_batch_callback(bot_manager, callback_query)

    # Link regenerations
    elif data == "regenerate_link":
        from handlers.links import regenerate_link_callback
        await regenerate_link_callback(bot_manager, callback_query)

    # Settings callbacks
    elif data.startswith("settings_"):
        from handlers.settings import handle_settings_callback
        await handle_settings_callback(bot_manager, callback_query)

    # Broadcast callbacks
    elif data.startswith("broadcast_"):
        from handlers.broadcast import handle_broadcast_callback
        await handle_broadcast_callback(bot_manager, callback_query)

    # File access callbacks
    elif data.startswith("file_"):
        await _handle_file_access(bot_manager, callback_query)

    # Premium renew
    elif data == "premium_renew":
        await _handle_renew_premium(bot_manager, callback_query)

    else:
        # Unknown callback - log it
        bot_manager.logger.warning(f"Unknown callback data: {data}")


async def _handle_start(bot_manager, callback_query):
    """Go to start message"""
    user = callback_query.from_user
    is_premium = await bot_manager.db.is_premium(user.id)

    # Check force sub
    middleware = Middleware(bot_manager)
    is_subscribed, _ = await middleware.check_force_sub(user.id)

    welcome_img = UI.welcome_image_url()

    try:
        await callback_query.message.reply_photo(
            photo=welcome_img,
            caption=BotMessages.WELCOME_CAPTION,
            reply_markup=UI.start_keyboard(is_premium, False, is_subscribed)
        )
    except:
        await callback_query.message.reply(
            BotMessages.WELCOME_CAPTION,
            reply_markup=UI.start_keyboard(is_premium, False, is_subscribed)
        )

    try:
        await callback_query.message.delete()
    except:
        pass


async def _handle_help(bot_manager, callback_query):
    """Show help"""
    from handlers.start import help_command
    message = callback_query.message
    # Simulate message object
    class SimulatedMessage:
        def __init__(self, message):
            self.chat = message.chat
            self.text = "/help"
            self.reply = lambda *args, **kwargs: message.reply(*args, **kwargs)
    await help_command(bot_manager, SimulatedMessage(message))


async def _handle_premium(bot_manager, callback_query):
    """Show premium info/purchase"""
    user_id = callback_query.from_user.id
    is_premium = await bot_manager.db.is_premium(user_id)

    if is_premium:
        prem_data = await bot_manager.db.get_premium(user_id)
        expiry = prem_data.get("expires_at", "N/A")

        text = (
            f"👑 **Your Premium Status**\n\n"
            f"✅ You are a premium user!\n"
            f"📅 Expires: `{expiry}`\n\n"
            f"**Benefits:**\n"
            f"• Unlimited file access\n"
            f"• Stream videos\n"
            f"• Batch downloads\n"
            f"• No download limits\n"
            f"• Priority support"
        )
    else:
        text = (
            "👑 **Get Premium Access**\n\n"
            "Unlock all premium features:\n\n"
            "✅ Unlimited file downloads\n"
            "✅ Stream without download\n"
            "✅ Batch file access\n"
            "✅ Custom batch titles\n"
            "✅ No ads or restrictions\n"
            "✅ Priority support\n\n"
            "💰 **Pricing:**\n"
            "• 1 Month: ₹99\n"
            "• 3 Months: ₹249\n"
            "• 6 Months: ₹449\n"
            "• 1 Year: ₹799\n\n"
            "Contact @A_Gatherers_isekai_In_Hindi to purchase!"
        )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 Purchase Premium", url="https://t.me/A_Gatherers_isekai_In_Hindi")],
        [InlineKeyboardButton("🔙 Back", callback_data="start")]
    ])

    await callback_query.message.edit_text(text, reply_markup=keyboard)


async def _handle_refresh(bot_manager, callback_query):
    """Refresh status"""
    user_id = callback_query.from_user.id
    is_premium = await bot_manager.db.is_premium(user_id)
    is_subscribed, _ = await Middleware(bot_manager).check_force_sub(user_id)

    await callback_query.message.edit_text(
        "✅ Status refreshed!",
        reply_markup=UI.start_keyboard(is_premium, False, is_subscribed)
    )


async def _handle_join_channel(bot_manager, callback_query):
    """Show join channel buttons"""
    channels = await bot_manager.db.get_fsub_channels()

    if not channels:
        await callback_query.message.edit_text(
            "📢 No required channels at the moment.",
            reply_markup=UI.keyboard([UI.button("🔙 Back", "start", color="red")])
        )
        return

    keyboard = UI.force_sub_keyboard(channels)
    await callback_query.message.edit_text(
        "📢 **Required Channels**\n\n"
        "Please join all channels below to access bot features:",
        reply_markup=keyboard
    )


async def _handle_support(bot_manager, callback_query):
    """Show support info"""
    text = (
        "💬 **Support & Contact**\n\n"
        "Need help? Have questions?\n\n"
        "📲 **Contact:** @A_Gatherers_isekai_In_Hindi\n"
        "📢 **Channel:** @YourChannel\n\n"
        "💡 We're here to help you 24/7!"
    )
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📩 Message Owner", url="https://t.me/A_Gatherers_isekai_In_Hindi")],
        [InlineKeyboardButton("🔙 Back", callback_data="start")]
    ])
    await callback_query.message.edit_text(text, reply_markup=keyboard)


async def _handle_about(bot_manager, callback_query):
    """Show about"""
    text = (
        "ℹ️ **About This Bot**\n\n"
        "🔹 **Name:** Premium Anime File Share Bot\n"
        f"🔹 **Version:** 2.0\n"
        "🔹 **Framework:** Pyrogram + MongoDB\n"
        "🔹 **Features:**\n"
        "   • Secure file streaming\n"
        "   • Premium-only access\n"
        "   • Batch sharing\n"
        "   • Force subscription\n"
        "   • Anti-download protection\n\n"
        "⚡ Powered by advanced security and streaming technology.\n\n"
        "Made with ❤️ by @A_Gatherers_isekai_In_Hindi"
    )
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Back", callback_data="start")]
    ])
    await callback_query.message.edit_text(text, reply_markup=keyboard)


async def _handle_contact_owner(callback_query):
    """Contact owner"""
    await callback_query.message.edit_text(
        "📩 **Contact Owner**\n\n"
        "Click the button below to message the bot owner directly.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("💬 Message Owner", url="https://t.me/A_Gatherers_isekai_In_Hindi")],
            [InlineKeyboardButton("🔙 Back", callback_data="start")]
        ])
    )


async def _handle_get_premium(bot_manager, callback_query):
    """Show premium purchase options"""
    await _handle_premium(bot_manager, callback_query)


async def _handle_admin_panel(bot_manager, callback_query):
    """Show admin panel"""
    from handlers.admin import premium_command, addadmin_command
    user_id = callback_query.from_user.id

    is_admin = await bot_manager.db.is_admin(user_id)
    is_owner = user_id == bot_manager.config.OWNER_ID

    if not is_admin and not is_owner:
        await callback_query.answer("⛔ Admin only.", show_alert=True)
        return

    text = (
        "🛡️ **Admin Control Panel**\n\n"
        "Select an option below:"
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔗 Gen Link", callback_data="adm_genlink"),
         InlineKeyboardButton("📦 Batch", callback_data="adm_batch")],
        [InlineKeyboardButton("📡 Broadcast", callback_data="adm_broadcast"),
         InlineKeyboardButton("➕ Add Admin", callback_data="adm_addadmin")],
        [InlineKeyboardButton("📢 FSub Settings", callback_data="adm_fsub"),
         InlineKeyboardButton("⚙️ Settings", callback_data="adm_settings")],
        [InlineKeyboardButton("📊 Stats", callback_data="stats_detailed"),
         InlineKeyboardButton("👥 Users", callback_data="adm_users")],
        [InlineKeyboardButton("🚫 Ban User", callback_data="adm_ban"),
         InlineKeyboardButton("✅ Unban", callback_data="adm_unban")],
        [InlineKeyboardButton("🔙 Home", callback_data="start")]
    ])

    await callback_query.message.edit_text(text, reply_markup=keyboard)


async def _handle_file_access(bot_manager, callback_query):
    """Handle file download/stream request"""
    from utils.tokens import TokenManager
    from utils.security import Security

    user_id = callback_query.from_user.id
    data = callback_query.data

    # Parse file ID from callback
    file_id = data.replace("file_", "")

    # Check premium
    is_premium = await bot_manager.db.is_premium(user_id)

    if not is_premium:
        await callback_query.answer("❌ Premium required!", show_alert=True)
        return

    # Get file info
    file = await bot_manager.db.get_file(file_id=file_id)

    if not file:
        await callback_query.answer("❌ File not found or expired.", show_alert=True)
        return

    # Check if user has access
    token_manager = bot_manager.token_manager
    is_valid, payload = token_manager.verify_token(file["access_token"])

    if not is_valid or payload.get("uid") != user_id:
        await callback_query.answer("❌ Invalid access token.", show_alert=True)
        return

    # Get the message with the file
    try:
        msg = await bot_manager.bot.get_messages(
            chat_id=file["chat_id"],
            message_ids=file["message_id"]
        )
    except:
        await callback_query.answer("❌ File message not found.", show_alert=True)
        return

    # Send file with anti-download restrictions
    try:
        caption = f"👑 **Premium Content**\n\n**{file['file_name']}**"

        if msg.video:
            await bot_manager.bot.send_video(
                chat_id=callback_query.message.chat.id,
                video=msg.video.file_id,
                caption=caption,
                protect_content=True,
                has_spoiler=False
            )
        elif msg.document:
            await bot_manager.bot.send_document(
                chat_id=callback_query.message.chat.id,
                document=msg.document.file_id,
                caption=caption,
                protect_content=True
            )
        elif msg.photo:
            await bot_manager.bot.send_photo(
                chat_id=callback_query.message.chat.id,
                photo=msg.photo.file_id,
                caption=caption,
                protect_content=True
            )
        elif msg.audio:
            await bot_manager.bot.send_audio(
                chat_id=callback_query.message.chat.id,
                audio=msg.audio.file_id,
                caption=caption,
                protect_content=True
            )

        # Update stats
        await bot_manager.db.increment_downloads(file_id)

        await callback_query.answer("✅ File sent!", show_alert=True)
    except Exception as e:
        bot_manager.logger.error(f"Error sending file: {e}")
        await callback_query.answer("❌ Error accessing file.", show_alert=True)


async def _handle_renew_premium(bot_manager, callback_query):
    """Handle premium renewal"""
    user_id = callback_query.from_user.id

    text = (
        "🔄 **Renew Premium**\n\n"
        "Contact the owner to renew your premium access.\n\n"
        "📩 @A_Gatherers_isekai_In_Hindi"
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📩 Contact Owner", url="https://t.me/A_Gatherers_isekai_In_Hindi")],
        [InlineKeyboardButton("🔙 Back", callback_data="start")]
    ])

    await callback_query.message.edit_text(text, reply_markup=keyboard)