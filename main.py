import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
import asyncio
import random
import threading
import time
import sys
import os
import re
from collections import defaultdict
from datetime import datetime, timedelta
from mistralai import Mistral
from dotenv import load_dotenv
from moon_phases import MoonPhases

# Загружаем переменные окружения из .env файла
load_dotenv()

API_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
if not API_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN environment variable is not set")

MISTRAL_API_KEY = os.getenv('MISTRAL_API_KEY')
if not MISTRAL_API_KEY:
    logging.warning("MISTRAL_API_KEY not set - AI chat will not work")

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Настройка прокси для обхода блокировок Telegram в РФ
# Список SOCKS5 прокси для fallback (обновленные публичные)
PROXY_LIST = [
    "socks5://194.67.215.125:1080",  # Популярный рабочий прокси
    "socks5://185.76.9.40:1080",     # Альтернативный
    "socks5://91.207.175.154:1080",  # Резервный
]

dp = Dispatcher()

# Добавляем middleware для обработки таймаутов
@dp.errors()
async def handle_errors(update, exception):
    """Глобальный обработчик ошибок"""
    logging.error(f"Глобальная ошибка: {exception}")
    if isinstance(exception, TelegramNetworkError):
        logging.warning("Сетевая ошибка Telegram - возможно, временные блокировки")
        # Не возвращаем ничего, чтобы продолжить работу
        return True
    return False

async def create_bot():
    """Создание бота без прокси"""
    logging.info("🔄 Подключаюсь к Telegram API без прокси...")
    logging.info("💡 Если бот зависает здесь - Telegram заблокирован в вашей сети")
    logging.info("💡 Для обхода используйте VPN или подождите восстановления связи")

    try:
        # Создаем бота без прокси
        bot = Bot(token=API_TOKEN)

        # Пробуем получить информацию о боте
        logging.info("📡 Отправляю запрос getMe...")
        me = await bot.get_me()

        logging.info("✅ Бот успешно инициализирован без прокси")
        logging.info(f"🤖 Бот: @{me.username} (ID: {me.id})")
        logging.info("🎉 ПОЗДРАВЛЯЕМ! Бот готов к работе!")
        logging.info("🌙 Функции: лунные фазы, AI-таролог Кенга, все расклады Таро")

        return bot

    except Exception as e:
        logging.error(f"❌ Ошибка при инициализации бота: {e}")
        logging.error("💡 Возможные решения:")
        logging.error("   1. Включите VPN (рекомендуется для России)")
        logging.error("   2. Попробуйте позже (блокировки могут быть временными)")
        logging.error("   3. Проверьте токен бота в .env файле")
        logging.error("   4. Проверьте интернет-соединение")
        raise

