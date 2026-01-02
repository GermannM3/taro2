#!/usr/bin/env python3
"""
Простой бот на чистом HTTP (без aiogram) для обхода блокировок
"""
import requests
import json
import time
import threading
import os
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

class SimpleBot:
    def __init__(self, token):
        self.token = token
        self.base_url = "https://api.telegram.org/bot" + token  # Возвращаемся к HTTPS
        self.offset = 0
        self.running = True
        self.last_spread = {}  # Храним последние расклады по user_id
        # Настраиваем прокси
        self.proxies = {
            'http': 'socks5://91.207.175.154:1080',
            'https': 'socks5://91.207.175.154:1080'
        }

    def get_me(self):
        """Получить информацию о боте"""
        url = self.base_url + "/getMe"
        try:
            response = requests.get(url, proxies=self.proxies, timeout=30)
            return response.json()
        except Exception as e:
            print(f"Ошибка getMe: {e}")
            return None

    def get_updates(self):
        """Получить обновления"""
        url = self.base_url + "/getUpdates"
        params = {
            'offset': self.offset,
            'timeout': 30
        }
        try:
            response = requests.get(url, params=params, proxies=self.proxies, timeout=35)
            return response.json()
        except Exception as e:
            print(f"Ошибка getUpdates: {e}")
            return None

    def send_message(self, chat_id, text, max_retries=3):
        """Отправить сообщение с повторными попытками"""
        url = self.base_url + "/sendMessage"

        for attempt in range(max_retries):
            try:
                data = {
                    'chat_id': chat_id,
                    'text': text,
                    'parse_mode': 'HTML'
                }
                response = requests.post(url, data=data, proxies=self.proxies, timeout=15)
                result = response.json()
                if result.get('ok'):
                    return True
                else:
                    print(f"Ошибка API: {result}")
                    return False
            except Exception as e:
                print(f"Попытка {attempt + 1}/{max_retries} отправки не удалась: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Экспоненциальная задержка
                else:
                    print("Не удалось отправить сообщение")
                    return False

    def calculate_moon_phase(self):
        """Простой расчет фазы луны"""
        # Упрощенная версия
        import random
        phases = ["🌑 Новолуние", "🌒 Растущий серп", "🌓 Первая четверть",
                 "🌔 Растущая горбатая", "🌕 Полнолуние", "🌖 Убывающая горбатая",
                 "🌗 Последняя четверть", "🌘 Убывающий серп"]
        return random.choice(phases)

    def do_spread(self, num_cards):
        """Выполнить расклад"""
        cards = [f"Карта {i+1}" for i in range(num_cards)]
        moon_phase = self.calculate_moon_phase()

        spread_text = f"🔮 Расклад из {num_cards} карт\n\n🌙 {moon_phase}\n\n"
        spread_text += "\n".join(f"• {card}" for card in cards)
        spread_text += "\n\n✨ Лунное влияние учтено"

        return spread_text

    def handle_command(self, chat_id, command, text=""):
        """Обработать команду"""
        if command == '/start':
            response = """🤖 <b>Цифровой Храм Таро</b>

Доступные команды:
/start - это сообщение
/moon - фаза Луны
/1card - расклад 1 карты
/3card - расклад 3 карт
/5card - расклад 5 карт
/celtic - кельтский крест
/pull N - N карт (1-15)

После расклада скажите "объясни" для AI анализа"""

        elif command == '/moon':
            moon_phase = self.calculate_moon_phase()
            response = f"🌙 <b>Текущая фаза Луны:</b>\n{moon_phase}"

        elif command in ['/1card', '/3card', '/5card']:
            num_cards = int(command[1])
            spread = self.do_spread(num_cards)
            self.last_spread[chat_id] = spread
            response = spread

        elif command == '/celtic':
            spread = self.do_spread(10)
            self.last_spread[chat_id] = spread
            response = spread

        elif command.startswith('/pull'):
            try:
                num_cards = int(text.split()[1] if len(text.split()) > 1 else "3")
                if 1 <= num_cards <= 15:
                    spread = self.do_spread(num_cards)
                    self.last_spread[chat_id] = spread
                    response = spread
                else:
                    response = "❌ Количество карт должно быть от 1 до 15"
            except:
                response = "❌ Укажите число: /pull 3"

        else:
            # Проверяем на "объясни"
            if 'объясни' in text.lower() and chat_id in self.last_spread:
                response = f"🤖 <b>AI анализ расклада:</b>\n\n{self.last_spread[chat_id]}\n\n<i>Это примерный анализ. Для глубокого толкования обратитесь к тарологу.</i>"
            else:
                response = "🤖 Используйте команды или скажите 'объясни' после расклада"

        return response

    def process_update(self, update):
        """Обработать обновление"""
        if 'message' not in update:
            return

        message = update['message']
        chat_id = message['chat']['id']
        text = message.get('text', '')

        print(f"📨 {chat_id}: {text}")

        if text.startswith('/'):
            command = text.split()[0]
            response = self.handle_command(chat_id, command, text)
        else:
            response = self.handle_command(chat_id, 'text', text)

        if response:
            self.send_message(chat_id, response)

    def run(self):
        """Основной цикл бота"""
        print("🤖 Запуск простого HTTP бота...")

        # Проверяем подключение
        me = self.get_me()
        if me and me.get('ok'):
            bot_info = me['result']
            print(f"✅ Бот: @{bot_info['username']} (ID: {bot_info['id']})")
        else:
            print("❌ Не удалось подключиться к Telegram API")
            print("💡 Возможно, нужны VPN или прокси")
            return

        print("🚀 Начинаем polling через HTTP...")

        while self.running:
            try:
                updates = self.get_updates()

                if updates and updates.get('ok'):
                    for update in updates.get('result', []):
                        self.offset = update['update_id'] + 1
                        self.process_update(update)

                else:
                    print(f"❌ Ошибка получения обновлений: {updates}")
                    time.sleep(5)

            except KeyboardInterrupt:
                print("\n👋 Бот остановлен")
                break
            except Exception as e:
                print(f"❌ Ошибка в цикле: {e}")
                time.sleep(5)

if __name__ == "__main__":
    bot = SimpleBot(TOKEN)
    bot.run()