import asyncio
import random
import string
import os
import firebase_admin
from firebase_admin import credentials, firestore
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.enums import ChatMemberStatus

# --- НАСТРОЙКИ ---
BOT_TOKEN = "ТВОЙ_ТОКЕН_ОТ_BOTFATHER"
CHANNEL_ID = "@kensaknfan" # Твой канал

# --- ИНИЦИАЛИЗАЦИЯ FIREBASE ---
# Мы будем брать ключ из переменной окружения Render (об этом ниже)
cred_json = os.getenv("FIREBASE_CREDENTIALS")
cred = credentials.Certificate(eval(cred_json)) # eval превращает строку в словарь
firebase_admin.initialize_app(cred)
db = firestore.client()

# --- ИНИЦИАЛИЗАЦИЯ БОТА ---
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Генератор ключа
def generate_key():
    chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    return ''.join(random.choice(chars) for _ in range(8))

# Проверка подписки
async def is_subscribed(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        if member.status in [ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
            return True
        return False
    except Exception as e:
        print(f"Ошибка проверки подписки: {e}")
        return False

# Команда /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    # Проверяем подписку
    subscribed = await is_subscribed(message.from_user.id)
    
    if subscribed:
        # Генерируем ключ
        new_key = generate_key()
        
        # Записываем в Firebase
        db.collection("keys").document(new_key).set({
            "status": "active",
            "createdAt": firestore.SERVER_TIMESTAMP
        })
        
        await message.answer(
            f"✅ Ты подписан на канал!\n\n"
            f"Твой ключ на 24 часа:\n`{new_key}`\n\n"
            f"Скопируй его и введи в скрипте.",
            parse_mode="Markdown"
        )
    else:
        # Просим подписаться
        await message.answer(
            f"Привет! Чтобы получить ключ, подпишись на мой канал:\n"
            f"👉 https://t.me/kensaknfan\n\n"
            f"После подписки отправь команду /start снова."
        )

# Запуск бота
async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())