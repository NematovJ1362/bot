from telethon.tl.functions.account import UpdateProfileRequest
from datetime import datetime
import asyncio
import logging
from session_manager import session_manager

logger = logging.getLogger(__name__)

# Faol soat tasklari
active_clock_tasks = {}

class ClockHandler:
    def __init__(self):
        self.active_tasks = active_clock_tasks
    
    async def start_clock(self, user_id):
        """Profil nomida soatni boshlash"""
        if user_id in self.active_tasks:
            return False, "⏰ Soat allaqachon ishlamoqda"
        
        client = session_manager.get_client(user_id)
        if not client:
            return False, "❌ Avval Telegram hisobingizga kiring"
        
        try:
            # Soat taskini yaratish
            task = asyncio.create_task(self._clock_updater(client))
            self.active_tasks[user_id] = task
            
            logger.info(f"Clock started for user {user_id}")
            return True, "✅ Soat yoqildi! Har daqiqada yangilanadi"
            
        except Exception as e:
            logger.error(f"Error starting clock for user {user_id}: {e}")
            return False, f"❌ Soatni yoqishda xatolik: {str(e)}"
    
    async def stop_clock(self, user_id):
        """Soatni to'xtatish"""
        if user_id not in self.active_tasks:
            return False, "⚠️ Soat ishlamayapti"
        
        try:
            # Taskni to'xtatish
            self.active_tasks[user_id].cancel()
            del self.active_tasks[user_id]
            
            # Last name ni tozalash
            client = session_manager.get_client(user_id)
            if client:
                await client(UpdateProfileRequest(last_name=""))
            
            logger.info(f"Clock stopped for user {user_id}")
            return True, "❌ Soat to'xtatildi va profil tozalandi"
            
        except Exception as e:
            logger.error(f"Error stopping clock for user {user_id}: {e}")
            return False, f"❌ Soatni to'xtatishda xatolik: {str(e)}"
    
    async def _clock_updater(self, client):
        """Soatni yangilovchi funksiya"""
        while True:
            try:
                # Joriy vaqtni olish
                current_time = datetime.now().strftime("%H:%M")
                
                # Profil nomini yangilash
                await client(UpdateProfileRequest(last_name=f"🕐 {current_time}"))
                
                # 60 soniya kutish
                await asyncio.sleep(60)
                
            except asyncio.CancelledError:
                # Task cancel qilinganda
                logger.info("Clock updater task cancelled")
                break
            except Exception as e:
                logger.error(f"Error in clock updater: {e}")
                await asyncio.sleep(60)  # Xatolikdan keyin ham davom etish
    
    def get_active_clocks(self):
        """Faol soatlar ro'yxati"""
        return list(self.active_tasks.keys())
    
    def is_clock_active(self, user_id):
        """Soat faol ekanligini tekshirish"""
        return user_id in self.active_tasks

# Global clock handler
clock_handler = ClockHandler()
