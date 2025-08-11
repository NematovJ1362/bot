from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, PhoneCodeInvalidError
import os
from config import API_ID, API_HASH

# Foydalanuvchilar sessiyalari
user_sessions = {}

class SessionManager:
    def __init__(self):
        self.sessions = user_sessions
    
    async def create_client(self, phone, user_id):
        """Yangi Telegram client yaratish"""
        session_name = f"session_{phone.replace('+', '').replace(' ', '')}"
        client = TelegramClient(session_name, API_ID, API_HASH)
        await client.connect()
        
        self.sessions[user_id] = {
            'client': client,
            'phone': phone,
            'session_name': session_name,
            'awaiting_code': False,
            'awaiting_password': False,
            'authenticated': False
        }
        
        return client
    
    async def send_code_request(self, user_id):
        """SMS kod so'rash"""
        if user_id not in self.sessions:
            return False, "Session topilmadi"
        
        try:
            session = self.sessions[user_id]
            await session['client'].send_code_request(session['phone'])
            session['awaiting_code'] = True
            return True, "SMS kod yuborildi"
        except Exception as e:
            return False, f"Xatolik: {str(e)}"
    
    async def verify_code(self, user_id, code):
        """SMS kodni tekshirish"""
        if user_id not in self.sessions:
            return False, "Session topilmadi"
        
        try:
            session = self.sessions[user_id]
            await session['client'].sign_in(session['phone'], code)
            session['authenticated'] = True
            session['awaiting_code'] = False
            return True, "Muvaffaqiyatli kirdingiz!"
        except SessionPasswordNeededError:
            session['awaiting_password'] = True
            session['awaiting_code'] = False
            return False, "2FA parolingizni kiriting:"
        except PhoneCodeInvalidError:
            return False, "Kod noto'g'ri, qaytadan urinib ko'ring"
        except Exception as e:
            return False, f"Xatolik: {str(e)}"
    
    async def verify_password(self, user_id, password):
        """2FA parolini tekshirish"""
        if user_id not in self.sessions:
            return False, "Session topilmadi"
        
        try:
            session = self.sessions[user_id]
            await session['client'].sign_in(password=password)
            session['authenticated'] = True
            session['awaiting_password'] = False
            return True, "Muvaffaqiyatli kirdingiz!"
        except Exception as e:
            return False, f"Parol noto'g'ri: {str(e)}"
    
    def get_client(self, user_id):
        """Foydalanuvchi client'ini olish"""
        if user_id in self.sessions and self.sessions[user_id]['authenticated']:
            return self.sessions[user_id]['client']
        return None
    
    def is_authenticated(self, user_id):
        """Foydalanuvchi autentifikatsiya qilinganmi?"""
        return user_id in self.sessions and self.sessions[user_id]['authenticated']
    
    def get_session_files(self):
        """Session fayllarini ro'yxatini olish"""
        session_files = []
        for file in os.listdir():
            if file.endswith('.session') and not file.endswith('-journal'):
                session_files.append(file)
        return session_files

# Global session manager
session_manager = SessionManager()
