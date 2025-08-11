# 🤖 Clock Bot

Telegram profil nomida soat ko'rsatuvchi bot - soddalashtirilgan va optimallashtirilgan versiya.

## ✨ Xususiyatlar

- 🔐 **Xavfsiz autentifikatsiya** - Telegram hisobingizga kirish
- ⏰ **Soat funksiyasi** - Profil nomida jonli soat
- 👨‍💼 **Admin panel** - Session fayllar va statistika
- 🎯 **Sodda interface** - Oson foydalanish
- 📱 **Inline klaviatura** - SMS kod kiritish uchun

## 🚀 O'rnatish

### 1. Loyihani yuklab olish
```bash
git clone <repository-url>
cd clock-bot
```

### 2. Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 3. Konfiguratsiya
`config.py` faylida quyidagilarni o'zgartiring:
- `API_ID` - Telegram API ID
- `API_HASH` - Telegram API Hash  
- `BOT_TOKEN` - Bot Token
- `ADMIN_USERNAME` - Admin username
- `ADMIN_PASSWORD` - Admin parol

### 4. Botni ishga tushirish
```bash
python main.py
```

## 📋 Buyruqlar

### Foydalanuvchi buyruqlari:
- `/start` - Botni boshlash
- `/help` - Yordam
- `/login` - Telegram hisobingizga kirish
- `/logout` - Hisobdan chiqish
- `/setclock` - Soatni yoqish
- `/clockoff` - Soatni o'chirish  
- `/status` - Joriy holat

### Admin buyruqlari:
- `/admin` - Admin panel

## 🛠 Texnik Tafsilotlar

### Arxitektura:
- **Aiogram 3.x** - Bot API
- **Telethon** - User Client API
- **Asyncio** - Asinxron dasturlash
- **FSM** - Holat boshqaruvi

### Modullar:
- `main.py` - Asosiy fayl
- `config.py` - Konfiguratsiya
- `session_manager.py` - Session boshqaruvi
- `clock_handler.py` - Soat funksiyalari  
- `bot_handlers.py` - Bot handlerlari
- `admin_panel.py` - Admin panel

### Xavfsizlik:
- Environment variables qo'llab-quvvatlash
- Session-based autentifikatsiya
- Admin panel himoyasi
- Error handling

## 📁 Fayl Tuzilishi
```
clock-bot/
├── main.py                 # Asosiy fayl
├── config.py               # Konfiguratsiya  
├── session_manager.py      # Session boshqaruvi
├── clock_handler.py        # Soat funksiyalari
├── bot_handlers.py         # Bot handlerlari
├── admin_panel.py          # Admin panel
├── requirements.txt        # Kutubxonalar
├── README.md              # Bu fayl
└── bot.log                # Log fayli (yaratiladi)
```

## 🔧 Environment Variables

Xavfsizlik uchun environment variables ishlatishingiz mumkin:

```bash
export API_ID="your_api_id"
export API_HASH="your_api_hash"
export BOT_TOKEN="your_bot_token"
export ADMIN_USERNAME="your_admin_username"
export ADMIN_PASSWORD="your_admin_password"
```

## 📝 Log'lar

Bot ishini kuzatish uchun `bot.log` faylini tekshiring.

## ⚠️ Muhim Eslatmalar

1. **API Ma'lumotlari**: Telegram API kalitlaringizni hech qachon umumiy joyga joylamang
2. **Admin Panel**: Admin parolingizni kuchli qiling
3. **Session Fayllar**: Session fayllarini xavfsiz saqlang
4. **Rate Limiting**: Ko'p foydalanuvchi bo'lsa, rate limiting qo'shing

## 🐛 Xatolar

Agar xatolar yuzaga kelsa:
1. `bot.log` faylini tekshiring
2. Internetga ulanishni tekshiring
3. API kalitlar to'g'riligini tekshiring
4. Telegram API limitlariga rioya qiling

## 📞 Qo'llab-quvvatlash

Savollar yoki muammolar bo'lsa:
- Issue yarating
- Log fayllarini ilova qiling
- Aniq tavsif bering

## 📄 Litsenziya

MIT License - batafsil ma'lumot uchun LICENSE faylini ko'ring.

---
**Loyiha mualifi:** [Sizning ismingiz]  
**Yaratilgan sanasi:** 2025
**Versiya:** 2.0 (Soddalashtirilgan)
