#!/usr/bin/env python3
"""
Тестовый скрипт для проверки подключения к Telegram API
"""
import asyncio
import logging
import os
from dotenv import load_dotenv
from aiogram import Bot

# Загружаем переменные окружения
load_dotenv()
API_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

logging.basicConfig(level=logging.INFO)

async def test_connection():
    """Тестируем подключение к Telegram API"""
    if not API_TOKEN:
        logging.error("❌ TELEGRAM_BOT_TOKEN не найден в .env")
        return

    attempt = 0
    while True:
        attempt += 1
        try:
            logging.info(f"🔄 Попытка {attempt}: подключаемся к Telegram API...")

            bot = Bot(token=API_TOKEN)

            # Пробуем getMe без таймаута
            me = await bot.get_me()

            logging.info("✅ УСПЕХ! Подключение к Telegram API работает!")
            logging.info(f"🤖 Бот: @{me.username} (ID: {me.id})")

            # Пробуем отправить тестовое сообщение самому себе
            try:
                await bot.send_message(chat_id=me.id, text="🧪 Тестовое сообщение - бот работает!")
                logging.info("✅ Тестовое сообщение отправлено успешно!")
            except Exception as e:
                logging.warning(f"⚠️ Не удалось отправить тестовое сообщение: {e}")

            # Выходим из цикла при успехе
            break

        except Exception as e:
            logging.warning(f"❌ Попытка {attempt} не удалась: {e}")
            logging.info("⏳ Ждем 10 секунд перед следующей попыткой...")
            await asyncio.sleep(10)

if __name__ == "__main__":
    logging.info("🚀 Запуск теста подключения к Telegram API...")
    asyncio.run(test_connection())