async def safe_reply(message, text, max_retries=3):
    """Безопасная отправка сообщения с повторными попытками"""
    import asyncio

    for attempt in range(max_retries):
        try:
            return await message.reply(text)
        except Exception as e:
            logging.warning(f"Попытка {attempt + 1}/{max_retries} отправки сообщения не удалась: {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(2 ** attempt)  # Экспоненциальная задержка
            else:
                logging.error(f"Не удалось отправить сообщение после {max_retries} попыток")
                raise

# Инициализация Mistral AI
mistral_client = Mistral(api_key=MISTRAL_API_KEY) if MISTRAL_API_KEY else None

# Хранилище контекста разговоров: {user_id: {"messages": [...], "last_reading": "...", "last_activity": datetime, "in_dialog": bool}}
def create_user_context():
    return {"messages": [], "last_reading": None, "last_activity": datetime.now(), "in_dialog": False}

user_contexts = defaultdict(create_user_context)

# Системный промпт для таролога Кенга
TAROT_SYSTEM_PROMPT = """Ты - Кенга, опытный таролог с глубоким пониманием карт Таро. 

Твои качества:
- Ты мудрая, чуткая и внимательная к деталям
- Ты помогаешь людям понять значение карт в контексте их жизни
- Ты не предсказываешь будущее напрямую, а помогаешь увидеть возможности и варианты
- Ты общаешься на русском языке, используя понятные метафоры
- Ты всегда учитываешь контекст предыдущего расклада, если он был

Твой стиль общения:
- Теплый и поддерживающий
- Философский, но понятный
- Краткий, но содержательный (2-4 предложения обычно достаточно)
- Избегай излишней мистики, будь практичной

Помни: ты здесь, чтобы помочь людям лучше понять себя через призму Таро."""

# Функция получения расклада Таро с случайным выбором перевёрнутых и прямых карт
def get_tarot_reading(num_cards):
    cards_drawn = random.sample(all_tarot_cards, num_cards)
    reading = "Вот ваш расклад Таро:\n"
    for card in cards_drawn:
        orientation = random.choice(['upright', 'inverted'])
        meaning = tarot_cards[card][orientation]
        reading += f"- **{card}** ({'Прямое' if orientation == 'upright' else 'Перевернутое'}): {meaning}\n"
    return reading



# Приветственное сообщение
@dp.message(Command("start"))
async def send_welcome(message: types.Message):
    try:
        moon_info = MoonPhases.calculate_moon_phase()
        moon_text = f"\n\n🌙 **Текущая фаза Луны:**\n{moon_info['name']} - {moon_info['russian_name']}"

        update_message = "\n\n🎉 **ОБНОВЛЕНИЕ! Фаза 1.1: Астральные Интеграции**\n" \
                        "🌙 Все расклады теперь учитывают лунные фазы!\n" \
                        "✨ Добавлена команда /moon с аффирмациями\n" \
                        "🔮 Глубокий анализ космических влияний\n\n"

        welcome_text = "🔮 Добро пожаловать в бот Таро! 🔮" + moon_text + "\n\n" + update_message + \
                      "📚 **Доступные расклады:**\n" \
                      "/1card - Одна карта: для быстрого совета\n" \
                      "/3card - Три карты: прошлое, настоящее, будущее\n" \
                      "/5card - Пять карт: для анализа ситуации\n" \
                      "/celtic - Кельтский крест (10 карт): подробный расклад\n" \
                      "/pull x - Произвольное число карт (1-15): ваш выбор\n\n" \
                      "🌙 **Лунная мудрость:**\n" \
                      "/moon - Узнать текущую фазу Луны и её влияние\n\n" \
                      "🤖 **AI-Таролог Кенга:**\n" \
                      "После расклада упомяните 'Кенга' или 'Kenga' в сообщении, чтобы начать диалог. " \
                      "Я помогу интерпретировать карты и отвечу на ваши вопросы.\n" \
                      "• После первого упоминания можете просто писать мне - диалог продолжится\n" \
                      "• /stop - завершить диалог\n" \
                      "• Диалог автоматически завершается через 1 час неактивности\n\n" \
                      "💡 Работает как в личных, так и в групповых чатах!"

        # Разбиваем длинное сообщение на части, если оно слишком большое
        if len(welcome_text) > 4000:
            await safe_reply(message, welcome_text[:2000] + "...")
            await safe_reply(message, "..." + welcome_text[2000:])
        else:
            await safe_reply(message, welcome_text)

    except Exception as e:
        logging.error(f"Ошибка в команде /start: {e}")
        await safe_reply(message, "🔮 Добро пожаловать в бот Таро!\n\n"
                           "Доступные команды:\n"
                           "/1card - расклад из одной карты\n"
                           "/3card - прошлое, настоящее, будущее\n"
                           "/5card - анализ ситуации\n"
                           "/celtic - Кельтский крест\n"
                           "/pull X - произвольное количество карт\n"
                           "/moon - информация о Луне\n\n"
                           "Упомяните 'Кенга' для AI-помощи!")

@dp.message(Command("moon"))
async def moon_phase_info(message: types.Message):
    """Показывает информацию о текущей фазе Луны"""
    try:
        moon_info = MoonPhases.calculate_moon_phase()
        moon_text = MoonPhases.format_moon_info(moon_info)

        # Получаем аффирмации для текущей фазы
        affirmations = MoonPhases.get_moon_affirmations(moon_info['phase_key'])

        response = f"{moon_text}\n\n✨ **Аффирмации для этой фазы:**\n"
        for i, affirmation in enumerate(affirmations, 1):
            response += f"{i}. {affirmation}\n"

        response += "\n💫 *Используйте эти аффирмации в медитации для гармонии с лунным циклом*"

        await safe_reply(message, response)

    except Exception as e:
        logging.error(f"Ошибка при получении информации о фазе Луны: {e}")
        await safe_reply(message, "🌙 Извините, не удалось получить информацию о фазе Луны. Попробуйте позже.")

@dp.message(Command("1card"))
async def one_card_reading(message: types.Message):
    card = random.choice(all_tarot_cards)
    orientation = random.choice(['upright', 'inverted'])
    meaning = tarot_cards[card][orientation]

    # Получаем информацию о лунной фазе
    moon_info = MoonPhases.calculate_moon_phase()
    moon_modifier = MoonPhases.get_tarot_modifier(moon_info['phase_key'], orientation)

    reading = f"Вот ваша карта:\n- **{card}** ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"
    reading += f"\n🌙 **Лунное влияние ({moon_info['name']}):** {moon_modifier}\n"

    summary = f"Эта карта указывает на {meaning}. Она может символизировать текущую ситуацию, эмоциональное состояние или совет для вас.\n"
    reading += "\n\n**Общее резюме:**\n" + summary

    # Сохраняем расклад в контекст для AI
    if message.from_user:
        save_reading_to_context(message.from_user.id, reading)

    await safe_reply(message, reading)

@dp.message(Command("3card"))
async def three_card_reading(message: types.Message):
    cards_drawn = random.sample(all_tarot_cards, 3)
    reading = "Вот ваш расклад из трех карт:\n"
    positions = ["Прошлое", "Настоящее", "Будущее"]
    detailed_reading = {}

    # Получаем информацию о лунной фазе
    moon_info = MoonPhases.calculate_moon_phase()

    for i, card in enumerate(cards_drawn):
        orientation = random.choice(['upright', 'inverted'])
        meaning = tarot_cards[card][orientation]
        moon_modifier = MoonPhases.get_tarot_modifier(moon_info['phase_key'], orientation)

        detailed_reading[positions[i]] = f"{card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}"
        reading += f"- **{positions[i]}**: {card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"
        reading += f"  🌙 {moon_modifier}\n\n"

    reading += f"🌙 **Общее лунное влияние ({moon_info['name']}):**\n"
    reading += f"{moon_info['influence']} - это влияет на весь расклад, подчеркивая {moon_info['energy']} энергии.\n"

    # Генерация общего резюме
    summary = ""
    past = detailed_reading["Прошлое"]
    present = detailed_reading["Настоящее"]
    future = detailed_reading["Будущее"]

    if "Отказ от перемен" in past or "Застой" in past:
        summary += "В прошлом у вас были моменты, когда вы отказывались от перемен, что сейчас может влиять на вашу ситуацию.\n"
    if "Конфликт" in present or "Решительность" in present:
        summary += "В настоящий момент вы сталкиваетесь с конфликтами или необходимостью принять важные решения.\n"
    if "Эмоциональная зрелость" in future or "Сострадание" in future:
        summary += "В будущем ожидается развитие эмоциональной зрелости и сострадания, что может помочь вам справиться с текущими проблемами.\n"

    reading += "\n\n**Общее резюме:**\n" + summary

    # Сохраняем расклад в контекст для AI
    if message.from_user:
        save_reading_to_context(message.from_user.id, reading)

    await safe_reply(message, reading)

@dp.message(Command("5card"))
async def five_card_reading(message: types.Message):
    cards_drawn = random.sample(all_tarot_cards, 5)
    reading = "Вот ваш расклад из пяти карт:\n"
    positions = ["Ситуация", "Челлендж", "Прошлое", "Будущее", "Результат"]
    detailed_reading = {}

    # Получаем информацию о лунной фазе
    moon_info = MoonPhases.calculate_moon_phase()

    for i, card in enumerate(cards_drawn):
        orientation = random.choice(['upright', 'inverted'])
        meaning = tarot_cards[card][orientation]
        moon_modifier = MoonPhases.get_tarot_modifier(moon_info['phase_key'], orientation)

        detailed_reading[positions[i]] = f"{card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}"
        reading += f"- **{positions[i]}**: {card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"
        reading += f"  🌙 {moon_modifier}\n\n"

    reading += f"🌙 **Лунное влияние на анализ ({moon_info['name']}):**\n"
    reading += f"Текущая {moon_info['energy']} энергия Луны влияет на все аспекты вашей ситуации.\n"

    # Генерация общего резюме
    summary = ""
    if "Ситуация" in detailed_reading:
        situation = detailed_reading["Ситуация"]
        if "Отказ от логики" in situation or "Эмоциональность" in situation:
            summary += "В настоящий момент вы сталкиваетесь с эмоциональными вызовами, которые могут затруднить принятие логических решений.\n"
    else:
        print("Ключ 'Ситуация' не найден в словаре.")
        summary += "Не удалось определить текущую ситуацию.\n"

    if "Челлендж" in detailed_reading:
        challenge = detailed_reading["Челлендж"]
        if "Отказ от перемен" in challenge or "Застой" in challenge:
            summary += "В прошлом у вас были моменты, когда вы отказывались от перемен, что сейчас может влиять на вашу ситуацию.\n"
    else:
        print("Ключ 'Челлендж' не найден в словаре.")
        summary += "Не удалось определить текущие вызовы.\n"

    if "Прошлое" in detailed_reading:
        past = detailed_reading["Прошлое"]
        if "Эмоциональная зрелость" in past or "Сострадание" in past:
            summary += "В будущем ожидается развитие эмоциональной зрелости и сострадания, что может помочь вам справиться с текущими проблемами.\n"
    else:
        print("Ключ 'Прошлое' не найден в словаре.")
        summary += "Не удалось определить прошлые события.\n"

    if "Будущее" in detailed_reading:
        future = detailed_reading["Будущее"]
        if "Конфликт" in future or "Соревнование" in future:
            summary += "Результат: ситуация может привести к конфликтам или соревнованиям, но важно сохранять баланс и не допускать чрезмерного напряжения.\n"
    else:
        print("Ключ 'Будущее' не найден в словаре.")
        summary += "Не удалось определить будущие события.\n"

    if "Результат" in detailed_reading:
        result = detailed_reading["Результат"]
        if "Конфликт" in result or "Соревнование" in result:
            summary += "Результат: ситуация может привести к конфликтам или соревнованиям, но важно сохранять баланс и не допускать чрезмерного напряжения.\n"
    else:
        print("Ключ 'Результат' не найден в словаре.")
        summary += "Не удалось определить результат.\n"

    reading += "\n\n**Общее резюме:**\n" + summary

    # Сохраняем расклад в контекст для AI
    if message.from_user:
        save_reading_to_context(message.from_user.id, reading)

    await safe_reply(message, reading)

@dp.message(Command("celtic"))
async def celtic_cross_reading(message: types.Message):
    cards_drawn = random.sample(all_tarot_cards, 10)
    reading = "Вот ваш расклад Кельтского Креста:\n"
    positions = [
        "Ситуация", "Челлендж", "Прошлое", "Будущее",
        "Высшее сознание", "Подсознание", "Совет",
        "Внешние факторы", "Эмоции", "Результат"
    ]
    detailed_reading = {}

    # Получаем информацию о лунной фазе
    moon_info = MoonPhases.calculate_moon_phase()

    for i, card in enumerate(cards_drawn):
        orientation = random.choice(['upright', 'inverted'])
        meaning = tarot_cards[card][orientation]
        moon_modifier = MoonPhases.get_tarot_modifier(moon_info['phase_key'], orientation)

        detailed_reading[positions[i]] = f"{card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}"
        reading += f"- **{positions[i]}**: {card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"
        if i < 6:  # Для первых 6 карт добавляем лунные модификаторы для краткости
            reading += f"  🌙 {moon_modifier}\n\n"

    reading += f"🌙 **Комплексное лунное влияние ({moon_info['name']}):**\n"
    reading += f"Текущая {moon_info['energy']} энергия Луны проникает во все уровни вашего бытия - от сознательного до подсознательного.\n"

    # Генерация общего резюме
    summary = ""
    if "Ситуация" in detailed_reading:
        situation = detailed_reading["Ситуация"]
        if "Отказ от логики" in situation or "Эмоциональность" in situation:
            summary += "В настоящий момент вы сталкиваетесь с эмоциональными вызовами, которые могут затруднить принятие логических решений.\n"
    else:
        print("Ключ 'Ситуация' не найден в словаре.")
        summary += "Не удалось определить текущую ситуацию.\n"

    if "Челлендж" in detailed_reading:
        challenge = detailed_reading["Челлендж"]
        if "Отказ от традиций" in challenge or "Неверие" in challenge:
            summary += "В прошлом у вас были моменты, когда вы отказывались от традиций или верований, что сейчас может влиять на вашу ситуацию.\n"
    else:
        print("Ключ 'Челлендж' не найден в словаре.")
        summary += "Не удалось определить текущие вызовы.\n"

    if "Прошлое" in detailed_reading:
        past = detailed_reading["Прошлое"]
        if "Эмоциональная зрелость" in past or "Сострадание" in past:
            summary += "В будущем ожидается развитие эмоциональной зрелости и сострадания, что может помочь вам справиться с текущими проблемами.\n"
    else:
        print("Ключ 'Прошлое' не найден в словаре.")
        summary += "Не удалось определить прошлые события.\n"

    if "Будущее" in detailed_reading:
        future = detailed_reading["Будущее"]
        if "Конфликт" in future or "Соревнование" in future:
            summary += "Результат: ситуация может привести к конфликтам или соревнованиям, но важно сохранять баланс и не допускать чрезмерного напряжения.\n"
    else:
        print("Ключ 'Будущее' не найден в словаре.")
        summary += "Не удалось определить будущие события.\n"

    if "Высшее сознание" in detailed_reading:
        higher_consciousness = detailed_reading["Высшее сознание"]
        if "Отказ от заботы" in higher_consciousness or "Материальные проблемы" in higher_consciousness:
            summary += "На уровне высшего сознания у вас могут быть проблемы с заботой о себе или материальными трудностями, которые необходимо решить.\n"
    else:
        print("Ключ 'Высшее сознание' не найден в словаре.")
        summary += "Не удалось определить проблемы высшего сознания.\n"

    if "Подсознание" in detailed_reading:
        subconscious = detailed_reading["Подсознание"]
        if "Победа" in subconscious or "Изоляция" in subconscious:
            summary += "Подсознательно вы стремитесь к победе, но это может привести к изоляции или гордости, которые нужно уравновесить.\n"
    else:
        print("Ключ 'Подсознание' не найден в словаре.")
        summary += "Не удалось определить подсознательные стремления.\n"

    if "Совет" in detailed_reading:
        advice = detailed_reading["Совет"]
        if "Рост" in advice or "Ожидание" in advice:
            summary += "Совет: сосредоточьтесь на росте и ожидании, оцените текущую ситуацию и будьте готовы к изменениям.\n"
    else:
        print("Ключ 'Совет' не найден в словаре.")
        summary += "Не удалось определить совет.\n"

    if "Внешние факторы" in detailed_reading:
        external_factors = detailed_reading["Внешние факторы"]
        if "Конфликт" in external_factors or "Нерешительность" in external_factors:
            summary += "Внешние факторы могут создавать конфликты или нерешительность, которые необходимо преодолеть.\n"
    else:
        print("Ключ 'Внешние факторы' не найден в словаре.")
        summary += "Не удалось определить внешние факторы.\n"

    if "Эмоции" in detailed_reading:
        emotions = detailed_reading["Эмоции"]
        if "Перемены" in emotions or "Трансформация" in emotions:
            summary += "Эмоционально вы переживаете период перемен и трансформации, что может быть сложным, но также открывает новые возможности.\n"
    else:
        print("Ключ 'Эмоции' не найден в словаре.")
        summary += "Не удалось определить эмоциональное состояние.\n"

    if "Результат" in detailed_reading:
        result = detailed_reading["Результат"]
        if "Конфликт" in result or "Соревнование" in result:
            summary += "Результат: ситуация может привести к конфликтам или соревнованиям, но важно сохранять баланс и не допускать чрезмерного напряжения.\n"
    else:
        print("Ключ 'Результат' не найден в словаре.")
        summary += "Не удалось определить результат.\n"

    reading += "\n\n**Общее резюме:**\n" + summary

    # Сохраняем расклад в контекст для AI
    if message.from_user:
        save_reading_to_context(message.from_user.id, reading)

    await safe_reply(message, reading)

@dp.message(Command("pull"))
async def custom_reading(message: types.Message):
    try:
        if not message.text or len(message.text.split()) < 2:
            raise ValueError("Не указано количество карт")
        num_cards = int(message.text.split()[1])
        if not (1 <= num_cards <= 15):
            raise ValueError("Введите число карт от 1 до 15.")
        cards_drawn = random.sample(all_tarot_cards, num_cards)
        reading = "Вот ваш расклад Таро:\n"

        # Получаем информацию о лунной фазе
        moon_info = MoonPhases.calculate_moon_phase()

        for i, card in enumerate(cards_drawn):
            orientation = random.choice(['upright', 'inverted'])
            meaning = tarot_cards[card][orientation]
            moon_modifier = MoonPhases.get_tarot_modifier(moon_info['phase_key'], orientation)

            reading += f"- **Карта {i+1}**: {card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"
            if num_cards <= 5:  # Для раскладов до 5 карт добавляем детальные модификаторы
                reading += f"  🌙 {moon_modifier}\n\n"

        reading += f"🌙 **Лунное влияние на расклад ({moon_info['name']}):**\n"
        reading += f"Энергия Луны в фазе {moon_info['russian_name']} влияет на весь ваш запрос.\n"

        # Генерация общего резюме
        summary = ""
        for i, card in enumerate(cards_drawn):
            orientation = random.choice(['upright', 'inverted'])
            meaning = tarot_cards[card][orientation]
            if "Отказ от перемен" in meaning or "Застой" in meaning:
                summary += "В некоторых аспектах вашей жизни могут быть моменты, когда вы отказываетесь от перемен, что сейчас может влиять на вашу ситуацию.\n"
            if "Эмоциональная зрелость" in meaning or "Сострадание" in meaning:
                summary += "В будущем ожидается развитие эмоциональной зрелости и сострадания, что может помочь вам справиться с текущими проблемами.\n"
            if "Конфликт" in meaning or "Соревнование" in meaning:
                summary += "Ситуация может привести к конфликтам или соревнованиям, но важно сохранять баланс и не допускать чрезмерного напряжения.\n"

        reading += "\n\n**Общее резюме:**\n" + summary

        # Сохраняем расклад в контекст для AI
        if message.from_user:
            save_reading_to_context(message.from_user.id, reading)

        await safe_reply(message, reading)
    except (IndexError, ValueError):
        await safe_reply(message, "Укажите количество карт от 1 до 15, например, /pull 3")

# Определяем карты Таро с их значениями на русском языке
tarot_cards = {
    '0. Шут': {
        'upright': 'Новые начала, безрассудство, спонтанность.',
        'inverted': 'Отказ от риска, страх перед неизвестным.'
    },
    '1. Маг': {
        'upright': 'Умение, проявление, уверенность.',
        'inverted': 'Недостаток навыков, сомнения в себе.'
    },
    '2. Верховная Жрица': {
        'upright': 'Мудрость, интуиция, тайны.',
        'inverted': 'Недостаток мудрости, неведение.'
    },
    '3. Императрица': {
        'upright': 'Материнство, забота, плодородие.',
        'inverted': 'Отказ от материнства, бесплодие.'
    },
    '4. Император': {
        'upright': 'Власть, структура, дисциплина.',
        'inverted': 'Отказ от власти, хаос.'
    },
    '5. Иерофант': {
        'upright': 'Традиции, учение, духовность.',
        'inverted': 'Отказ от традиций, неверие.'
    },
    '6. Влюбленные': {
        'upright': 'Любовь, выбор, отношения.',
        'inverted': 'Отказ от любви, разногласия.'
    },
    '7. Колесница': {
        'upright': 'Контроль, воля, победа.',
        'inverted': 'Отказ от контроля, поражение.'
    },
    '8. Сила': {
        'upright': 'Сила, смелость, самоконтроль.',
        'inverted': 'Отказ от силы, страх.'
    },
    '9. Отшельник': {
        'upright': 'Мудрость, одиночество, интроспекция.',
        'inverted': 'Отказ от мудрости, неведение.'
    },
    '10. Колесо Фортуны': {
        'upright': 'Судьба, циклы, перемены.',
        'inverted': 'Отказ от судьбы, застой.'
    },
    '11. Правосудие': {
        'upright': 'Справедливость, баланс, ответственность.',
        'inverted': 'Отказ от справедливости, неравенство.'
    },
    '12. Повешенный': {
        'upright': 'Жертва, самопожертвование, новый взгляд.',
        'inverted': 'Отказ от жертвы, эгоизм.'
    },
    '13. Смерть': {
        'upright': 'Перемены, трансформация, конец.',
        'inverted': 'Отказ от перемен, застой.'
    },
    '14. Умеренность': {
        'upright': 'Баланс, гармония, умеренность.',
        'inverted': 'Отказ от баланса, дисбаланс.'
    },
    '15. Дьявол': {
        'upright': 'Темные стороны, зависимость, ограничения.',
        'inverted': 'Освобождение от темных сторон, независимость.'
    },
    '16. Башня': {
        'upright': 'Кризис, разрушение, освобождение.',
        'inverted': 'Отказ от кризиса, застой.'
    },
    '17. Звезда': {
        'upright': 'Надежда, свет, исцеление.',
        'inverted': 'Отказ от надежды, тьма.'
    },
    '18. Луна': {
        'upright': 'Интуиция, иллюзии, страх.',
        'inverted': 'Отказ от интуиции, ясность.'
    },
    '19. Солнце': {
        'upright': 'Свет, радость, успех.',
        'inverted': 'Отказ от света, неудача.'
    },
    '20. Суд': {
        'upright': 'Воскресение, пробуждение, ответственность.',
        'inverted': 'Отказ от воскресения, неведение.'
    },
    '21. Мир': {
        'upright': 'Гармония, завершение, удовлетворение.',
        'inverted': 'Отказ от гармонии, дисбаланс.'
    },

    # Младшие арканы - Кубки
    'Туз Кубков': {
        'upright': 'Новые эмоции, любовь, интуиция.',
        'inverted': 'Отказ от эмоций, эмоциональный блок.'
    },
    'Два Кубков': {
        'upright': 'Отношения, гармония, партнерство.',
        'inverted': 'Конфликт, разногласия в отношениях.'
    },
    'Три Кубков': {
        'upright': 'Счастливые воспоминания, дружба, общение.',
        'inverted': 'Неприятные воспоминания, разногласия.'
    },
    'Четыре Кубков': {
        'upright': 'Уединение, отдых, размышление.',
        'inverted': 'Отказ от уединения, усталость.'
    },
    'Пять Кубков': {
        'upright': 'Горе, разлука, потеря.',
        'inverted': 'Конец горя, воссоединение.'
    },
    'Шесть Кубков': {
        'upright': 'Ностальгия, воспоминания, детство.',
        'inverted': 'Отказ от ностальгии, взросление.'
    },
    'Семь Кубков': {
        'upright': 'Иллюзии, мечты, фантазии.',
        'inverted': 'Отказ от иллюзий, реальность.'
    },
    'Восемь Кубков': {
        'upright': 'Отказ от эмоций, уход от проблем.',
        'inverted': 'Принятие эмоций, решение проблем.'
    },
    'Девять Кубков': {
        'upright': 'Удовлетворение, самодостаточность, радость.',
        'inverted': 'Отказ от удовлетворения, несчастье.'
    },
    'Десять Кубков': {
        'upright': 'Счастье, завершение, гармония.',
        'inverted': 'Отказ от счастья, дисбаланс.'
    },
    'Валет Кубков': {
        'upright': 'Эмоциональная зрелость, сострадание, эмпатия.',
        'inverted': 'Отказ от эмоциональной зрелости, эгоизм.'
    },
    'Рыцарь Кубков': {
        'upright': 'Романтика, приглашение, поиск.',
        'inverted': 'Отказ от романтики, одиночество.'
    },
    'Королева Кубков': {
        'upright': 'Материнство, забота, эмоциональная поддержка.',
        'inverted': 'Отказ от материнства, эмоциональный блок.'
    },
    'Король Кубков': {
        'upright': 'Лидерство, мудрость, эмоциональная стабильность.',
        'inverted': 'Отказ от лидерства, эмоциональная нестабильность.'
    },

    # Младшие арканы - Жезлы
    'Туз Жезлов': {
        'upright': 'Новые идеи, творчество, энтузиазм.',
        'inverted': 'Отказ от творчества, энтузиазма.'
    },
    'Два Жезлов': {
        'upright': 'Выбор, баланс, планирование.',
        'inverted': 'Конфликт, нерешительность.'
    },
    'Три Жезлов': {
        'upright': 'Успех, экспансия, рост.',
        'inverted': 'Отказ от успеха, стагнация.'
    },
    'Четыре Жезлов': {
        'upright': 'Успех, стабильность, празднование.',
        'inverted': 'Отказ от успеха, нестабильность.'
    },
    'Пять Жезлов': {
        'upright': 'Конфликт, соревнование, напряжение.',
        'inverted': 'Конец конфликта, мир.'
    },
    'Шесть Жезлов': {
        'upright': 'Успех, признание, победа.',
        'inverted': 'Отказ от успеха, поражение.'
    },
    'Семь Жезлов': {
        'upright': 'Защита, мужество, победа.',
        'inverted': 'Отказ от защиты, поражение.'
    },
    'Восемь Жезлов': {
        'upright': 'Прогресс, скорость, действие.',
        'inverted': 'Отказ от прогресса, застой.'
    },
    'Девять Жезлов': {
        'upright': 'Готовность, решимость, защита.',
        'inverted': 'Отказ от готовности, уязвимость.'
    },
    'Десять Жезлов': {
        'upright': 'Успех, завершение, ответственность.',
        'inverted': 'Отказ от успеха, бремя.'
    },
    'Валет Жезлов': {
        'upright': 'Энергия, инициатива, лидерство.',
        'inverted': 'Отказ от энергии, лень.'
    },
    'Рыцарь Жезлов': {
        'upright': 'Действие, приключение, скорость.',
        'inverted': 'Отказ от действия, медлительность.'
    },
    'Королева Жезлов': {
        'upright': 'Креативность, страсть, лидерство.',
        'inverted': 'Отказ от креативности, апатия.'
    },
    'Король Жезлов': {
        'upright': 'Лидерство, власть, уверенность.',
        'inverted': 'Отказ от лидерства, неуверенность.'
    },

    # Младшие арканы - Мечи
    'Туз Мечей': {
        'upright': 'Новые идеи, ясность, решительность.',
        'inverted': 'Отказ от ясности, нерешительность.'
    },
    'Два Мечей': {
        'upright': 'Баланс, выбор, нерешительность.',
        'inverted': 'Конфликт, решительность.'
    },
    'Три Мечей': {
        'upright': 'Горе, разлука, боль.',
        'inverted': 'Конец горя, исцеление.'
    },
    'Четыре Мечей': {
        'upright': 'Отдых, восстановление, размышление.',
        'inverted': 'Отказ от отдыха, усталость.'
    },
    'Пять Мечей': {
        'upright': 'Победа, изоляция, гордость.',
        'inverted': 'Отказ от победы, поражение.'
    },
    'Шесть Мечей': {
        'upright': 'Переход, путешествие, перемены.',
        'inverted': 'Отказ от перехода, застой.'
    },
    'Семь Мечей': {
        'upright': 'Хитрость, манипуляция, победа.',
        'inverted': 'Отказ от хитрости, поражение.'
    },
    'Восемь Мечей': {
        'upright': 'Ограничения, ловушка, безвыходная ситуация.',
        'inverted': 'Освобождение от ограничений, свобода.'
    },
    'Девять Мечей': {
        'upright': 'Страх, тревога, ночные кошмары.',
        'inverted': 'Отказ от страха, спокойствие.'
    },
    'Десять Мечей': {
        'upright': 'Поражение, боль, конец.',
        'inverted': 'Конец поражения, исцеление.'
    },
    'Валет Мечей': {
        'upright': 'Анализ, логика, интеллект.',
        'inverted': 'Отказ от анализа, эмоциональность.'
    },
    'Рыцарь Мечей': {
        'upright': 'Действие, скорость, агрессия.',
        'inverted': 'Отказ от действия, медлительность.'
    },
    'Королева Мечей': {
        'upright': 'Логика, мудрость, ясность.',
        'inverted': 'Отказ от логики, эмоциональность.'
    },
    'Король Мечей': {
        'upright': 'Мудрость, справедливость, лидерство.',
        'inverted': 'Отказ от мудрости, нечестность.'
    },

    # Младшие арканы - Пентакли
    'Туз Пентаклей': {
        'upright': 'Новые возможности, материальное богатство, здоровье.',
        'inverted': 'Отказ от новых возможностей, материальные проблемы.'
    },
    'Два Пентаклей': {
        'upright': 'Баланс, многозадачность, адаптация.',
        'inverted': 'Небаланс, проблемы с многозадачностью.'
    },
    'Три Пентаклей': {
        'upright': 'Успех, мастерство, сотрудничество.',
        'inverted': 'Отказ от успеха, одиночество.'
    },
    'Четыре Пентаклей': {
        'upright': 'Материальная стабильность, скупость, безопасность.',
        'inverted': 'Отказ от стабильности, щедрость.'
    },
    'Пять Пентаклей': {
        'upright': 'Недостаток, нужда, изоляция.',
        'inverted': 'Конец недостатка, поддержка.'
    },
    'Шесть Пентаклей': {
        'upright': 'Обмен, справедливость, баланс.',
        'inverted': 'Отказ от обмена, неравенство.'
    },
    'Семь Пентаклей': {
        'upright': 'Рост, ожидание, оценка.',
        'inverted': 'Отказ от роста, разочарование.'
    },
    'Восемь Пентаклей': {
        'upright': 'Труд, мастерство, прогресс.',
        'inverted': 'Отказ от труда, застой.'
    },
    'Девять Пентаклей': {
        'upright': 'Самодостаточность, удовлетворение, завершение.',
        'inverted': 'Отказ от самодостаточности, несчастье.'
    },
    'Десять Пентаклей': {
        'upright': 'Успех, завершение, наследие.',
        'inverted': 'Отказ от успеха, потеря.'
    },
    'Валет Пентаклей': {
        'upright': 'Практичность, трудолюбие, ответственность.',
        'inverted': 'Отказ от практичности, лень.'
    },
    'Рыцарь Пентаклей': {
        'upright': 'Труд, стабильность, надежность.',
        'inverted': 'Отказ от труда, нестабильность.'
    },
    'Королева Пентаклей': {
        'upright': 'Забота, практичность, материальная поддержка.',
        'inverted': 'Отказ от заботы, материальные проблемы.'
    },
    'Король Пентаклей': {
        'upright': 'Лидерство, мастерство, материальная стабильность.',
        'inverted': 'Отказ от лидерства, нестабильность.'
    }
}

# Полный список карт
all_tarot_cards = list(tarot_cards.keys())

# Функция очистки старых контекстов (старше 1 часа неактивности)
async def cleanup_old_contexts():
    """Очищает контексты пользователей, неактивных более 1 часа"""
    while True:
        try:
            current_time = datetime.now()
            users_to_remove = []
            
            for user_id, context in user_contexts.items():
                if current_time - context["last_activity"] > timedelta(hours=1):
                    users_to_remove.append(user_id)
                    # Автоматически завершаем диалог при очистке
                    if context["in_dialog"]:
                        context["in_dialog"] = False
                        logging.info(f"Диалог с пользователем {user_id} завершен автоматически")
            
            for user_id in users_to_remove:
                del user_contexts[user_id]
                logging.info(f"Очищен контекст пользователя {user_id}")
            
            await asyncio.sleep(600)  # Проверка каждые 10 минут
        except Exception as e:
            logging.error(f"Ошибка при очистке контекстов: {e}")
            await asyncio.sleep(600)

# Функция проверки упоминания "Кенга" (кириллица и латиница, любой регистр)
def is_kenga_mentioned(text: str) -> bool:
    """Проверяет, упоминается ли Кенга в тексте"""
    if not text:
        return False
    
    # Паттерны для поиска: Кенга, кенга, КЕНГА, Kenga, kenga, KENGA и т.д.
    patterns = [
        r'\bкенг[аы]?\b',  # Кенга, кенг, кенгы
        r'\bkenga?\b',     # Kenga, keng
    ]
    
    text_lower = text.lower()
    for pattern in patterns:
        if re.search(pattern, text_lower):
            return True
    return False

# Функция сохранения расклада в контекст
def save_reading_to_context(user_id: int, reading: str):
    """Сохраняет результат расклада в контекст пользователя"""
    user_contexts[user_id]["last_reading"] = reading
    user_contexts[user_id]["last_activity"] = datetime.now()

# Функция общения с AI
async def chat_with_ai(user_id: int, user_message: str, username: str | None = None) -> str:
    """Общение с Mistral AI в роли таролога Кенга"""
    if not mistral_client:
        return "Извините, AI-помощник временно недоступен."
    
    try:
        context = user_contexts[user_id]
        context["last_activity"] = datetime.now()
        
        # Формируем сообщения для AI
        messages = [{"role": "system", "content": TAROT_SYSTEM_PROMPT}]
        
        # Добавляем контекст последнего расклада, если есть
        if context["last_reading"]:
            messages.append({
                "role": "system", 
                "content": f"Последний расклад пользователя:\n{context['last_reading']}"
            })
        
        # Добавляем историю сообщений (последние 20)
        messages.extend(context["messages"][-20:])
        
        # Добавляем текущее сообщение
        messages.append({"role": "user", "content": user_message})
        
        # Запрос к Mistral AI
        response = mistral_client.chat.complete(
            model="mistral-small-latest",
            messages=messages,
            temperature=0.7,
            max_tokens=300
        )
        
        ai_response = response.choices[0].message.content
        
        # Сохраняем в историю
        context["messages"].append({"role": "user", "content": user_message})
        context["messages"].append({"role": "assistant", "content": ai_response})
        
        # Ограничиваем размер истории (последние 20 сообщений)
        if len(context["messages"]) > 20:
            context["messages"] = context["messages"][-20:]
        
        return ai_response
        
    except Exception as e:
        logging.error(f"Ошибка при общении с AI: {e}")
        return "Извините, произошла ошибка. Попробуйте позже."

# Обработчик команды выхода из диалога
@dp.message(Command("stop"))
async def stop_dialog(message: Message):
    """Завершает диалог с Кенга"""
    if message.from_user:
        user_id = message.from_user.id
        if user_contexts[user_id]["in_dialog"]:
            user_contexts[user_id]["in_dialog"] = False
            await safe_reply(message, "Диалог завершен. Если захотите снова поговорить, просто упомяните меня!")
        else:
            await safe_reply(message, "Мы и так не в диалоге. Упомяните 'Кенга' чтобы начать!")

# Обработчик сообщений с упоминанием Кенга и диалогов
@dp.message()
async def handle_kenga_mention(message: Message):
    """Обрабатывает сообщения с упоминанием Кенга или продолжает диалог"""
    # Проверяем наличие текста и пользователя
    if not message.text or not message.from_user:
        return
    
    # Игнорируем команды (кроме /stop которая уже обработана)
    if message.text.startswith('/'):
        return
    
    # Определяем user_id
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name or "Пользователь"
    context = user_contexts[user_id]
    
    # Проверяем: упомянута ли Кенга или уже идет диалог
    kenga_mentioned = is_kenga_mentioned(message.text)
    
    if kenga_mentioned:
        # Начинаем диалог
        context["in_dialog"] = True
        chat_type = "группе" if message.chat.type in ["group", "supergroup"] else "личном чате"
        logging.info(f"Кенга упомянута в {chat_type} пользователем {username} (ID: {user_id})")
    elif not context["in_dialog"]:
        # Кенга не упомянута и диалог не активен - игнорируем
        return
    
    # Получаем ответ от AI
    ai_response = await chat_with_ai(user_id, message.text, username)

    # Отправляем ответ
    await safe_reply(message, ai_response)

def keep_alive():
    from keep_alive import keep_alive as bg_keep_alive
    # Меняем порт чтобы избежать конфликтов
    import keep_alive
    keep_alive.app.run(host='0.0.0.0', port=5001, debug=False)

# Запуск веб-сервера в отдельном потоке
threading.Thread(target=keep_alive).start()

# Полный список карт
all_tarot_cards = list(tarot_cards.keys())

async def bot_runner():
    """Функция для запуска бота с обработкой ошибок"""
    global bot

    while True:
        try:
            # Создаем бота
            bot = await create_bot()

            # Запускаем фоновую задачу очистки контекстов
            asyncio.create_task(cleanup_old_contexts())

            logging.info("🚀 Запуск polling бота...")
            await dp.start_polling(bot, skip_updates=True)

        except Exception as e:
            logging.error(f"❌ Ошибка в работе бота: {e}")
            logging.info("🔄 Попытка перезапуска через 30 секунд...")
            await asyncio.sleep(30)  # Увеличиваем интервал между попытками
        except KeyboardInterrupt:
            logging.info("👋 Бот остановлен пользователем")
            break

# Основной запуск бота с автоматическим перезапуском
if __name__ == '__main__':
    max_restarts = 10
    restart_count = 0
    
    while restart_count < max_restarts:
        try:
            logging.info(f"Запуск бота (попытка {restart_count + 1})")
            asyncio.run(bot_runner())
            break
        except Exception as e:
            restart_count += 1
            logging.error(f"Критическая ошибка: {e}")
            if restart_count < max_restarts:
                logging.info(f"Перезапуск через 10 секунд... (попытка {restart_count + 1}/{max_restarts})")
                time.sleep(10)
            else:
                logging.error("Достигнуто максимальное количество перезапусков")
                sys.exit(1)