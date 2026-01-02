#!/bin/bash

# Скрипт для запуска бота Tarot
echo "🌙✨ Запуск Цифрового Храма Таро ✨🌙"
echo ""

# Проверяем виртуальное окружение
if [ ! -d "venv" ]; then
    echo "❌ Виртуальное окружение не найдено!"
    echo "Создайте его командой: python3 -m venv venv"
    exit 1
fi

# Активируем виртуальное окружение
echo "🔧 Активация виртуального окружения..."
source venv/bin/activate

# Проверяем .env файл
if [ ! -f ".env" ]; then
    echo "❌ Файл .env не найден!"
    echo "Создайте .env файл с переменными:"
    echo "TELEGRAM_BOT_TOKEN=ваш_токен"
    echo "MISTRAL_API_KEY=ваш_ключ_mistral"
    exit 1
fi

echo "✅ Подготовка завершена"
echo ""
echo "🚀 Запуск бота..."
echo "Если бот зависает на 'Подключаюсь к Telegram API' - используйте VPN!"
echo ""

# Запускаем бота
python final_bot.py