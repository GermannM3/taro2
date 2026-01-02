#!/usr/bin/env python3
"""
Финальный бот с оптимизациями для работы в РФ
"""
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.exceptions import TelegramNetworkError
import asyncio
import random
import os
import time
from datetime import datetime
from dotenv import load_dotenv
from moon_phases import MoonPhases
from mistralai import Mistral

# Загружаем переменные окружения
load_dotenv()
API_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
MISTRAL_API_KEY = os.getenv('MISTRAL_API_KEY')

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Создаем бота
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Глобальный обработчик ошибок
@dp.errors()
async def handle_errors(update, exception):
    """Глобальный обработчик ошибок"""
    logging.error(f"Глобальная ошибка: {exception}")

    # Для сетевых ошибок просто логируем, не возвращаем ничего
    if isinstance(exception, TelegramNetworkError):
        logging.warning("Сетевая ошибка Telegram - продолжаем работу")
        return True  # Возвращаем True чтобы не повторять обработку

    # Для других ошибок возвращаем None для стандартной обработки
    return None

# AI клиент для объяснения раскладов
mistral_client = Mistral(api_key=MISTRAL_API_KEY) if MISTRAL_API_KEY else None

# Хранилище последних раскладов для объяснения
user_last_spread = {}

async def safe_reply(message, text, max_retries=3):
    """Безопасная отправка сообщения с повторными попытками"""
    for attempt in range(max_retries):
        try:
            return await message.reply(text)
        except TelegramNetworkError as e:
            logging.warning(f"Сетевая ошибка при отправке (попытка {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                delay = min(2 ** attempt, 5)  # Максимальная задержка 5 секунд
                logging.info(f"⏳ Ждем {delay} секунд перед повтором...")
                await asyncio.sleep(delay)
            else:
                logging.error("❌ Не удалось отправить сообщение после всех попыток")
                # Пробуем упрощенное сообщение
                try:
                    return await message.bot.send_message(
                        chat_id=message.chat.id,
                        text="⚠️ Извините, возникли проблемы с отправкой. Попробуйте команду еще раз."
                    )
                except:
                    pass  # Игнорируем ошибки
        except Exception as e:
            logging.error(f"Неожиданная ошибка при отправке: {e}")
            return  # Не пытаемся повторять для других ошибок

def save_spread_for_explanation(user_id, spread_text):
    """Сохраняем расклад для возможного объяснения"""
    user_last_spread[user_id] = spread_text

async def safe_reply(message, text, max_retries=3):
    """Безопасная отправка сообщения с повторными попытками"""
    for attempt in range(max_retries):
        try:
            return await message.reply(text)
        except TelegramNetworkError as e:
            logging.warning(f"Попытка {attempt + 1}/{max_retries} отправки не удалась: {e}")
            if attempt < max_retries - 1:
                delay = min(2 ** attempt, 5)  # Максимум 5 секунд
                logging.info(f"⏳ Ждем {delay} секунд перед следующей попыткой...")
                await asyncio.sleep(delay)
            else:
                logging.error("❌ Не удалось отправить сообщение после всех попыток")
                # Пробуем отправить упрощенное сообщение
                try:
                    await message.bot.send_message(
                        chat_id=message.chat.id,
                        text="⚠️ Извините, возникли проблемы с сетью. Попробуйте команду еще раз."
                    )
                except:
                    pass  # Игнорируем ошибки
                raise
        except Exception as e:
            logging.error(f"❌ Неожиданная ошибка при отправке: {e}")
            raise

async def explain_spread(user_id, explanation_request):
    """Объяснение расклада через AI"""
    if not mistral_client:
        return "🤖 Извините, функция объяснения временно недоступна"

    if user_id not in user_last_spread:
        return "🤖 Сначала сделайте расклад, а потом я смогу его объяснить"

    try:
        spread_text = user_last_spread[user_id]

        system_prompt = """Ты - Кенга, опытный таролог. Объясни расклад карт Таро.
Будь краток, практичен и полезен. 3-5 предложений максимум.
Сосредоточься на ключевых моментах и практических советах."""

        user_prompt = f"Объясни этот расклад: {spread_text}\n\nЗапрос пользователя: {explanation_request}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        response = mistral_client.chat.complete(
            model="mistral-small-latest",
            messages=messages,
            max_tokens=200,
            temperature=0.6
        )

        ai_response = response.choices[0].message.content.strip()
        return f"🤖 Кенга объясняет: {ai_response}"

    except Exception as e:
        logging.error(f"Ошибка объяснения: {e}")
        return "🤖 Извините, не удалось объяснить расклад. Попробуйте позже."

@dp.message(Command("start"))
async def send_welcome(message: types.Message):
    try:
        moon_info = MoonPhases.calculate_moon_phase()
        moon_emoji = moon_info.get('emoji', '🌙')
        moon_phase_name = moon_info.get('phase_name', 'Неизвестно')

        welcome_text = f"""🔮 Добро пожаловать в бот Таро! 🔮

✨ **НОВОЕ: Астральные Интеграции!**
Теперь все расклады учитывают текущую фазу Луны!

📚 **Доступные расклады:**
/1card - Одна карта для быстрого совета
/3card - Прошлое, настоящее, будущее
/5card - Анализ ситуации
/celtic - Кельтский крест (10 карт)
/pull X - Произвольное количество карт

🌙 **Лунная мудрость:**
/moon - Фаза Луны и аффирмации

🤖 **AI-Таролог Кенга:**
Упомяните 'Кенга' для диалога с AI!

💡 Текущая Луна: {moon_emoji} {moon_phase_name}"""

        await safe_reply(message, welcome_text)

    except Exception as e:
        logging.error(f"Ошибка в /start: {e}")
        await safe_reply(message, "🔮 Добро пожаловать в бот Таро!\n\nДоступные команды: /1card, /3card, /5card, /celtic, /moon")

