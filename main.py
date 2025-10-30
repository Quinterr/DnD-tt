import customtkinter as ctk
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
        if normalized_time < 0.25:  # Ночь → Утро
            r = int(0 * (1 - normalized_time / 0.25) + 135 * (normalized_time / 0.25))
            g = int(0 * (1 - normalized_time / 0.25) + 206 * (normalized_time / 0.25))
            b = int(50 * (1 - normalized_time / 0.25) + 235 * (normalized_time / 0.25))
        elif normalized_time < 0.5:  # Утро → День
            r = int(135 * (1 - (normalized_time - 0.25) / 0.25) + 255 * ((normalized_time - 0.25) / 0.25))
            g = int(206 * (1 - (normalized_time - 0.25) / 0.25) + 255 * ((normalized_time - 0.25) / 0.25))
            b = int(235 * (1 - (normalized_time - 0.25) / 0.25) + 255 * ((normalized_time - 0.25) / 0.25))
        elif normalized_time < 0.75:  # День → Вечер
            r = int(255 * (1 - (normalized_time - 0.5) / 0.25) + 255 * ((normalized_time - 0.5) / 0.25))
            g = int(255 * (1 - (normalized_time - 0.5) / 0.25) + 140 * ((normalized_time - 0.5) / 0.25))
            b = int(255 * (1 - (normalized_time - 0.5) / 0.25) + 0 * ((normalized_time - 0.5) / 0.25))
        else:  # Вечер → Ночь
            r = int(255 * (1 - (normalized_time - 0.75) / 0.25) + 0 * ((normalized_time - 0.75) / 0.25))
            g = int(140 * (1 - (normalized_time - 0.75) / 0.25) + 0 * ((normalized_time - 0.75) / 0.25))
            b = int(0 * (1 - (normalized_time - 0.75) / 0.25) + 50 * ((normalized_time - 0.75) / 0.25))

        return f'#{r:02x}{g:02x}{b:02x}'


class GradientFrame(ctk.CTkFrame):
    """Виджет для отображения градиента неба с ползунком"""

    def __init__(self, parent, gradient_callback=None):
        super().__init__(parent, height=100)
        self.gradient_callback = gradient_callback

        self.canvas = ctk.CTkCanvas(self, height=100, highlightthickness=0)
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
        self.canvas.configure(bg=color)
        self.slider.set(seconds)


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
        self.hours_entry.insert(0, "0")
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
        self.root.title("Часы с градиентом неба")
        self.root.geometry("400x500")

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
