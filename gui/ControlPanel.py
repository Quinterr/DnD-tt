import customtkinter as ctk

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
