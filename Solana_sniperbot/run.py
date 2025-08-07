# run.py - Hoofdentry point
"""
Solana Sniping Bot - Main Entry Point
Educatieve doeleinden - Test altijd eerst met Paper Trading!
"""
import asyncio
import sys
import os
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import after path setup
try:
    from bot.main import SolanaSnipingBot
    from utils.logger import setup_logging
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("⚠️ Make sure all required modules are in the src/ directory")
    sys.exit(1)

async def main():
    """Hoofdfunctie met volledige menu interface"""
    try:
        # Setup logging first
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("🤖 Starting Solana Sniping Bot...")
        
        # Start bot
        bot = SolanaSnipingBot()
        await bot.start()
        
    except KeyboardInterrupt:
        print("\n\n👋 Bot gestopt door gebruiker. Tot ziens!")
    except Exception as e:
        print(f"\n❌ Onverwachte fout: {e}")
        logging.error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🤖 Solana Meme Coin Sniping Bot")
    print("⚠️  WAARSCHUWING: Alleen voor educatieve doeleinden!")
    print("💡 Start altijd met Paper Trading mode\n")
    
    # Create required directories
    os.makedirs("data/logs", exist_ok=True)
    os.makedirs("data/cache", exist_ok=True)
    os.makedirs("data/exports", exist_ok=True)
    os.makedirs("data/backups", exist_ok=True)
    
    # Run the bot
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Tot ziens!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)