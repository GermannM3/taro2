"""
Модуль для работы с лунными фазами и их влиянием на таро
"""
import math
from datetime import datetime, timedelta
from typing import Dict, Tuple


class MoonPhases:
    """
    Класс для расчета лунных фаз и их влияния на интерпретации карт Таро
    """

    # Фазы луны с их характеристиками
    PHASES = {
        'new_moon': {
            'name': '🌑 Новолуние',
            'russian_name': 'Новолуние',
            'influence': 'Новые начинания, посадка семян, интроспекция',
            'tarot_modifier': 'Усиливает значение новых начал, скрытых возможностей, внутренних процессов',
            'energy': 'пассивная, интровертивная'
        },
        'waxing_crescent': {
            'name': '🌒 Растущий серп',
            'russian_name': 'Растущий серп',
            'influence': 'Рост, развитие, привлечение желаемого',
            'tarot_modifier': 'Усиливает позитивные изменения, рост, развитие ситуаций',
            'energy': 'нарастающая, привлекательная'
        },
        'first_quarter': {
            'name': '🌓 Первая четверть',
            'russian_name': 'Первая четверть',
            'influence': 'Решения, действие, преодоление препятствий',
            'tarot_modifier': 'Подчеркивает вызовы, решения, активные действия',
            'energy': 'активная, решительная'
        },
        'waxing_gibbous': {
            'name': '🌔 Растущая горбатая',
            'russian_name': 'Растущая горбатая',
            'influence': 'Уверенность, уточнение целей, подготовка',
            'tarot_modifier': 'Усиливает уверенность, ясность видения, подготовку к кульминации',
            'energy': 'накопительная, уверенная'
        },
        'full_moon': {
            'name': '🌕 Полнолуние',
            'russian_name': 'Полнолуние',
            'influence': 'Кульминация, проявление, эмоциональная интенсивность',
            'tarot_modifier': 'Усиливает эмоциональную глубину, проявление скрытого, завершения',
            'energy': 'пиковая, интенсивная'
        },
        'waning_gibbous': {
            'name': '🌖 Убывающая горбатая',
            'russian_name': 'Убывающая горбатая',
            'influence': 'Благодарность, отпускание, размышление',
            'tarot_modifier': 'Помогает отпустить старое, оценить достижения, подготовиться к новому',
            'energy': 'освобождающая, рефлексивная'
        },
        'last_quarter': {
            'name': '🌗 Последняя четверть',
            'russian_name': 'Последняя четверть',
            'influence': 'Очищение, прощение, трансформация',
            'tarot_modifier': 'Подчеркивает необходимость очищения, прощения, трансформации',
            'energy': 'трансформационная, очищающая'
        },
        'waning_crescent': {
            'name': '🌘 Убывающий серп',
            'russian_name': 'Убывающий серп',
            'influence': 'Отпуск, отдых, подготовка к новому циклу',
            'tarot_modifier': 'Усиливает завершения, отдых, подготовку к новым началам',
            'energy': 'завершающая, отдыхающая'
        }
    }

    @staticmethod
    def calculate_moon_phase(date: datetime = None) -> Dict:
        """
        Рассчитывает текущую фазу луны для заданной даты

        Args:
            date: Дата для расчета (по умолчанию - текущая)

        Returns:
            Словарь с информацией о фазе луны
        """
        if date is None:
            date = datetime.now()

        # Референсная дата - новолуние 1 января 2000 года
        reference_date = datetime(2000, 1, 6, 18, 14)
        lunar_cycle_days = 29.530588  # Средняя продолжительность лунного цикла

        # Рассчитываем количество дней с референсной даты
        days_since_reference = (date - reference_date).total_seconds() / (24 * 3600)

        # Рассчитываем фазу луны (0-1, где 0 - новолуние, 0.5 - полнолуние)
        lunar_age = (days_since_reference % lunar_cycle_days) / lunar_cycle_days

        # Определяем фазу
        if lunar_age < 0.0625:  # 0-6.25%
            phase_key = 'new_moon'
        elif lunar_age < 0.1875:  # 6.25-18.75%
            phase_key = 'waxing_crescent'
        elif lunar_age < 0.3125:  # 18.75-31.25%
            phase_key = 'first_quarter'
        elif lunar_age < 0.4375:  # 31.25-43.75%
            phase_key = 'waxing_gibbous'
        elif lunar_age < 0.5625:  # 43.75-56.25%
            phase_key = 'full_moon'
        elif lunar_age < 0.6875:  # 56.25-68.75%
            phase_key = 'waning_gibbous'
        elif lunar_age < 0.8125:  # 68.75-81.25%
            phase_key = 'last_quarter'
        else:  # 81.25-100%
            phase_key = 'waning_crescent'

        # Рассчитываем процент видимости луны
        if lunar_age <= 0.5:
            illumination = lunar_age * 2
        else:
            illumination = (1 - lunar_age) * 2

        phase_info = MoonPhases.PHASES[phase_key].copy()
        phase_info.update({
            'phase_key': phase_key,
            'lunar_age': lunar_age,
            'illumination_percentage': round(illumination * 100, 1)
        })

        # Вычисляем даты без рекурсии
        if lunar_age <= 0.5:
            days_to_full = (0.5 - lunar_age) * lunar_cycle_days
        else:
            days_to_full = (1.5 - lunar_age) * lunar_cycle_days

        days_to_new = ((1 - lunar_age) % 1) * lunar_cycle_days

        phase_info.update({
            'next_full_moon': date + timedelta(days=days_to_full),
            'next_new_moon': date + timedelta(days=days_to_new)
        })

        return phase_info

    @staticmethod
    def get_tarot_modifier(phase_key: str, card_orientation: str) -> str:
        """
        Получить модификатор для интерпретации карты Таро в зависимости от фазы луны

        Args:
            phase_key: Ключ фазы луны
            card_orientation: Ориентация карты ('upright' или 'inverted')

        Returns:
            Строка с модификатором интерпретации
        """
        base_modifier = MoonPhases.PHASES[phase_key]['tarot_modifier']

        # Дополнительные модификации в зависимости от ориентации карты
        orientation_modifiers = {
            'upright': {
                'new_moon': 'В этот период карта усиливает внутренние процессы и скрытые возможности.',
                'full_moon': 'Карта проявляется с максимальной силой и эмоциональной глубиной.',
                'waning_crescent': 'Положительное значение карты помогает в процессах завершения и отдыха.'
            },
            'inverted': {
                'new_moon': 'Инвертированная карта может указывать на внутренние блоки, требующие внимания.',
                'full_moon': 'Перевернутая карта может усиливать эмоциональное напряжение или указывать на подавленные чувства.',
                'waning_crescent': 'Карта может указывать на сопротивление процессам завершения и отпускания.'
            }
        }

        specific_modifier = ""
        if phase_key in ['new_moon', 'full_moon', 'waning_crescent']:
            specific_modifier = orientation_modifiers[card_orientation].get(phase_key, "")

        return f"{base_modifier}\n{specific_modifier}".strip()

    @staticmethod
    def get_moon_affirmations(phase_key: str) -> list:
        """
        Получить аффирмации для текущей фазы луны

        Args:
            phase_key: Ключ фазы луны

        Returns:
            Список аффирмаций
        """
        affirmations = {
            'new_moon': [
                "Я открыта новым возможностям и начинаниям",
                "Мои намерения находят поддержку Вселенной",
                "Я сажаю семена для прекрасного будущего"
            ],
            'waxing_crescent': [
                "Моя энергия растет с каждым днем",
                "Я привлекаю желаемое в свою жизнь",
                "Мои цели становятся все более ясными"
            ],
            'first_quarter': [
                "Я преодолеваю препятствия с силой и решимостью",
                "Мои действия приводят к желаемым результатам",
                "Я принимаю смелые решения для своего роста"
            ],
            'waxing_gibbous': [
                "Я уверенна в своем пути и целях",
                "Моя подготовка приносит плоды",
                "Я приближаюсь к осуществлению своих мечтаний"
            ],
            'full_moon': [
                "Я отпускаю то, что больше не служит мне",
                "Моя интуиция ведет меня к правильным решениям",
                "Я проявляю свою истинную силу и потенциал"
            ],
            'waning_gibbous': [
                "Я благодарна за все уроки этого цикла",
                "Я отпускаю старые паттерны и убеждения",
                "Я готовлюсь к новому началу"
            ],
            'last_quarter': [
                "Я очищаю свою энергию и пространство",
                "Я прощаю себя и других для освобождения",
                "Я трансформирую вызовы в возможности"
            ],
            'waning_crescent': [
                "Я отдыхаю и восстанавливаю свои силы",
                "Я доверяю процессу жизни и отпускаю контроль",
                "Я готовлюсь к новому циклу с открытым сердцем"
            ]
        }

        return affirmations.get(phase_key, [])

    @staticmethod
    def format_moon_info(phase_info: Dict) -> str:
        """
        Форматирует информацию о фазе луны для отображения

        Args:
            phase_info: Словарь с информацией о фазе луны

        Returns:
            Отформатированная строка
        """
        return f"""{phase_info['name']} - {phase_info['russian_name']}

🌙 **Влияние:** {phase_info['influence']}
⚡ **Энергия:** {phase_info['energy']}
📊 **Освещенность:** {phase_info['illumination_percentage']}%

🌓 **Следующее полнолуние:** {phase_info['next_full_moon'].strftime('%d.%m.%Y')}
🌑 **Следующее новолуние:** {phase_info['next_new_moon'].strftime('%d.%m.%Y')}"""