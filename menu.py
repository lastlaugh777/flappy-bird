import tkinter as tk
from tkinter import Canvas
import subprocess
from pygame import mixer
import os
from PIL import Image, ImageTk
import math

BASE_DIR = os.path.dirname(__file__)

# ЗВУКИ
mixer.init()
def play_click():
    try:
        s = mixer.Sound(os.path.join(BASE_DIR, "sounds", "button_click.mp3"))
        s.set_volume(0.4)
        s.play()
    except: pass

# ВІКНО
app = tk.Tk()
app.geometry("450x600")
app.title("Flappy Bird")
app.resizable(False, False)

# Створюємо чисте полотно
canvas = Canvas(app, width=450, height=600, highlightthickness=0, bd=0)
canvas.pack(fill="both", expand=True)

# Шляхи
bg_path = os.path.join(BASE_DIR, "images", "background.jpg")
bird_path = os.path.join(BASE_DIR, "images", "bird.png")

# ФОН
if os.path.exists(bg_path):
    bg_raw = Image.open(bg_path).resize((450, 600))
    bg_img = ImageTk.PhotoImage(bg_raw)
    canvas.create_image(0, 0, image=bg_img, anchor="nw")

# ПТАШКА
if os.path.exists(bird_path):
    bird_raw = Image.open(bird_path).resize((100, 75))
    bird_img = ImageTk.PhotoImage(bird_raw)
    bird_item = canvas.create_image(225, 120, image=bird_img)

# ФУНКЦІЯ ОБВОДКИ 
def draw_text(x, y, text, size, color):
    for ox, oy in [(-3,-3), (3,3), (-3,3), (3,-3)]:
        canvas.create_text(x+ox, y+oy, text=text, font=("Impact", size), fill="black")
    return canvas.create_text(x, y, text=text, font=("Impact", size), fill=color)

draw_text(225, 240, "FLAPPY", 80, "#FFCC00")
draw_text(225, 330, "BIRD", 80, "#FFCC00")

# КНОПКИ 
def start_game(e=None):
    play_click()
    app.after(200, lambda: subprocess.Popen(["python", os.path.join(BASE_DIR, "flappybird.py")]))
    app.after(300, app.destroy)

# Кнопка PLAY 
def draw_btn(x1, y1, x2, y2, text):
    r = 25
    points = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2, x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
    rect = canvas.create_polygon(points, fill="#2ECC71", outline="white", width=3, smooth=True)
    txt = canvas.create_text((x1+x2)/2, (y1+y2)/2, text=text, font=("Impact", 40), fill="white")
    return rect, txt

play_rect, play_txt = draw_btn(115, 420, 335, 500, "PLAY")

# Кнопка EXIT
exit_shadow = canvas.create_text(225, 563, text="EXIT GAME", font=("Arial", 20, "bold"), fill="black")
exit_btn = canvas.create_text(225, 560, text="EXIT GAME", font=("Arial", 20, "bold"), fill="white")

# АНІМАЦІЯ НАВЕДЕННЯ
def on_hover_play(e):
    canvas.itemconfig(play_rect, fill="#27AE60", width=6)
    canvas.itemconfig(play_txt, fill="#FFCC00")

def on_leave_play(e):
    canvas.itemconfig(play_rect, fill="#2ECC71", width=3)
    canvas.itemconfig(play_txt, fill="white")

def on_hover_exit(e):
    canvas.itemconfig(exit_btn, fill="#FF4444", font=("Arial", 22, "bold"))

def on_leave_exit(e):
    canvas.itemconfig(exit_btn, fill="white", font=("Arial", 20, "bold"))

# Прив'язки
canvas.tag_bind(play_rect, "<Button-1>", start_game)
canvas.tag_bind(play_txt, "<Button-1>", start_game)
canvas.tag_bind(play_rect, "<Enter>", on_hover_play)
canvas.tag_bind(play_rect, "<Leave>", on_leave_play)

canvas.tag_bind(exit_btn, "<Button-1>", lambda e: app.destroy())
canvas.tag_bind(exit_btn, "<Enter>", on_hover_exit)
canvas.tag_bind(exit_btn, "<Leave>", on_leave_exit)

# АНІМАЦІЯ ПТАШКИ
def animate(step=0):
    y_off = math.sin(step) * 15
    canvas.coords(bird_item, 225, 120 + y_off)
    app.after(30, lambda: animate(step + 0.1))

animate()
app.mainloop()