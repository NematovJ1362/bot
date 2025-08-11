from aiogram import Router, F, types
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.utils.keyboard import InlineKeyboardBuilder
import re
import logging
from session_manager import session_manager
from clock_handler import clock_handler

logger = logging.getLogger(__name__)

router = Router()

class UserStates(StatesGroup):
    waiting_phone = State()
    waiting_code = State()
    waiting_password = State()

def create_number_keyboard():
    """Raqamlar klaviaturasi"""
    builder = InlineKeyboardBuilder()
    
    # Raqamlar
    for row in [[1, 2, 3], [4, 5, 6], [7, 8, 9]]:
        builder.row(*[
            types.InlineKeyboardButton(text=str(num), callback_data=f"num_{num}")
            for num in row
        ])
    
    # 0 va boshqa tugmalar
    builder.row(
        types.InlineKeyboardButton(text="🗑 Tozalash", callback_data="num_clear"),
        types.InlineKeyboardButton(text="0", callback_data="num_0"),
        types.InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="num_confirm")
    )
    
    return builder.as_markup()

def is_valid_phone(phone: str) -> bool:
    """Telefon raqami tekshirish"""
    pattern = r'^\+[1-9]\d{1,14}$'
    return bool(re.match(pattern, phone))

@router.message(CommandStart())
async def start_command(message: types.Message):
    """Start buyrug'i"""
    welcome_text = """
🤖 **Clock Bot**ga xush kelibsiz!

Bu bot sizning Telegram profil nomingizda soatni ko'rsatadi.

**Mavjud buyruqlar:**
/login - Telegram hisobingizga kirish
/setclock - Soatni yoqish
/clockoff - Soatni o'chirish
/status - Holat haqida ma'lumot
/help - Yordam

**Boshlash uchun** avval /login buyrug'ini ishlating.
"""
    
    await message.answer(welcome_text, parse_mode="Markdown")

@router.message(Command("help"))
async def help_command(message: types.Message):
    """Yordam buyrug'i"""
    help_text = """
📋 **Buyruqlar ro'yxati:**

🔐 **Autentifikatsiya:**
/login - Telegram hisobingizga kirish
/logout - Hisobdan chiqish

⏰ **Soat buyruqlari:**
/setclock - Profil nomida soatni yoqish
/clockoff - Soatni o'chirish

📊 **Ma'lumot:**
/status - Joriy holat
/help - Bu yordam sahifasi

🔧 **Admin:**
/admin - Admin panel (faqat adminlar uchun)

**Eslatma:** Soatni yoqish uchun avval /login orqali hisobingizga kiring.
"""
    
    await message.answer(help_text, parse_mode="Markdown")

@router.message(Command("login"))
async def login_command(message: types.Message, state: FSMContext):
    """Login buyrug'i"""
    if session_manager.is_authenticated(message.from_user.id):
        await message.answer("✅ Siz allaqachon hisobingizga kirgansiz!")
        return
    
    await state.set_state(UserStates.waiting_phone)
    await message.answer(
        "📱 Telefon raqamingizni kiriting (masalan: +998901234567):",
        parse_mode="Markdown"
    )

@router.message(Command("logout"))
async def logout_command(message: types.Message):
    """Logout buyrug'i"""
    user_id = message.from_user.id
    
    if not session_manager.is_authenticated(user_id):
        await message.answer("❌ Siz hisobingizga kirmagansiz!")
        return
    
    # Soatni to'xtatish
    if clock_handler.is_clock_active(user_id):
        await clock_handler.stop_clock(user_id)
    
    # Sessionni o'chirish
    if user_id in session_manager.sessions:
        client = session_manager.sessions[user_id].get('client')
        if client:
            await client.disconnect()
        del session_manager.sessions[user_id]
    
    await message.answer("👋 Hisobingizdan chiqdingiz!")