@dp.message(Command("moon"))
async def moon_phase_info(message: types.Message):
    try:
        moon_info = MoonPhases.calculate_moon_phase(datetime.now())
        response = f"""{moon_info['name']} - {moon_info['russian_name']}

🌙 **Влияние:** {moon_info['influence']}
⚡ **Энергия:** {moon_info['energy']}
📊 **Освещенность:** {moon_info['illumination_percentage']}%

🌓 **Следующее полнолуние:** {moon_info['next_full_moon'].strftime('%d.%m.%Y')}
🌑 **Следующее новолуние:** {moon_info['next_new_moon'].strftime('%d.%m.%Y')}"""

        await safe_reply(message, response)

    except Exception as e:
        logging.error(f"Ошибка в /moon: {e}")
        await safe_reply(message, "🌙 Извините, информация о Луне временно недоступна")

# Расклады Таро
@dp.message(Command("1card"))
async def one_card_spread(message: types.Message):
    await perform_spread(message, 1, "Одна карта")

@dp.message(Command("3card"))
async def three_card_spread(message: types.Message):
    await perform_spread(message, 3, "Три карты: Прошлое-Настоящее-Будущее")

@dp.message(Command("5card"))
async def five_card_spread(message: types.Message):
    await perform_spread(message, 5, "Пять карт: Анализ ситуации")

@dp.message(Command("celtic"))
async def celtic_cross_spread(message: types.Message):
    await perform_spread(message, 10, "Кельтский крест")

async def perform_spread(message: types.Message, num_cards: int, spread_name: str):
    """Выполнить расклад"""
    try:
        # Получаем информацию о Луне
        moon_info = MoonPhases.calculate_moon_phase()

        # Выбираем карты
        all_cards = [f"{i}. {name}" for i, name in enumerate([
            "Шут", "Маг", "Жрица", "Императрица", "Император", "Иерофант",
            "Влюбленные", "Колесница", "Сила", "Отшельник", "Колесо Фортуны",
            "Справедливость", "Повешенный", "Смерть", "Умеренность", "Дьявол",
            "Башня", "Звезда", "Луна", "Солнце", "Суд", "Мир"
        ], 0)]

        selected_cards = random.sample(all_cards, num_cards)

        # Формируем ответ
        response = f"🔮 **{spread_name}**\n\n🌙 *{moon_info['name']} - {moon_info['russian_name']}*\n\n"

        for i, card in enumerate(selected_cards, 1):
            orientation = random.choice(['Прямое', 'Перевернутое'])
            response += f"**Карта {i}**: {card} ({orientation})\n"

        response += "\n✨ *Лунное влияние учтено*"

        # Сохраняем для возможного объяснения
        if message.from_user:
            save_spread_for_explanation(message.from_user.id, response)

        await safe_reply(message, response)

    except Exception as e:
        logging.error(f"Ошибка в раскладе: {e}")
        await safe_reply(message, "🔮 Извините, произошла ошибка. Попробуйте еще раз.")

@dp.message(Command("pull"))
async def custom_spread(message: types.Message):
    try:
        if not message.text or len(message.text.split()) < 2:
            await safe_reply(message, "Укажите количество карт: /pull 3")
            return

        num_cards = int(message.text.split()[1])
        if not (1 <= num_cards <= 15):
            await safe_reply(message, "Количество карт должно быть от 1 до 15")
            return

        await perform_spread(message, num_cards, f"Расклад из {num_cards} карт")

    except ValueError:
        await safe_reply(message, "Укажите корректное число: /pull 3")
    except Exception as e:
        logging.error(f"Ошибка в /pull: {e}")
        await safe_reply(message, "Произошла ошибка. Попробуйте еще раз.")

# Команда /stop больше не нужна

# Обработчик всех текстовых сообщений (только для объяснения раскладов)
@dp.message()
async def handle_text(message: types.Message):
    if not message.text or not message.from_user:
        return

    user_id = message.from_user.id
    text = message.text.lower()

    # Проверяем запрос на объяснение расклада
    if 'объясни' in text and user_id in user_last_spread:
        ai_response = await explain_spread(user_id, message.text)
        await safe_reply(message, ai_response)
    # Ничего не отвечаем на другие сообщения

# Функция очистки больше не нужна

async def main():
    """Основная функция"""
    logging.info("🚀 Запуск финального бота...")

    try:
        # Проверяем подключение
        me = await bot.get_me()
        logging.info(f"✅ Бот: @{me.username} (ID: {me.id})")
        logging.info("🎯 Бот готов к работе!")

        # Ничего дополнительного не запускаем

        # Запускаем polling
        await dp.start_polling(bot, skip_updates=True)

    except Exception as e:
        logging.error(f"❌ Критическая ошибка: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())