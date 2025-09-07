import random
from pgzero.builtins import Actor, Rect
import pgzrun
from pgzero.builtins import music

# ---------- Configuração da tela ----------
WIDTH = 800
HEIGHT = 600
TITLE = "Corre Corre!"

# ---------- Estados ----------
STATE_MENU = "menu"
STATE_PLAY = "play"

game_state = STATE_MENU
sound_enabled = True

# ---------- Música ----------
def play_music():
    if sound_enabled:
        try:
            music.play("musica")  
            music.set_volume(1)
        except Exception:
            pass

def stop_music():
    try:
        music.stop()
    except Exception:
        pass

# Inicia música automaticamente no menu
play_music()

# ---------- Player ----------
player = Actor("player1")
player.x = 100
player.y = HEIGHT - 200
player.vx = 0
player.vy = 0
player.on_ground = False
player.facing = "right"
player.walk_frame = 0
player.anim_timer = 0.0

# Sprites para animação
player_frames_right = ["player1", "player2"]
player_frames_left = ["player_idl_0", "player_run_1"]
inimigo_frames = ["inimigo1", "inimigo2"]

#  física
GRAVITY = 0.5
MOVE_SPEED = 4
JUMP_SPEED = -13
PLATFORM_WIDTH = 100
GROUND_Y = HEIGHT - 50  # altura do chão

# ---------- World objects ----------
platforms = []
stars = []
cactos = []
enemies = []
score = 0

# Controle de spawn
last_enemy_air_spawn = 0.0
last_enemy_ground_spawn = 0.0
ENEMY_AIR_INTERVAL = 2.0     # voador
ENEMY_GROUND_INTERVAL = 3.0  # terrestre

# ----------  solo inicial ----------
def create_ground():
    platforms.clear()
    x = 0
    while x < WIDTH + PLATFORM_WIDTH:
        p = Actor("platform")
        p.x = x
        p.y = GROUND_Y
        platforms.append(p)
        x += PLATFORM_WIDTH
"""Cria novas plataformas à direita quando o player avança"""
def extend_ground():
    last_platform = platforms[-1]
    x = last_platform.x + PLATFORM_WIDTH
    for _ in range(5):  
        p = Actor("platform")
        p.x = x
        p.y = GROUND_Y
        platforms.append(p)
        x += PLATFORM_WIDTH

# ---------- Cactos ----------
def spawn_cacto():
    if cactos and platforms[-1].x - cactos[-1].x < 200:
        return  # mantém distância mínima
    if random.random() < 0.3:  # chance de 30%
        x = platforms[-1].x
        c = Actor("cactor")
        c.x = x
        c.y = GROUND_Y - 40
        cactos.append(c)

# ---------- Estrelas ----------
def spawn_star():
    if random.random() < 0.5:  # chance de 20%
        x = platforms[-1].x
        s = Actor("star")
        s.x = x
        s.y = GROUND_Y - 150
        stars.append(s)

def collect_stars():
    global score
    for s in stars[:]:
        if player.colliderect(s):
            score += 1
            stars.remove(s)

# ---------- Inimigos ----------
def spawn_enemy_air():
    """Inimigo voador"""
    e = Actor(inimigo_frames[0])
    e.x = WIDTH + 40
    e.y = GROUND_Y - random.randint(160, 200)
    e.vx = -4.5
    e.walk_frame = 0
    e.anim_timer = 0.0
    enemies.append(e)

def spawn_enemy_ground():
    """Inimigo terrestre"""
    e = Actor(inimigo_frames[0])
    e.x = WIDTH + 40
    e.y = GROUND_Y - 60
    e.vx = -2.5
    e.walk_frame = 0
    e.anim_timer = 0.0
    enemies.append(e)

def update_enemies(dt):
    global enemies
    for e in enemies[:]:
        e.x += e.vx

        # animação
        e.anim_timer += dt
        if e.anim_timer > 0.2:
            e.anim_timer = 0
            e.walk_frame = (e.walk_frame + 1) % len(inimigo_frames)
            e.image = inimigo_frames[e.walk_frame]

        if e.x < -50:
            enemies.remove(e)

        if player.colliderect(e):
            game_over()
            return

# ---------- Inicializa / reseta ----------
def start_game():
    global score, stars, cactos, enemies, game_state
    global last_enemy_air_spawn, last_enemy_ground_spawn
    score = 0
    player.x = 100
    player.y = HEIGHT - 200
    player.vx = 0
    player.vy = 0
    player.on_ground = False
    player.walk_frame = 0
    player.anim_timer = 0.0
    stars = []
    cactos = []
    enemies = []
    create_ground()
    last_enemy_air_spawn = 0.0
    last_enemy_ground_spawn = 0.0
    if sound_enabled:
        play_music()
    game_state = STATE_PLAY

def game_over():
    stop_music()
    global game_state
    game_state = STATE_MENU
    if sound_enabled:
        play_music()

# ---------- Colisão ----------
def actor_on_platform(a, p):
    if a.y + (a.height / 2) >= p.y - 5 and a.y + (a.height / 2) <= p.y + 5:
        if (a.x + a.width / 2) > (p.x - p.width / 2) and (a.x - a.width / 2) < (p.x + p.width / 2):
            return True
    return False

