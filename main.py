import customtkinter as ctk
import time
from datetime import datetime, timedelta
import math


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
        return self.speed

    def get_seconds_in_day(self):
        """Возвращает количество секунд с начала дня"""
        return self.current_time.hour * 3600 + self.current_time.minute * 60 + self.current_time.second

    def get_time_string(self):
        """Возвращает время в формате HH:MM:SS"""
        return self.current_time.strftime("%H:%M:%S")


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


class GradientFrame(ctk.CTkFrame):
    """Виджет для отображения градиента неба с ползунком и солнцем"""

    def __init__(self, parent, gradient_callback=None):
        super().__init__(parent, height=150)
        self.gradient_callback = gradient_callback

        self.canvas = ctk.CTkCanvas(self, height=150, highlightthickness=0, bg='black')
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)

        self.slider = ctk.CTkSlider(self, from_=0, to=86400, command=self.on_slider_changed)
        self.slider.pack(fill="x", padx=5, pady=5)
        self.slider.set(43200)  # Полдень по умолчанию

        self.pack(fill="x", padx=10, pady=10)

    def on_slider_changed(self, value):
        """Обработчик изменения ползунка"""
        if self.gradient_callback:
            self.gradient_callback(value)

    def update_gradient(self, seconds):
        """Обновляет градиент по количеству секунд"""
        normalized_time = float(seconds) / 86400
        color = SkyGradient.calculate_sky_color(normalized_time)

        # Очищаем canvas и устанавливаем фон
        self.canvas.delete("all")
        self.canvas.configure(bg=color)

        # Получаем размеры canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width > 1 and canvas_height > 1:
            # Рисуем градиентное небо
            self.draw_sky_gradient(normalized_time, canvas_width, canvas_height)

            # Рисуем солнце
            sun_x, sun_y = SkyGradient.calculate_sun_position(normalized_time, canvas_width, canvas_height)
            sun_color = SkyGradient.calculate_sun_color(normalized_time)

            if sun_x is not None and sun_y is not None and sun_color:
                self.draw_sun(sun_x, sun_y, sun_color)

            # Рисуем землю
            self.draw_ground(canvas_width, canvas_height, normalized_time)

        self.slider.set(seconds)

    def draw_sky_gradient(self, normalized_time, width, height):
        """Рисует градиентное небо"""
        for y in range(height):
            # Интенсивность градиента зависит от высоты
            progress = y / height

            if normalized_time < 0.25:  # Ночь/рассвет
                base_color = (10, 10, 50)
                target_color = (70, 70, 120)
            elif normalized_time < 0.5:  # Утро/день
                base_color = (135, 206, 235)
                target_color = (255, 255, 255)
            elif normalized_time < 0.75:  # День/вечер
                base_color = (255, 255, 255)
                target_color = (255, 165, 0)
            else:  # Вечер/ночь
                base_color = (255, 140, 0)
                target_color = (10, 10, 50)

            # Интерполяция цвета
            r = int(base_color[0] + (target_color[0] - base_color[0]) * progress)
            g = int(base_color[1] + (target_color[1] - base_color[1]) * progress)
            b = int(base_color[2] + (target_color[2] - base_color[2]) * progress)

            color = f'#{r:02x}{g:02x}{b:02x}'
            self.canvas.create_line(0, y, width, y, fill=color)

    def draw_sun(self, x, y, color):
        """Рисует солнце с эффектом свечения"""
        radius = 20

        # Внешнее свечение (без альфа-канала)
        for r in range(radius + 5, radius, -1):
            # Вместо альфа-канала используем более светлые оттенки
            if color == "#FF4500":  # Оранжево-красный
                glow_color = "#FFA07A"  # Светлый оранжево-красный
            elif color == "#FFA500":  # Оранжевый
                glow_color = "#FFD700"  # Золотой
            else:  # Желтый
                glow_color = "#FFFFE0"  # Светло-желтый

            self.canvas.create_oval(x - r, y - r, x + r, y + r,
                                    fill=glow_color, outline="")

        # Основной круг солнца
        self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                                fill=color, outline="")

    def draw_ground(self, width, height, normalized_time):
        """Рисует землю/горизонт"""
        ground_height = height * 0.2
        ground_y = height - ground_height

        if normalized_time < 0.25:  # Ночь
            ground_color = "#2F4F4F"  # Темно-серый
        elif normalized_time < 0.5:  # Утро/день
            ground_color = "#228B22"  # Зеленый
        elif normalized_time < 0.75:  # Вечер
            ground_color = "#8B4513"  # Коричневый
        else:  # Ночь
            ground_color = "#2F4F4F"  # Темно-серый

        self.canvas.create_rectangle(0, ground_y, width, height,
                                     fill=ground_color, outline="")