@router.message(UserStates.waiting_phone)
async def phone_input(message: types.Message, state: FSMContext):
    """Telefon raqami kiritish"""
    phone = message.text.strip()
    
    if not is_valid_phone(phone):
        await message.answer(
            "❌ Noto'g'ri format! Telefon raqamni to'g'ri formatda kiriting:\n"
            "Masalan: +998901234567"
        )
        return
    
    try:
        # Client yaratish
        await session_manager.create_client(phone, message.from_user.id)
        
        # SMS kod so'rash
        success, msg = await session_manager.send_code_request(message.from_user.id)
        
        if success:
            await state.set_state(UserStates.waiting_code)
            await state.update_data(phone=phone, current_code="")
            
            await message.answer(
                f"📨 {phone} raqamiga SMS kod yuborildi!\n"
                "Kodni quyidagi klaviatura orqali kiriting:",
                reply_markup=create_number_keyboard()
            )
        else:
            await message.answer(f"❌ {msg}")
            await state.clear()
            
    except Exception as e:
        logger.error(f"Error in phone input: {e}")
        await message.answer(f"❌ Xatolik yuz berdi: {str(e)}")
        await state.clear()

@router.callback_query(F.data.startswith("num_"), UserStates.waiting_code)
async def number_keyboard_handler(callback: types.CallbackQuery, state: FSMContext):
    """Raqamlar klaviaturasi handler"""
    action = callback.data.split("_")[1]
    data = await state.get_data()
    current_code = data.get("current_code", "")
    
    if action == "clear":
        current_code = ""
        await state.update_data(current_code=current_code)
        await callback.message.edit_text(
            "🗑 Kod tozalandi. Yangi kodni kiriting:",
            reply_markup=create_number_keyboard()
        )
    elif action == "confirm":
        if len(current_code) >= 5:
            success, msg = await session_manager.verify_code(
                callback.from_user.id, current_code
            )
            
            if success:
                await callback.message.edit_text("✅ " + msg)
                await state.clear()
            elif "2FA parolingizni kiriting" in msg:
                await state.set_state(UserStates.waiting_password)
                await callback.message.edit_text("🔐 " + msg)
            else:
                await callback.message.edit_text("❌ " + msg)
        else:
            await callback.answer("❌ Kamida 5 xonali kod kiriting!", show_alert=True)
    elif action.isdigit():
        if len(current_code) < 6:
            current_code += action
            await state.update_data(current_code=current_code)
            await callback.message.edit_text(
                f"📱 Joriy kod: {current_code}\n"
                f"Qolgan: {6 - len(current_code)} ta raqam",
                reply_markup=create_number_keyboard()
            )
        else:
            await callback.answer("❌ Kod juda uzun!", show_alert=True)
    
    await callback.answer()

@router.message(UserStates.waiting_password)
async def password_input(message: types.Message, state: FSMContext):
    """2FA parol kiritish"""
    password = message.text
    
    success, msg = await session_manager.verify_password(
        message.from_user.id, password
    )
    
    if success:
        await message.answer("✅ " + msg)
        await state.clear()
    else:
        await message.answer("❌ " + msg)

@router.message(Command("setclock"))
async def setclock_command(message: types.Message):
    """Soatni yoqish"""
    user_id = message.from_user.id
    
    if not session_manager.is_authenticated(user_id):
        await message.answer("❌ Avval /login buyrug'i orqali hisobingizga kiring!")
        return
    
    success, msg = await clock_handler.start_clock(user_id)
    await message.answer(msg)

@router.message(Command("clockoff"))
async def clockoff_command(message: types.Message):
    """Soatni o'chirish"""
    user_id = message.from_user.id
    
    if not session_manager.is_authenticated(user_id):
        await message.answer("❌ Siz hisobingizga kirmagansiz!")
        return
    
    success, msg = await clock_handler.stop_clock(user_id)
    await message.answer(msg)

@router.message(Command("status"))
async def status_command(message: types.Message):
    """Holat haqida ma'lumot"""
    user_id = message.from_user.id
    
    is_auth = session_manager.is_authenticated(user_id)
    is_clock_active = clock_handler.is_clock_active(user_id)
    
    status_text = f"""
📊 **Sizning holatingiz:**

🔐 Autentifikatsiya: {"✅ Faol" if is_auth else "❌ Faol emas"}
⏰ Soat: {"✅ Ishlamoqda" if is_clock_active else "❌ O'chiq"}

{"🎯 Soatni yoqish uchun /setclock buyrug'ini ishlatng" if is_auth and not is_clock_active else ""}
{"🔑 Avval /login buyrug'i orqali hisobingizga kiring" if not is_auth else ""}
"""
    
    await message.answer(status_text, parse_mode="Markdown")
