"""
Главный файл бота — точка входа.
Инициализация бота, диспетчера и запуск polling.
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN
from handlers import router


async def main():
    """Основная функция запуска бота"""

    # Настройка логирования
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        stream=sys.stdout
    )
    logger = logging.getLogger(__name__)

    # Инициализация бота с настройками по умолчанию
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    storage = MemoryStorage()

    # Диспетчер
    dp = Dispatcher(storage=storage)

    # Подключаем роутер с хендлерами
    dp.include_router(router)

    logger.info("🚀 Бот запускается...")

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        logger.info("🛑 Бот остановлен.")
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())