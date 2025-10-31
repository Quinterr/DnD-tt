import math
from dataclasses import dataclass
from typing import Tuple, Optional


@dataclass
class Color:
    """Класс для представления цвета в RGB"""
    r: int
    g: int
    b: int

    def to_hex(self) -> str:
        """Конвертирует цвет в HEX-формат"""
        return f'#{self.r:02x}{self.g:02x}{self.b:02x}'

    @classmethod
    def interpolate(cls, color1: 'Color', color2: 'Color', progress: float) -> 'Color':
        """Интерполяция между двумя цветами"""
        progress = max(0.0, min(1.0, progress))
        r = int(color1.r + (color2.r - color1.r) * progress)
        g = int(color1.g + (color2.g - color1.g) * progress)
        b = int(color1.b + (color2.b - color1.b) * progress)
        return cls(r, g, b)


class SkyPeriod:
    """Класс для определения временных периодов суток"""
    NIGHT = (0.0, 0.1667)  # 00:00 - 04:00
    DAWN = (0.1667, 0.25)  # 04:00 - 06:00
    MORNING = (0.25, 0.3333)  # 06:00 - 08:00
    DAY = (0.3333, 0.6667)  # 08:00 - 16:00
    EVENING = (0.6667, 0.8333)  # 16:00 - 20:00
    LATE_NIGHT = (0.8333, 1.0)  # 20:00 - 00:00


class SkyGradient:
    """Класс для расчета градиента неба и позиции солнца"""

    # Цветовые палитры для разных периодов суток
    COLORS = {
        'night': Color(10, 10, 50),
        'dawn_start': Color(10, 10, 50),
        'dawn_end': Color(160, 110, 150),
        'morning_start': Color(160, 110, 150),
        'morning_end': Color(255, 255, 255),
        'day_base': Color(255, 255, 255),
        'evening_start': Color(255, 235, 255),
        'evening_end': Color(200, 100, 100),
        'late_night_start': Color(200, 100, 100),
        'late_night_end': Color(10, 10, 50)
    }

    SUN_COLORS = {
        'sunrise': "#FF4500",
        'morning': "#FFA500",
        'day': "#FFFF00",
        'evening': "#FFA500",
        'night': None
    }

    @staticmethod
    def _clamp(value: int, min_val: int = 0, max_val: int = 255) -> int:
        """Ограничивает значение в заданном диапазоне"""
        return max(min_val, min(max_val, value))

    @staticmethod
    def _calculate_progress(normalized_time: float, start: float, end: float) -> float:
        """Вычисляет прогресс в заданном временном интервале"""
        return (normalized_time - start) / (end - start)

    @classmethod
    def calculate_sky_color(cls, normalized_time: float) -> str:
        """Рассчитывает цвет неба в зависимости от времени суток"""

        if normalized_time < SkyPeriod.DAWN[0]:
            # Ночь
            return cls.COLORS['night'].to_hex()

        elif normalized_time < SkyPeriod.DAWN[1]:
            # Рассвет
            progress = cls._calculate_progress(normalized_time, *SkyPeriod.DAWN)
            color = Color.interpolate(cls.COLORS['dawn_start'], cls.COLORS['dawn_end'], progress)

        elif normalized_time < SkyPeriod.MORNING[1]:
            # Утро
            progress = cls._calculate_progress(normalized_time, *SkyPeriod.MORNING)
            color = Color.interpolate(cls.COLORS['morning_start'], cls.COLORS['morning_end'], progress)

        elif normalized_time < SkyPeriod.DAY[1]:
            # День
            progress = cls._calculate_progress(normalized_time, *SkyPeriod.DAY)
            # Легкие колебания цвета в течение дня
            r = 255
            g = cls._clamp(255 - int(20 * math.sin(progress * math.pi)))
            b = 255
            color = Color(r, g, b)

        elif normalized_time < SkyPeriod.EVENING[1]:
            # Вечер
            progress = cls._calculate_progress(normalized_time, *SkyPeriod.EVENING)
            color = Color.interpolate(cls.COLORS['evening_start'], cls.COLORS['evening_end'], progress)

        else:
            # Поздняя ночь
            progress = cls._calculate_progress(normalized_time, SkyPeriod.LATE_NIGHT[0], 1.0)
            progress = min(progress, 1.0)
            color = Color.interpolate(cls.COLORS['late_night_start'], cls.COLORS['late_night_end'], progress)

        return color.to_hex()

    @staticmethod
    def calculate_sun_position(normalized_time: float, canvas_width: int, canvas_height: int) -> Tuple[
        Optional[float], Optional[float]]:
        """Рассчитывает позицию солнца на небесном своде"""

        # Нормализуем время для расчета позиции солнца (0 = 6:00, 0.5 = 12:00, 1 = 18:00)
        sun_time = (normalized_time - 0.25) % 1.0
        if sun_time < 0:
            sun_time += 1.0

        # Если ночь (до 6:00 или после 18:00), солнце не видно
        if sun_time > 0.5:
            return None, None

        # Траектория солнца: равномерное движение по X, синусоидальное по Y
        x = sun_time * 2 * canvas_width
        y = canvas_height * 0.75 * (1 - math.sin(sun_time * math.pi * 2)) + canvas_height / 3

        return x, y

    @classmethod
    def calculate_sun_color(cls, normalized_time: float) -> Optional[str]:
        """Рассчитывает цвет солнца в зависимости от времени суток"""

        sun_time = (normalized_time - 0.25) % 1.0
        if sun_time < 0:
            sun_time += 1.0

        if sun_time > 0.5:  # Ночь
            return None

        # Определяем цвет солнца по времени
        if sun_time < 0.1:  # Восход
            return cls.SUN_COLORS['sunrise']
        elif sun_time < 0.15:  # Утро
            return cls.SUN_COLORS['morning']
        elif sun_time < 0.35:  # День
            return cls.SUN_COLORS['day']
        elif sun_time < 0.4:  # Вечер
            return cls.SUN_COLORS['evening']
        else:  # Закат
            return cls.SUN_COLORS['sunrise']

    @classmethod
    def get_sky_info(cls, normalized_time: float, canvas_width: int, canvas_height: int) -> dict:
        """Возвращает полную информацию о небесном своде"""
        return {
            'sky_color': cls.calculate_sky_color(normalized_time),
            'sun_position': cls.calculate_sun_position(normalized_time, canvas_width, canvas_height),
            'sun_color': cls.calculate_sun_color(normalized_time),
            'period': cls.get_time_period(normalized_time)
        }

    @staticmethod
    def get_time_period(normalized_time: float) -> str:
        """Возвращает текстовое описание времени суток"""
        if normalized_time < SkyPeriod.DAWN[0]:
            return "Ночь"
        elif normalized_time < SkyPeriod.DAWN[1]:
            return "Рассвет"
        elif normalized_time < SkyPeriod.MORNING[1]:
            return "Утро"
        elif normalized_time < SkyPeriod.DAY[1]:
            return "День"
        elif normalized_time < SkyPeriod.EVENING[1]:
            return "Вечер"
        else:
            return "Поздняя ночь"
