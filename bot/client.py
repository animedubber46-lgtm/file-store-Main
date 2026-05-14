import asyncio
import logging
from datetime import datetime
from typing import Optional

from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery
from pyrogram.errors import FloodWait, SessionPasswordNeeded
from pyrogram.enums import ParseMode

from config.settings import Config
from database.db import Database
from utils.helpers import Formatter, UI
from utils.logger import Logger
from utils.tokens import TokenManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BotManager:
    """Main bot manager with both bot and user clients"""

    def __init__(self):
        self.config = Config()
        self.config.validate()

        self.db = Database(self.config.MONGO_URI)
        self.logger = Logger(self.config.LOG_CHANNEL)
        self.token_manager = TokenManager.from_config(self.config)

        # Initialize bot client (Bot API)
        self.bot = Client(
            "bot_session",
            api_id=self.config.API_ID,
            api_hash=self.config.API_HASH,
            bot_token=self.config.BOT_TOKEN,
            workers=4,
            parse_mode=ParseMode.MARKDOWN
        )

        # Initialize user client (MTProto) - for large file uploads
        self.user_client = None
        self._user_client_ready = asyncio.Event()

        # Track bot start time
        self.start_time = datetime.utcnow()
        self._running = False

    async def start_user_client(self):
        """Start MTProto user client for large file support"""
        try:
            self.user_client = Client(
                "user_session",
                api_id=self.config.API_ID,
                api_hash=self.config.API_HASH,
                workers=4
            )
            await self.user_client.start()
            self._user_client_ready.set()
            logger.info("User client (MTProto) started successfully")
        except Exception as e:
            logger.error(f"Failed to start user client: {e}")
            self.user_client = None

    async def stop_user_client(self):
        """Stop MTProto user client"""
        if self.user_client:
            await self.user_client.stop()
            self.user_client = None

    async def start(self):
        """Start the bot"""
        try:
            logger.info("Starting bot...")

            # Start bot
            await self.bot.start()

            # Start user client in background
            asyncio.create_task(self.start_user_client())

            # Initialize database collections
            await self._init_db()

            # Register command handlers
            self._register_handlers()

            # Update stats
            await self.db.update_stats("bot_starts", 1)

            self._running = True
            logger.info(f"Bot @{self.bot.me.username} is now running!")

            # Keep bot alive
            await asyncio.Event().wait()

        except Exception as e:
            logger.error(f"Bot startup failed: {e}")
            raise

    async def stop(self):
        """Stop the bot gracefully"""
        logger.info("Stopping bot...")
        self._running = False
        await self.stop_user_client()
        await self.db.close()
        await self.bot.stop()
        logger.info("Bot stopped")

    async def _init_db(self):
        """Initialize database collections and indexes"""
        # Create indexes for performance
        await self.db.users.create_index("user_id", unique=True)
        await self.db.premium_users.create_index("user_id", unique=True)
        await self.db.admins.create_index("user_id", unique=True)
        await self.db.files.create_index("file_id", unique=True)
        await self.db.files.create_index("access_token", unique=True)
        await self.db.files.create_index("user_id")
        await self.db.batches.create_index("batch_id", unique=True)
        await self.db.batches.create_index("user_id")
        await self.db.force_sub_channels.create_index("channel_id", unique=True)
        await self.db.settings.create_index("key", unique=True)
        await self.db.premium_users.create_index("expires_at", expireAfterSeconds=0)
        logger.info("Database indexes created")

    def _register_handlers(self):
        """Register command and callback handlers"""
        bot = self.bot

        # Start command
        @bot.on_message(filters.command("start"))
        async def start_handler(client, message: Message):
            from handlers.start import start_command
            await start_command(self, message)

        # Help command
        @bot.on_message(filters.command("help"))
        async def help_handler(client, message: Message):
            from handlers.help import help_command
            await help_command(self, message)

        # Premium command (owner only)
        @bot.on_message(filters.command("premium") & filters.user(Config.OWNER_ID))
        async def premium_handler(client, message: Message):
            from handlers.admin import premium_command
            await premium_command(self, message)

        # Add admin command (owner only)
        @bot.on_message(filters.command("addadmin") & filters.user(Config.OWNER_ID))
        async def addadmin_handler(client, message: Message):
            from handlers.admin import addadmin_command
            await addadmin_command(self, message)

        # Generate link command
        @bot.on_message(filters.command("genlink"))
        async def genlink_handler(client, message: Message):
            from handlers.links import genlink_command
            await genlink_command(self, message)

        # Batch command
        @bot.on_message(filters.command("batch"))
        async def batch_handler(client, message: Message):
            from handlers.batch import batch_command
            await batch_command(self, message)

         # Custom batch command
        @bot.on_message(filters.command("custombatch"))
        async def custombatch_handler(client, message: Message):
            from handlers.batch import custombatch_command
            await custombatch_command(self, message)

        # Cancel batch command
        @bot.on_message(filters.command("cancelbatch"))
        async def cancelbatch_handler(client, message: Message):
            from handlers.batch import cancelbatch_command
            await cancelbatch_command(self, message)

         # Broadcast command
        @bot.on_message(filters.command("broadcast"))
        async def broadcast_handler(client, message: Message):
            from handlers.broadcast import broadcast_command
            await broadcast_command(self, message)

        # Cancel broadcast command
        @bot.on_message(filters.command("cancelbroadcast"))
        async def cancelbroadcast_handler(client, message: Message):
            from handlers.broadcast import cancelbroadcast_command
            await cancelbroadcast_command(self, message)

        # Settings command
        @bot.on_message(filters.command("settings"))
        async def settings_handler(client, message: Message):
            from handlers.settings import settings_command
            await settings_command(self, message)

        # Force sub command
        @bot.on_message(filters.command("fsub") & filters.user(Config.OWNER_ID))
        async def fsub_handler(client, message: Message):
            from handlers.fsub import fsub_command
            await fsub_command(self, message)

        # Remove force sub command
        @bot.on_message(filters.command("rsub") & filters.user(Config.OWNER_ID))
        async def rsub_handler(client, message: Message):
            from handlers.fsub import rsub_command
            await rsub_command(self, message)

        # Callback query handler
        @bot.on_callback_query()
        async def callback_handler(client, callback_query: CallbackQuery):
            from handlers.callbacks import handle_callback
            await handle_callback(self, callback_query)

        # Media handler - auto protect uploaded media
        @bot.on_message(filters.media_group | filters.video | filters.document |
                       filters.photo | filters.audio)
        async def media_handler(client, message: Message):
            from handlers.media import media_handler as process_media
            await process_media(self, message)

        logger.info("All handlers registered")

    async def wait_for_user_client(self, timeout: int = 30):
        """Wait for user client to be ready"""
        try:
            await asyncio.wait_for(self._user_client_ready.wait(), timeout)
            return self.user_client is not None
        except asyncio.TimeoutError:
            return False

    @property
    def uptime(self) -> str:
        """Get bot uptime"""
        diff = datetime.utcnow() - self.start_time
        days = diff.days
        hours = diff.seconds // 3600
        minutes = (diff.seconds % 3600) // 60
        seconds = diff.seconds % 60
        return f"{days}d {hours}h {minutes}m {seconds}s"


# Global bot instance
bot_manager: Optional[BotManager] = None