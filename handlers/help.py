from pyrogram.types import Message
from pyrogram import filters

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
        "• `/premium <user_id> [days]` - Give/remove premium\n"
        "• `/broadcast` - Send message to all users\n"
        "• `/fsub add CHANNEL USERNAME` - Add force-sub\n"
        "• `/fsub remove CHANNEL_ID` - Remove force-sub\n"
        "• `/fsub list` - List channels\n"
        "• `/settings` - Bot settings panel\n\n"

        "**Utility Commands:**\n"
        "• `/cancelbatch` - Cancel current batch session\n"
        "• `/cancelbroadcast` - Cancel broadcast\n\n"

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