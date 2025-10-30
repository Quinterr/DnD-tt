import customtkinter as ctk
import time
from datetime import datetime, timedelta


class SkyClockApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Часы с градиентом неба")
        self.root.geometry("400x500")

        # Переменные для управления временем
        self.current_time = datetime.now().replace(hour=0, minute=0, second=0)
        self.running = False
        self.speed = 1
        self.last_update = time.time()

        # Создание элементов интерфейса
        self.create_widgets()

        # Запуск обновления времени
        self.update_time()

    def create_widgets(self):
        # Верхний градиент с ползунком
        self.gradient_frame = ctk.CTkFrame(self.root, height=100)
        self.gradient_frame.pack(fill="x", padx=10, pady=10)

        self.canvas = ctk.CTkCanvas(self.gradient_frame, height=100, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)

        self.slider = ctk.CTkSlider(self.gradient_frame, from_=0, to=86400, command=self.update_gradient)
        self.slider.pack(fill="x", padx=5, pady=5)
        self.slider.set(43200)  # Полдень по умолчанию

        # Отображение времени
        self.time_label = ctk.CTkLabel(self.root, font=("Arial", 48))
        self.time_label.pack(pady=20)

        # Панель управления временем
        control_frame = ctk.CTkFrame(self.root)
        control_frame.pack(pady=10)

        # Установка времени
        time_set_frame = ctk.CTkFrame(control_frame)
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

        # Кнопки управления
        btn_frame = ctk.CTkFrame(control_frame)
        btn_frame.pack(pady=5)

        self.pause_btn = ctk.CTkButton(btn_frame, text="Пауза", command=self.toggle_pause)
        self.pause_btn.pack(side="left", padx=5)

        self.speed_btn = ctk.CTkButton(btn_frame, text="Ускорить x2", command=self.increase_speed)
        self.speed_btn.pack(side="left", padx=5)

        # Сдвиг времени
        shift_frame = ctk.CTkFrame(control_frame)
        shift_frame.pack(pady=5)

        ctk.CTkLabel(shift_frame, text="Сдвиг (сек):").pack(side="left", padx=5)
        self.shift_entry = ctk.CTkEntry(shift_frame, width=80)
        self.shift_entry.insert(0, "0")
        self.shift_entry.pack(side="left", padx=5)

        shift_btn = ctk.CTkButton(shift_frame, text="Применить", command=self.shift_time)
        shift_btn.pack(side="left", padx=5)

    def update_gradient(self, value=None):
        if value is None:
            value = self.slider.get()

        # Нормализуем время для расчета цвета
        normalized_time = float(value) / 86400  # Преобразуем в диапазон 0-1

        # Расчет цвета неба в зависимости от времени суток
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

        color = f'#{r:02x}{g:02x}{b:02x}'
        self.canvas.configure(bg=color)

    def update_time(self):
        if self.running:
            current = time.time()
            delta = current - self.last_update
            self.current_time += timedelta(seconds=delta * self.speed)
            self.last_update = current

        # Обновление отображения времени
        time_str = self.current_time.strftime("%H:%M:%S")
        self.time_label.configure(text=time_str)

        # Обновление градиента
        seconds_in_day = self.current_time.hour * 3600 + self.current_time.minute * 60 + self.current_time.second
        self.slider.set(seconds_in_day)
        self.update_gradient(seconds_in_day)

        self.root.after(50, self.update_time)

    def set_time(self):
        try:
            hours = int(self.hours_entry.get())
            minutes = int(self.minutes_entry.get())
            seconds = int(self.seconds_entry.get())
            self.current_time = self.current_time.replace(hour=hours, minute=minutes, second=seconds)
        except ValueError:
            pass

    def toggle_pause(self):
        self.running = not self.running
        self.pause_btn.configure(text="Старт" if not self.running else "Пауза")
        self.last_update = time.time()

    def increase_speed(self):
        self.speed *= 2
        self.speed_btn.configure(text=f"Ускорить x{self.speed}")

    def shift_time(self):
        try:
            shift = int(self.shift_entry.get())
            self.current_time += timedelta(seconds=shift)
        except ValueError:
            pass

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = SkyClockApp()
    app.run()
