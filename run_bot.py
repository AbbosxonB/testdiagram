#!/usr/bin/env python3
"""
University Administration Bot - Application Runner

This script initializes and runs the university administration Telegram bot.
It handles configuration loading, database initialization, and bot startup.
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Main application entry point"""
    # Verify required environment variables
    required_vars = ['TELEGRAM_BOT_TOKEN']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        logger.error(f"Missing required environment variables: {missing_vars}")
        print(f"Error: Missing required environment variables: {missing_vars}")
        print("Please set them in your .env file or environment")
        sys.exit(1)
    
    # Import bot after environment is loaded
    try:
        from bot import UniversityBot
    except ImportError as e:
        logger.error(f"Failed to import UniversityBot: {e}")
        sys.exit(1)
    
    # Get bot token from environment
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set")
        sys.exit(1)
    
    logger.info("Starting University Administration Bot...")
    print("University Administration Bot is starting...")
    print("Press Ctrl+C to stop the bot")
    
    try:
        # Initialize and run the bot
        bot = UniversityBot(bot_token)
        bot.run()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        print("\nBot stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error occurred: {e}")
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()