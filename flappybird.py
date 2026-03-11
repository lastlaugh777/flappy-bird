import pygame
from random import randint
import os
import time

pygame.init()
pygame.mixer.init()

BASE_DIR = os.path.dirname(__file__)

window_size = (1200, 800)
window = pygame.display.set_mode(window_size)
pygame.display.set_caption("Flappy Bird")

clock = pygame.time.Clock()

# Звуки
try:
    jump_sound = pygame.mixer.Sound(os.path.join(BASE_DIR,"sounds","jump.mp3"))
    point_sound = pygame.mixer.Sound(os.path.join(BASE_DIR,"sounds","point.mp3"))
    hit_sound = pygame.mixer.Sound(os.path.join(BASE_DIR,"sounds","hit.mp3"))
    button_sound = pygame.mixer.Sound(os.path.join(BASE_DIR,"sounds","button_click.mp3"))
    jump_sound.set_volume(0.25)
except:
    jump_sound = point_sound = hit_sound = button_sound = None

# Картинки
bird_img = pygame.image.load(os.path.join(BASE_DIR,"images","bird.png")).convert_alpha()
bird_img = pygame.transform.scale(bird_img,(80,60))

bg = pygame.image.load(os.path.join(BASE_DIR,"images","background.jpg")).convert()
bg = pygame.transform.scale(bg,window_size)

pipe_img = pygame.image.load(os.path.join(BASE_DIR,"images","truba.png")).convert_alpha()
pipe_img = pygame.transform.scale(pipe_img,(140,600))
pipe_img_top = pygame.transform.flip(pipe_img,False,True)

# Фон
bg_scroll = 0
bg_speed = 2

# Гравець
player_rect = pygame.Rect(150,window_size[1]//2,70,50)
velocity = 0
gravity = 0.35
jump_power = -8

# Ефекти
particles = []

# Труби
pipe_speed = 5
def generate_pipes(start_x,count=5,gap=260):
    new_pipes=[]
    for i in range(count):
        height = randint(150,450)
        top_pipe = pygame.Rect(start_x + i*500,height-600,140,600)
        bottom_pipe = pygame.Rect(start_x + i*500,height+gap,140,800)
        new_pipes.append({"type":"top","rect":top_pipe,"passed":False})
        new_pipes.append({"type":"bottom","rect":bottom_pipe,"passed":False})
    return new_pipes

pipes = generate_pipes(window_size[0]+200)

# Інтерфейс
main_font = pygame.font.Font(None,100)
button_font = pygame.font.Font(None,55)
restart_rect = pygame.Rect(window_size[0]//2-125,450,250,80)

score = 0
score_anim = 1
lose = False
fall_speed = 2

# Початок
window.fill((0,0,0))
start_text = main_font.render("Зачекайте пару секунд...", True, (255,255,255))
window.blit(start_text, (window_size[0]//2 - start_text.get_width()//2, window_size[1]//2 - 50))
pygame.display.update()
time.sleep(3)

# Цикл гри
run=True
while run:
    # Події
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            run=False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_SPACE and not lose:
                velocity = jump_power
                if jump_sound: jump_sound.play()
        if e.type == pygame.MOUSEBUTTONDOWN:
            if lose and restart_rect.collidepoint(e.pos):
                if button_sound: button_sound.play()
                lose=False
                score=0
                pipes = generate_pipes(window_size[0]+200)
                player_rect.y = window_size[1]//2
                velocity=0
                fall_speed=2
                particles=[]

    # Фізика
    if not lose:
        bg_scroll += bg_speed
        if bg_scroll >= window_size[0]:
            bg_scroll = 0

        velocity += gravity
        player_rect.y += velocity

        particles.append([player_rect.centerx-20,player_rect.centery,10])
        for p in particles:
            p[0] -= pipe_speed
            p[2] -= 0.3
        particles = [p for p in particles if p[2] > 0]

    # Малюємо фон
    window.blit(bg,(bg_scroll - window_size[0],0))
    window.blit(bg,(bg_scroll,0))

    # Частинки
    for p in particles:
        pygame.draw.circle(window,(255,255,255),(int(p[0]),int(p[1])),int(p[2]))

    # Хітбокс птаха
    bird_hitbox = pygame.Rect(
        player_rect.x+15,
        player_rect.y+10,
        player_rect.w-30,
        player_rect.h-20
    )

    # Труби
    for pipe_data in pipes[:]:
        pipe = pipe_data["rect"]
        if not lose: pipe.x -= pipe_speed

        if pipe_data["type"]=="top":
            window.blit(pipe_img_top,(pipe.x,pipe.y))
        else:
            window.blit(pipe_img,(pipe.x,pipe.y))

        if bird_hitbox.colliderect(pipe):
            if not lose and hit_sound: hit_sound.play()
            lose=True

        if not lose and pipe_data["type"]=="top" and not pipe_data["passed"]:
            if player_rect.left > pipe.right:
                score += 1
                score_anim = 1.4
                pipe_data["passed"]=True
                if point_sound: point_sound.play()

        if pipe.right < 0: pipes.remove(pipe_data)

    if len(pipes) < 6:
        last_x = pipes[-1]["rect"].x if pipes else window_size[0]
        pipes += generate_pipes(last_x+500)

    # Поворот птаха
    angle = -velocity*3
    angle = max(-70,min(30,angle))
    rotated_bird = pygame.transform.rotate(bird_img,angle)
    window.blit(rotated_bird,(player_rect.x-5,player_rect.y-5))

    # Рахунок
    score_anim *= 0.95
    score_font = pygame.font.Font(None,int(100*score_anim))
    score_str = str(score)
    score_shadow = score_font.render(score_str,True,(0,0,0))
    score_text = score_font.render(score_str,True,(255,255,255))
    score_x = window_size[0]//2 - score_text.get_width()//2
    window.blit(score_shadow,(score_x+4,54))
    window.blit(score_text,(score_x,50))

    # Колізія з землею/стелею
    if player_rect.bottom >= window_size[1] or player_rect.top <= 0:
        lose=True

    # Кінець гри
    if lose:
        if player_rect.bottom < window_size[1]:
            player_rect.y += fall_speed
            fall_speed *= 1.05

        mouse_pos = pygame.mouse.get_pos()
        btn_color = (200,0,0)
        if restart_rect.collidepoint(mouse_pos):
            btn_color = (255,50,50)
        pygame.draw.rect(window,(50,0,0),(restart_rect.x+5,restart_rect.y+5,250,80),border_radius=15)
        pygame.draw.rect(window,btn_color,restart_rect,border_radius=15)
        btn_txt = button_font.render("RESTART",True,(255,255,255))
        window.blit(btn_txt,(restart_rect.x+35,restart_rect.y+20))

    pygame.display.update()
    clock.tick(60)

pygame.quit()