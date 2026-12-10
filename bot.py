import asyncio
import aiohttp
import ssl
import certifi
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession

# --- НАСТРОЙКИ ---
BOT_TOKEN = "9110696424:AAGerBxj-I1VrFfM8F27QBe5yPOVAQ-We1A" 
GAME_URL = "https://wake-ammonium-iciness.ngrok-free.dev/" 
MAINTENANCE_URL = "https://nikitafortun-alt.github.io/ragtin-work/"

ssl_context = ssl.create_default_context(cafile=certifi.where())
session = AiohttpSession()
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"), session=session)
dp = Dispatcher()

# Хранилище ID последних сообщений (чтобы удалять старые кнопки)
last_message_ids = {}

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    chat_id = message.chat.id

    # 1. Удаляем старое сообщение с кнопкой (если оно было)
    if user_id in last_message_ids:
        try:
            await bot.delete_message(chat_id=chat_id, message_id=last_message_ids[user_id])
        except Exception:
            pass # Если сообщение старше 48ч, просто игнорируем ошибку

    # 2. Проверяем, жив ли сервер
    is_alive = False
    try:
        async with aiohttp.ClientSession() as sess:
            async with sess.get(GAME_URL + "api/profile", timeout=3) as resp:
                if resp.status == 200:
                    is_alive = True
    except Exception:
        is_alive = False

    # ВЫВОДИМ ЛОГ В КОНСОЛЬ
    print(f"[LOG] Сервер жив? {is_alive}")

    # 3. Отправляем сообщение
    if is_alive:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎮 Перейти в игру", web_app=WebAppInfo(url=GAME_URL))]
        ])
        text = (
            f"👋 Привет, <b>{message.from_user.first_name}</b>!\n\n"
            "Жми на кнопку внизу, чтобы начать генерировать редкие номера, "
            "торговать на рынке и качать свой профиль! 🚀"
        )
        sent = await message.answer(text, reply_markup=kb)
        last_message_ids[user_id] = sent.message_id
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚧 Тех.работы", web_app=WebAppInfo(url=MAINTENANCE_URL))]
        ])
        text = (
            "🚧 <b>Технические работы!</b>\n\n"
            "Сервер временно недоступен. Мы уже чиним его, зайдите чуть позже. 🌙"
        )
        sent = await message.answer(text, reply_markup=kb)
        last_message_ids[user_id] = sent.message_id

async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())