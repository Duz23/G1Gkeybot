import asyncio
import logging
import sqlite3
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import BOT_TOKEN

# --- 1. Настройки (الإعدادات) ---
logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- 2. База данных (قاعدة البيانات) ---
def db_start():
    """Создание БД и таблиц (إنشاء الجداول والبيانات الأولية)"""
    conn = sqlite3.connect('shop_database.db')
    cur = conn.cursor()
    
    cur.execute('''CREATE TABLE IF NOT EXISTS items (
                    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    price INTEGER,
                    description TEXT)''')
    
    # إضافة منتجات باللغة الروسية إذا كان الجدول فارغاً
    cur.execute('SELECT count(*) FROM items')
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO items (name, price, description) VALUES (?, ?, ?)", 
                    ('Steam Key (Random)', 500, 'Случайный ключ активации игры в Steam (Gold).'))
        cur.execute("INSERT INTO items (name, price, description) VALUES (?, ?, ?)", 
                    ('Fortnite 1000 V-Bucks', 1200, 'Код пополнения валюты Fortnite (Global).'))
        cur.execute("INSERT INTO items (name, price, description) VALUES (?, ?, ?)", 
                    ('GTA V Premium', 1500, 'Лицензионный аккаунт с полным доступом.'))
        conn.commit()
        print("✅ База данных успешно обновлена (RU).")
    
    conn.close()

def get_all_items():
    """Получение списка товаров"""
    conn = sqlite3.connect('shop_database.db')
    cur = conn.cursor()
    cur.execute("SELECT * FROM items")
    items = cur.fetchall()
    conn.close()
    return items

# --- 3. Обработчики (Handlers) ---

# Команда /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Каталог товаров", callback_data="catalog")],
        [InlineKeyboardButton(text="ℹ️ Помощь", callback_data="help")]
    ])
    await message.answer(
        f"Привет, {message.from_user.first_name}! Добро пожаловать в G1G Shop! 🤖\n\n"
        "Здесь вы можете купить цифровые товары мгновенно.\n"
        "Выберите действие:", 
        reply_markup=kb
    )

# Кнопка "Каталог"
@dp.callback_query(F.data == "catalog")
async def show_catalog(callback: types.CallbackQuery):
    items = get_all_items()
    
    await callback.message.answer("📦 **Доступные товары:**")
    
    for item in items:
        # item = (id, name, price, description)
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"🛒 Купить ({item[2]} RUB)", callback_data=f"buy_{item[0]}")]
        ])
        await callback.message.answer(
            f"🔹 **{item[1]}**\n📄 {item[3]}\n💰 Цена: {item[2]} RUB",
            reply_markup=kb,
            parse_mode="Markdown"
        )
    await callback.answer()

# Кнопка "Купить"
@dp.callback_query(F.data.startswith("buy_"))
async def process_buy(callback: types.CallbackQuery):
    item_id = callback.data.split("_")[1]
    
    await callback.message.answer(
        f"✅ **Заказ №{item_id} успешно оформлен!**\n\n"
        "(Это тестовая версия проекта. Списание средств не производится, ключ отправлен в консоль администратора).", 
        parse_mode="Markdown"
    )
    await callback.answer("Обработка...")

# Кнопка "Помощь"
@dp.callback_query(F.data == "help")
async def process_help(callback: types.CallbackQuery):
    await callback.message.answer(
        "🆘 **Техническая поддержка**\n\n"
        "Если у вас возникли проблемы с оплатой или активацией ключа, напишите администратору: @admin",
        parse_mode="Markdown"
    )
    await callback.answer()

# --- 4. Запуск (التشغيل) ---
async def main():
    db_start()
    print("🤖 Бот запущен (Russian Version)...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())