import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from bot_handlers import router as bot_router
from admin_panel import router as admin_router

# Logging sozlamasi
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

async def main():
    """Bot ishga tushirish"""
    try:
        # Bot va dispatcher yaratish
        bot = Bot(
            token=BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML)
        )
        
        dp = Dispatcher(storage=MemoryStorage())
        
        # Routerlarni qo'shish
        dp.include_router(bot_router)
        dp.include_router(admin_router)
        
        logger.info("🤖 Clock Bot ishga tushmoqda...")
        
        # Bot ma'lumotlarini olish
        me = await bot.get_me()
        logger.info(f"Bot: @{me.username} (ID: {me.id})")
        
        # Long polling boshlash
        await dp.start_polling(bot, skip_updates=True)
        
    except Exception as e:
        logger.error(f"Bot ishga tushirishda xatolik: {e}")
        raise
    finally:
        logger.info("🔄 Bot to'xtatildi")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Bot foydalanuvchi tomonidan to'xtatildi")
    except Exception as e:
        logger.error(f"Kritik xatolik: {e}")
        sys.exit(1)
