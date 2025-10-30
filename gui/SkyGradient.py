import math

class SkyGradient:
    """Класс для расчета и отображения градиента неба"""

    @staticmethod
    def calculate_sky_color(normalized_time):
        """Рассчитывает цвет неба в зависимости от времени суток"""
        # Рассвет (4:00 - 6:00)
        if normalized_time < 0.1667:  # 4:00
            r, g, b = 10, 10, 50  # Темно-синий ночной
        elif normalized_time < 0.25:  # 4:00 - 6:00
            progress = (normalized_time - 0.1667) / 0.0833
            r = int(10 + 150 * progress)
            g = int(10 + 100 * progress)
            b = int(50 + 100 * progress)

        # Утро (6:00 - 8:00)
        elif normalized_time < 0.3333:  # 6:00 - 8:00
            progress = (normalized_time - 0.25) / 0.0833
            r = int(160 + 95 * progress)
            g = int(110 + 145 * progress)
            b = int(150 + 105 * progress)

        # День (8:00 - 16:00)
        elif normalized_time < 0.6667:  # 8:00 - 16:00
            progress = (normalized_time - 0.3333) / 0.3334
            # Легкие изменения в течение дня
            r = 255
            g = int(255 - 20 * math.sin(progress * math.pi))
            b = 255

        # Вечер (16:00 - 20:00)
        elif normalized_time < 0.8333:  # 16:00 - 20:00
            progress = (normalized_time - 0.6667) / 0.1666
            r = int(255 - 55 * progress)
            g = int(235 - 135 * progress)
            b = int(255 - 155 * progress)

        # Ночь (20:00 - 4:00)
        else:
            progress = min((normalized_time - 0.8333) / 0.1667, 1.0)
            r = int(200 - 190 * progress)
            g = int(100 - 90 * progress)
            b = int(100 + 50 * progress)

        return f'#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}'

    @staticmethod
    def calculate_sun_position(normalized_time, canvas_width, canvas_height):
        """Рассчитывает позицию солнца на небе"""
        # Солнце движется по синусоидальной траектории
        # 6:00 - восход (лево), 12:00 - зенит (центр), 18:00 - закат (право)

        # Нормализуем время для расчета позиции (0 = 6:00, 0.5 = 12:00, 1 = 18:00)
        sun_time = (normalized_time - 0.25) % 1.0
        if sun_time < 0:
            sun_time += 1.0

        # Если ночь (до 6:00 или после 18:00), солнце не видно
        if sun_time > 0.5:
            return None, None

        # Позиция по X - равномерное движение слева направо
        x = sun_time * 2 * canvas_width

        # Позиция по Y - синусоидальная траектория (вверху в зените)
        y = canvas_height * 0.3 * (1 + math.sin(sun_time * math.pi))

        return x, y

    @staticmethod
    def calculate_sun_color(normalized_time):
        """Рассчитывает цвет солнца в зависимости от времени суток"""
        sun_time = (normalized_time - 0.25) % 1.0
        if sun_time < 0:
            sun_time += 1.0

        if sun_time > 0.5:  # Ночь
            return None

        # Утренний/вечерний красный, дневной желтый
        if sun_time < 0.1 or sun_time > 0.4:  # Восход/закат
            return "#FF4500"  # Оранжево-красный
        elif sun_time < 0.15 or sun_time > 0.35:  # Утро/вечер
            return "#FFA500"  # Оранжевый
        else:  # День
            return "#FFFF00"  # Желтый

