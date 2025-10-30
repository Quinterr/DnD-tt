import customtkinter as ctk
from app.TimeModel import TimeModel
from gui.ControlPanel import ControlPanel
from gui.GradientFrame import GradientFrame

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
