import logging
from aiogram import Bot, Dispatcher, types
import asyncio
from aiogram.filters import Command
import random
import threading
import time
import sys
import os


# Токен бота, который нужно получить у BotFather
API_TOKEN = '7713830543:AAFxm8wKNgwj4B0ZgAP0AArTNxGw0CXcwjw'

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Инициализация бота и диспетчера
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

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
    await message.reply(
        "Добро пожаловать в бот Таро Используйте следующие команды для получения расклада:\n"
        "/1card - Одна карта: для быстрого совета\n"
        "/3card - Три карты: прошлое, настоящее, будущее\n"
        "/5card - Пять карт: для анализа ситуации\n"
        "/celtic - Кельтский крест (10 карт): подробный расклад\n"
        "/pull x - Произвольное число карт (1-15): ваш выбор"
    )

@dp.message(Command("1card"))
async def one_card_reading(message: types.Message):
    card = random.choice(all_tarot_cards)
    orientation = random.choice(['upright', 'inverted'])
    meaning = tarot_cards[card][orientation]
    reading = f"Вот ваша карта:\n- **{card}** ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"
    summary = f"Эта карта указывает на {meaning}. Она может символизировать текущую ситуацию, эмоциональное состояние или совет для вас.\n"
    reading += "\n\n**Общее резюме:**\n" + summary
    await message.reply(reading)

@dp.message(Command("3card"))
async def three_card_reading(message: types.Message):
    cards_drawn = random.sample(all_tarot_cards, 3)
    reading = "Вот ваш расклад из трех карт:\n"
    positions = ["Прошлое", "Настоящее", "Будущее"]
    detailed_reading = {}
    for i, card in enumerate(cards_drawn):
        orientation = random.choice(['upright', 'inverted'])
        meaning = tarot_cards[card][orientation]
        detailed_reading[positions[i]] = f"{card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}"
        reading += f"- **{positions[i]}**: {card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"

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

    await message.reply(reading)

@dp.message(Command("5card"))
async def five_card_reading(message: types.Message):
    cards_drawn = random.sample(all_tarot_cards, 5)
    reading = "Вот ваш расклад из пяти карт:\n"
    positions = ["Ситуация", "Челлендж", "Прошлое", "Будущее", "Результат"]
    detailed_reading = {}
    for i, card in enumerate(cards_drawn):
        orientation = random.choice(['upright', 'inverted'])
        meaning = tarot_cards[card][orientation]
        detailed_reading[positions[i]] = f"{card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}"
        reading += f"- **{positions[i]}**: {card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"

    # Генерация общего резюме
    summary = ""
    if "Ситуация" in detailed_reading:
        situation = detailed_reading["Ситуация"]
        if "Отказ от логики" in situation or "Эмоциональность" in situation:
            summary += "В настоящий момент вы сталкиваетесь с эмоциональными挑ленджами, которые могут затруднить принятие логических решений.\n"
    else:
        print("Ключ 'Ситуация' не найден в словаре.")
        summary += "Не удалось определить текущую ситуацию.\n"

    if "Челлендж" in detailed_reading:
        challenge = detailed_reading["Челлендж"]
        if "Отказ от перемен" in challenge or "Застой" in challenge:
            summary += "В прошлом у вас были моменты, когда вы отказывались от перемен, что сейчас может влиять на вашу ситуацию.\n"
    else:
        print("Ключ 'Челлендж' не найден в словаре.")
        summary += "Не удалось определить текущие挑ленджи.\n"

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

    await message.reply(reading)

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
    for i, card in enumerate(cards_drawn):
        orientation = random.choice(['upright', 'inverted'])
        meaning = tarot_cards[card][orientation]
        detailed_reading[positions[i]] = f"{card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}"
        reading += f"- **{positions[i]}**: {card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"

    # Генерация общего резюме
    summary = ""
    if "Ситуация" in detailed_reading:
        situation = detailed_reading["Ситуация"]
        if "Отказ от логики" in situation or "Эмоциональность" in situation:
            summary += "В настоящий момент вы сталкиваетесь с эмоциональными挑ленджами, которые могут затруднить принятие логических решений.\n"
    else:
        print("Ключ 'Ситуация' не найден в словаре.")
        summary += "Не удалось определить текущую ситуацию.\n"

    if "Челлендж" in detailed_reading:
        challenge = detailed_reading["Челлендж"]
        if "Отказ от традиций" in challenge or "Неверие" in challenge:
            summary += "В прошлом у вас были моменты, когда вы отказывались от традиций или верований, что сейчас может влиять на вашу ситуацию.\n"
    else:
        print("Ключ 'Челлендж' не найден в словаре.")
        summary += "Не удалось определить текущие挑ленджи.\n"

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

    await message.reply(reading)

@dp.message(Command("pull"))
async def custom_reading(message: types.Message):
    try:
        num_cards = int(message.text.split()[1])
        if not (1 <= num_cards <= 15):
            raise ValueError("Введите число карт от 1 до 15.")
        cards_drawn = random.sample(all_tarot_cards, num_cards)
        reading = "Вот ваш расклад Таро:\n"
        for i, card in enumerate(cards_drawn):
            orientation = random.choice(['upright', 'inverted'])
            meaning = tarot_cards[card][orientation]
            reading += f"- **Карта {i+1}**: {card} ({'Прямое' if orientation == 'upright' else 'Перевернутое'}) — {meaning}\n"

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

        await message.reply(reading)
    except (IndexError, ValueError):
        await message.reply("Укажите количество карт от 1 до 15, например, /pull 3")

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
        'upright': 'Действие,冒险, скорость.',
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
        'inverted': 'Отказ от стабильности,Generosity.'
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

async def bot_runner():
    """Функция для запуска бота с обработкой ошибок"""
    while True:
        try:
            logging.info("Запуск бота...")
            await dp.start_polling(bot, skip_updates=True)
        except Exception as e:
            logging.error(f"Ошибка в работе бота: {e}")
            logging.info("Попытка перезапуска через 5 секунд...")
            await asyncio.sleep(5)
        except KeyboardInterrupt:
            logging.info("Бот остановлен пользователем")
            break

def keep_alive():
    from keep_alive import keep_alive as bg_keep_alive
    bg_keep_alive()

def restart_bot():
    """Функция для полного перезапуска программы"""
    logging.info("Выполняется полный перезапуск...")
    python = sys.executable
    os.execl(python, python, *sys.argv)

# Запуск веб-сервера в отдельном потоке
threading.Thread(target=keep_alive).start()

# Полный список карт
all_tarot_cards = list(tarot_cards.keys())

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