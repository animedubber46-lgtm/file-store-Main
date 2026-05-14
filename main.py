#!/usr/bin/env python3
"""
Premium Telegram File Share Bot
Advanced secure file sharing with premium access control
"""

import asyncio
import sys
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Import bot modules
from bot.client import BotManager
from config.settings import Config
from utils.logger import Logger

# Global bot instance
bot_manager = None

async def main():
    """Main entry point"""
    global bot_manager

    try:
        # Initialize bot
        bot_manager = BotManager()

        logger.info("=" * 50)
        logger.info("🚀 Starting Premium File Share Bot")
        logger.info("=" * 50)

        # Start bot (blocks until stopped)
        await bot_manager.start()

    except ValueError as e:
        logger.critical(f"Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        if bot_manager:
            await bot_manager.stop()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot terminated by user")
    except Exception as e:
        logger.error(f"Error running bot: {e}")
        sys.exit(1)