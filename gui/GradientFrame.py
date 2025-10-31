import customtkinter as ctk
import math
from gui.SkyGradient import SkyGradient

def functime(sv, ev, ct, st, et) -> float:
    """Интенсивность от времени"""
    if ct is None:
        return sv
    else:
        return sv + (ev - sv) * math.sin((ct - st) / (et - st) * (math.pi / 2))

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

            if normalized_time < 0.354167:  # Ночь/рассвет
                base_color = (functime(0, 10, normalized_time, 0, 0.354167), # R
                              functime(0, 10, normalized_time, 0, 0.354167), # G
                              functime(0, 50, normalized_time, 0, 0.354167)) # B
                target_color = (functime(0, 70, normalized_time, 0, 0.354167),
                                functime(0, 70, normalized_time, 0, 0.354167),
                                functime(0, 120, normalized_time, 0, 0.354167))
            elif normalized_time < 0.5:  # Утро/день
                base_color = (functime(10, 135, normalized_time, 0.354167, 0.5),
                              functime(10, 206, normalized_time, 0.354167, 0.5),
                              functime(50, 235, normalized_time, 0.354167, 0.5))
                target_color = (functime(70, 255, normalized_time, 0.354167, 0.5),
                                functime(70, 255, normalized_time, 0.354167, 0.5),
                                functime(120, 255, normalized_time, 0.354167, 0.5))
            elif normalized_time < 0.708333:  # День/вечер
                base_color = (functime(135, 10, normalized_time, 0.5, 0.708333),
                              functime(206, 10, normalized_time, 0.5, 0.708333),
                              functime(235, 50, normalized_time, 0.5, 0.708333))
                target_color = (functime(255, 70, normalized_time, 0.5, 0.708333),
                                functime(255, 70, normalized_time, 0.5, 0.708333),
                                functime(255, 120, normalized_time, 0.5, 0.708333))
            else:  # Вечер/ночь
                base_color = (functime(10, 0, normalized_time, 0.708333, 1),
                              functime(10, 0, normalized_time, 0.708333, 1),
                              functime(50, 0, normalized_time, 0.708333, 1))
                target_color = (functime(70, 0, normalized_time, 0.708333, 1),
                                functime(70, 0, normalized_time, 0.708333, 1),
                                functime(120, 0, normalized_time, 0.708333, 1))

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
