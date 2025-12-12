from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

from .intents import parse_intent, Intent
from .database import Database
from .config import settings

router = Router()
db = Database(settings.database_url)

@router.message(Command("start"))
async def start_handler(message: Message):
    await message.answer(
        "Привет! Задавай вопросы о статистике видео на русском:\n\n"
        "• Сколько всего видео есть в системе?\n"
        "• Сколько видео у креатора с id 123 с 1 по 5 ноября 2025?\n"
        "• Сколько видео набрало больше 100000 просмотров?\n"
        "• На сколько просмотров в сумме выросли все видео 28 ноября 2025?\n"
        "• Сколько разных видео получали новые просмотры 27 ноября 2025?"
    )

@router.message(F.text)
async def analytics_handler(message: Message):
    try:
        await message.answer("🔄 Обрабатываю...")
        
        # Парсим запрос
        intent = parse_intent(message.text)
        intent_dict = intent.model_dump()
        
        # Выполняем запрос
        result = await db.process_intent(intent_dict)
        
        await message.answer(f"**{result}**\n\nПопробуй другой вопрос!", parse_mode="Markdown")
        
    except Exception as e:
        await message.answer(
            f"❌ Не понял запрос: {message.text}\n\n"
            "Примеры:\n"
            "• Сколько всего видео?\n"
            "• Сколько видео у креатора 123?\n"
            "• Сколько видео больше 100000 просмотров?"
        )