# ---------- Update ----------
def update(dt):
    global game_state, last_enemy_air_spawn, last_enemy_ground_spawn

    if game_state != STATE_PLAY:
        return

    # Controle
    left = keyboard.left or keyboard.a
    right = keyboard.right or keyboard.d
    if left and not right:
        player.vx = -MOVE_SPEED
        player.facing = "left"
    elif right and not left:
        player.vx = MOVE_SPEED
        player.facing = "right"
    else:
        player.vx = 0

    if (keyboard.space or keyboard.up) and player.on_ground:
        player.vy = JUMP_SPEED
        player.on_ground = False

    # Física
    player.vy += GRAVITY
    player.x += player.vx
    player.y += player.vy

    # Colisão com plataformas (chão)
    player.on_ground = False
    for p in platforms:
        if actor_on_platform(player, p):
            player.vy = 0
            player.y = p.y - (player.height / 2) - 1
            player.on_ground = True
            break

    # Colisão com cactos
    for c in cactos:
        if player.colliderect(c):
            game_over()
            return

    # Coleta de estrelas
    collect_stars()

    # Animação do player
    if player.vx != 0:
        player.anim_timer += dt
        if player.anim_timer > 0.15:
            player.anim_timer = 0
            player.walk_frame = (player.walk_frame + 1) % len(player_frames_right)
    else:
        player.walk_frame = 0

    # Avanço do cenário
    if player.x > WIDTH // 2:
        dx = player.x - (WIDTH // 2)
        player.x = WIDTH // 2

        for p in platforms:
            p.x -= dx
        for s in stars:
            s.x -= dx
        for c in cactos:
            c.x -= dx
        for e in enemies:
            e.x -= dx

        # remove plataformas
        while platforms and platforms[0].x < -PLATFORM_WIDTH:
            platforms.pop(0)

        # estende cenário
        if platforms[-1].x < WIDTH:
            extend_ground()
            spawn_cacto()
            spawn_star()

    # Inimigos aéreos
    last_enemy_air_spawn += dt
    if last_enemy_air_spawn >= ENEMY_AIR_INTERVAL:
        spawn_enemy_air()
        last_enemy_air_spawn = 0.0

    # Inimigos terrestres
    last_enemy_ground_spawn += dt
    if last_enemy_ground_spawn >= ENEMY_GROUND_INTERVAL:
        spawn_enemy_ground()
        last_enemy_ground_spawn = 0.0

    # Atualiza inimigos
    update_enemies(dt)

# ---------- Draw ----------
def draw_menu():
    try:
        screen.blit("backgroundmundo", (0, 0))
    except Exception:
        screen.fill((25, 25, 40))

    screen.draw.text(TITLE, center=(WIDTH//2, 100), fontsize=48, color="white")

    start_rect = Rect((WIDTH//2 - 120, HEIGHT//2 - 80), (240, 50))
    toggle_rect = Rect((WIDTH//2 - 120, HEIGHT//2 - 10), (240, 50))
    quit_rect = Rect((WIDTH//2 - 120, HEIGHT//2 + 70), (240, 50))

    screen.draw.filled_rect(start_rect, (40, 120, 200))
    screen.draw.text("START", center=start_rect.center, fontsize=36, color="white")

    screen.draw.filled_rect(toggle_rect, (60, 60, 60))
    screen.draw.text("SOM: " + ("HABILITADO" if sound_enabled else "DESABILITADO"),
                     center=toggle_rect.center, fontsize=28, color="white")

    screen.draw.filled_rect(quit_rect, (180, 40, 40))
    screen.draw.text("SAIR", center=quit_rect.center, fontsize=30, color="white")

def draw_play():
    try:
        screen.blit("backgroundmundo", (0, 0))
    except Exception:
        screen.fill((20, 20, 40))

    for p in platforms:
        p.draw()
    for s in stars:
        s.draw()
    for c in cactos:
        c.draw()
    for e in enemies:
        e.draw()

    # animação do player
    if player.facing == "right":
        player.image = player_frames_right[player.walk_frame]
    else:
        player.image = player_frames_left[player.walk_frame]

    player.draw()
    screen.draw.text(f"Pontos: {score}", topright=(WIDTH - 20, 20), fontsize=36, color="white")

# ---------- Inicialização ----------
create_ground()

def on_key_down(key):
    if key == keys.Q:
        quit()
    elif key == keys.RETURN and game_state == STATE_MENU:
        start_game()

def on_mouse_down(pos, button):
    start_rect = Rect((WIDTH//2 - 120, HEIGHT//2 - 80), (240, 50))
    toggle_rect = Rect((WIDTH//2 - 120, HEIGHT//2 - 10), (240, 50))
    quit_rect = Rect((WIDTH//2 - 120, HEIGHT//2 + 70), (240, 50))

    global sound_enabled
    if start_rect.collidepoint(pos):
        start_game()
    elif toggle_rect.collidepoint(pos):
        sound_enabled = not sound_enabled
        if sound_enabled:
            play_music()
        else:
            stop_music()
    elif quit_rect.collidepoint(pos):
        quit()

def draw():
    screen.clear()
    if game_state == STATE_MENU:
        draw_menu()
    elif game_state == STATE_PLAY:
        draw_play()

pgzrun.go()