class ControlPanel:
    """Панель управления временем"""

    def __init__(self, parent, time_model):
        self.time_model = time_model
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(pady=10)

        self.create_time_setter()
        self.create_control_buttons()
        self.create_shift_controls()

    def create_time_setter(self):
        """Создает элементы для установки времени"""
        time_set_frame = ctk.CTkFrame(self.frame)
        time_set_frame.pack(pady=5)

        ctk.CTkLabel(time_set_frame, text="Часы:").grid(row=0, column=0, padx=5)
        self.hours_entry = ctk.CTkEntry(time_set_frame, width=50)
        self.hours_entry.insert(0, "12")
        self.hours_entry.grid(row=0, column=1, padx=5)

        ctk.CTkLabel(time_set_frame, text="Минуты:").grid(row=0, column=2, padx=5)
        self.minutes_entry = ctk.CTkEntry(time_set_frame, width=50)
        self.minutes_entry.insert(0, "0")
        self.minutes_entry.grid(row=0, column=3, padx=5)

        ctk.CTkLabel(time_set_frame, text="Секунды:").grid(row=0, column=4, padx=5)
        self.seconds_entry = ctk.CTkEntry(time_set_frame, width=50)
        self.seconds_entry.insert(0, "0")
        self.seconds_entry.grid(row=0, column=5, padx=5)

        set_time_btn = ctk.CTkButton(time_set_frame, text="Установить", command=self.set_time)
        set_time_btn.grid(row=0, column=6, padx=5)

    def create_control_buttons(self):
        """Создает кнопки управления"""
        btn_frame = ctk.CTkFrame(self.frame)
        btn_frame.pack(pady=5)

        self.pause_btn = ctk.CTkButton(btn_frame, text="Пауза", command=self.toggle_pause)
        self.pause_btn.pack(side="left", padx=5)

        self.speed_btn = ctk.CTkButton(btn_frame, text="Ускорить x2", command=self.increase_speed)
        self.speed_btn.pack(side="left", padx=5)

    def create_shift_controls(self):
        """Создает элементы для сдвига времени"""
        shift_frame = ctk.CTkFrame(self.frame)
        shift_frame.pack(pady=5)

        ctk.CTkLabel(shift_frame, text="Сдвиг (сек):").pack(side="left", padx=5)
        self.shift_entry = ctk.CTkEntry(shift_frame, width=80)
        self.shift_entry.insert(0, "0")
        self.shift_entry.pack(side="left", padx=5)

        shift_btn = ctk.CTkButton(shift_frame, text="Применить", command=self.shift_time)
        shift_btn.pack(side="left", padx=5)

    def set_time(self):
        """Устанавливает время из полей ввода"""
        try:
            hours = int(self.hours_entry.get())
            minutes = int(self.minutes_entry.get())
            seconds = int(self.seconds_entry.get())
            self.time_model.set_time(hours, minutes, seconds)
        except ValueError:
            pass

    def toggle_pause(self):
        """Переключает паузу и обновляет текст кнопки"""
        is_running = self.time_model.toggle_pause()
        self.pause_btn.configure(text="Старт" if not is_running else "Пауза")

    def increase_speed(self):
        """Увеличивает скорость и обновляет текст кнопки"""
        speed = self.time_model.increase_speed()
        self.speed_btn.configure(text=f"Ускорить x{speed}")

    def shift_time(self):
        """Сдвигает время на указанное количество секунд"""
        try:
            shift = int(self.shift_entry.get())
            self.time_model.shift_time(shift)
        except ValueError:
            pass


class SkyClockApp:
    """Основной класс приложения"""

    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Часы с градиентом неба и солнцем")
        self.root.geometry("500x600")

        # Модель времени
        self.time_model = TimeModel()

        # Создание элементов интерфейса
        self.create_widgets()

        # Запуск обновления времени
        self.update_time()

    def create_widgets(self):
        """Создает все виджеты интерфейса"""
        # Градиент с ползунком
        self.gradient_frame = GradientFrame(self.root, self.update_gradient_from_slider)

        # Отображение времени
        self.time_label = ctk.CTkLabel(self.root, font=("Arial", 48))
        self.time_label.pack(pady=20)

        # Панель управления
        self.control_panel = ControlPanel(self.root, self.time_model)

    def update_gradient_from_slider(self, value):
        """Обновляет градиент при изменении ползунка"""
        seconds = float(value)
        self.gradient_frame.update_gradient(seconds)

        # Также обновляем время в модели
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        self.time_model.set_time(hours, minutes, seconds)

    def update_time(self):
        """Основной цикл обновления времени"""
        self.time_model.update_time()

        # Обновление отображения
        time_str = self.time_model.get_time_string()
        self.time_label.configure(text=time_str)

        # Обновление градиента
        seconds_in_day = self.time_model.get_seconds_in_day()
        self.gradient_frame.update_gradient(seconds_in_day)

        self.root.after(50, self.update_time)

    def run(self):
        """Запускает приложение"""
        self.root.mainloop()


if __name__ == "__main__":
    app = SkyClockApp()
    app.run()
