import time
from datetime import datetime, timedelta

class TimeModel:
    """Модель для управления временем и его состоянием"""

    def __init__(self):
        self.current_time = datetime.now().replace(hour=0, minute=0, second=0)
        self.running = False
        self.speed = 1
        self.last_update = time.time()

    def update_time(self):
        """Обновляет время с учетом скорости"""
        if self.running:
            current = time.time()
            delta = current - self.last_update
            self.current_time += timedelta(seconds=delta * self.speed)
            self.last_update = current

    def set_time(self, hours, minutes, seconds):
        """Устанавливает конкретное время"""
        if hours < 0 or hours > 23:
            self.current_time = datetime.now().replace(hour=23, minute=59, second=59)
        self.current_time = self.current_time.replace(hour=hours, minute=minutes, second=seconds)

    def shift_time(self, seconds):
        """Сдвигает время на указанное количество секунд"""
        self.current_time += timedelta(seconds=seconds)

    def toggle_pause(self):
        """Переключает состояние паузы"""
        self.running = not self.running
        self.last_update = time.time()
        return self.running

    def increase_speed(self):
        """Увеличивает скорость в 2 раза"""
        self.speed *= 2
        if self.speed >= 32:
            self.speed = 1
        return self.speed

    def get_seconds_in_day(self):
        """Возвращает количество секунд с начала дня"""
        return self.current_time.hour * 3600 + self.current_time.minute * 60 + self.current_time.second

    def get_time_string(self):
        """Возвращает время в формате HH:MM:SS"""
        return self.current_time.strftime("%H:%M:%S")

