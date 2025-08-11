from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
import os
import logging
from config import ADMIN_USERNAME, ADMIN_PASSWORD
from session_manager import session_manager
from clock_handler import clock_handler

logger = logging.getLogger(__name__)

router = Router()

class AdminStates(StatesGroup):
    waiting_username = State()
    waiting_password = State()

class AdminPanel:
    def __init__(self):
        self.authenticated_admins = set()
    
    def is_admin(self, user_id: int) -> bool:
        """Admin tekshirish"""
        return user_id in self.authenticated_admins
    
    def add_admin(self, user_id: int):
        """Admin qo'shish"""
        self.authenticated_admins.add(user_id)
        logger.info(f"Admin added: {user_id}")
    
    def remove_admin(self, user_id: int):
        """Adminni olib tashlash"""
        self.authenticated_admins.discard(user_id)
        logger.info(f"Admin removed: {user_id}")

# Global admin panel
admin_panel = AdminPanel()

def create_admin_menu():
    """Admin menu yaratish"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📁 Session fayllar", callback_data="admin_sessions")
    )
    builder.row(
        InlineKeyboardButton(text="⏰ Faol soatlar", callback_data="admin_clocks")
    )
    builder.row(
        InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats")
    )
    builder.row(
        InlineKeyboardButton(text="🚪 Chiqish", callback_data="admin_logout")
    )
    return builder.as_markup()

def create_session_menu(session_files):
    """Session fayllar menu"""
    builder = InlineKeyboardBuilder()
    
    for session_file in session_files[:10]:  # Faqat 10 tani ko'rsatish
        builder.row(
            InlineKeyboardButton(
                text=f"📄 {session_file}", 
                callback_data=f"download_{session_file}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
    )
    return builder.as_markup()

@router.message(F.text == "/admin")
async def admin_login_start(message: types.Message, state: FSMContext):
    """Admin login boshlash"""
    if admin_panel.is_admin(message.from_user.id):
        await message.answer(
            "👋 Admin panel",
            reply_markup=create_admin_menu()
        )
    else:
        await state.set_state(AdminStates.waiting_username)
        await message.answer("🔐 Admin username kiriting:")

@router.message(AdminStates.waiting_username)
async def admin_username_check(message: types.Message, state: FSMContext):
    """Username tekshirish"""
    if message.text == ADMIN_USERNAME:
        await state.set_state(AdminStates.waiting_password)
        await message.answer("🔑 Parol kiriting:")
    else:
        await message.answer("❌ Noto'g'ri username!")
        await state.clear()

@router.message(AdminStates.waiting_password)
async def admin_password_check(message: types.Message, state: FSMContext):
    """Parol tekshirish"""
    if message.text == ADMIN_PASSWORD:
        admin_panel.add_admin(message.from_user.id)
        await state.clear()
        await message.answer(
            "✅ Admin panelga xush kelibsiz!",
            reply_markup=create_admin_menu()
        )
    else:
        await message.answer("❌ Noto'g'ri parol!")
        await state.clear()

@router.callback_query(F.data == "admin_sessions")
async def admin_sessions(callback: types.CallbackQuery):
    """Session fayllar"""
    if not admin_panel.is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    session_files = session_manager.get_session_files()
    
    if not session_files:
        await callback.message.edit_text(
            "📁 Session fayllar topilmadi",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
            ]])
        )
    else:
        await callback.message.edit_text(
            f"📁 Topilgan session fayllar ({len(session_files)} ta):",
            reply_markup=create_session_menu(session_files)
        )

@router.callback_query(F.data.startswith("download_"))
async def download_session_file(callback: types.CallbackQuery):
    """Session faylni yuklash"""
    if not admin_panel.is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    filename = callback.data.replace("download_", "")
    
    try:
        if os.path.exists(filename):
            await callback.message.answer_document(
                FSInputFile(filename),
                caption=f"📄 Session fayli: {filename}"
            )
            await callback.answer("✅ Fayl yuborildi!")
        else:
            await callback.answer("❌ Fayl topilmadi!", show_alert=True)
    except Exception as e:
        logger.error(f"Error sending file {filename}: {e}")
        await callback.answer("❌ Fayl yuborishda xatolik!", show_alert=True)

@router.callback_query(F.data == "admin_clocks")
async def admin_active_clocks(callback: types.CallbackQuery):
    """Faol soatlar"""
    if not admin_panel.is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    active_clocks = clock_handler.get_active_clocks()
    
    if not active_clocks:
        text = "⏰ Faol soatlar yo'q"
    else:
        text = f"⏰ Faol soatlar ({len(active_clocks)} ta):\n\n"
        for i, user_id in enumerate(active_clocks, 1):
            text += f"{i}. User ID: {user_id}\n"
    
    await callback.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
        ]])
    )

@router.callback_query(F.data == "admin_stats")
async def admin_statistics(callback: types.CallbackQuery):
    """Statistika"""
    if not admin_panel.is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    session_count = len(session_manager.get_session_files())
    active_clocks = len(clock_handler.get_active_clocks())
    authenticated_users = len([s for s in session_manager.sessions.values() if s.get('authenticated')])
    
    stats_text = f"""
📊 **Bot Statistikasi**

👥 Autentifikatsiya qilingan foydalanuvchilar: {authenticated_users}
📁 Session fayllar: {session_count}
⏰ Faol soatlar: {active_clocks}
🔧 Admin sessiyalar: {len(admin_panel.authenticated_admins)}
"""
    
    await callback.message.edit_text(
        stats_text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
        ]])
    )

@router.callback_query(F.data == "admin_back")
async def admin_back(callback: types.CallbackQuery):
    """Orqaga qaytish"""
    if not admin_panel.is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    await callback.message.edit_text(
        "👋 Admin panel",
        reply_markup=create_admin_menu()
    )

@router.callback_query(F.data == "admin_logout")
async def admin_logout(callback: types.CallbackQuery):
    """Admin chiqish"""
    admin_panel.remove_admin(callback.from_user.id)
    await callback.message.edit_text("👋 Admin paneldan chiqdingiz!")
    await callback.answer()
