import pygame
import random
import sys
from mainmenu import main_menu
from slash import should_hit, draw_slashes, create_slash_rect


pygame.init()

# ================== SETUP ==================
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("the knight")
clock = pygame.time.Clock()

bg_color = (30, 150, 50)
bg_color2 = (0, 0, 0)

player_color = (200, 50, 50)
enemy_color = (14, 135, 204)

# ================== PLAYER ==================
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_size = 40
player_speed = 6
facing = (1, 0)

# ================== SLASH ==================
slashes = []
attack_radius = 60
attack = False

# ================== ENEMY ==================
ENEMY_COUNT = 6
ENEMY_SIZE = 15
enemies = []
wave = 1


# ================== MENU ==================
if not main_menu(screen, clock, WIDTH, HEIGHT, bg_color2):
    pygame.quit()
    sys.exit()


# ================== FUNCTIONS ==================
def spawn_enemies(amount):
    enemies = []
    for _ in range(amount):
        x = random.randint(0, WIDTH - ENEMY_SIZE)
        y = random.randint(0, HEIGHT - ENEMY_SIZE)
        enemies.append({
            'x': x,
            'y': y,
            'hp': 3 + (wave - 1)
        })
    return enemies


enemies = spawn_enemies(ENEMY_COUNT)

# ================== GAME LOOP ==================
running = True
while running:

    # ---------- INPUT ----------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_l:
                attack = True

    keys = pygame.key.get_pressed()

    # ---------- PLAYER MOVE ----------
    if keys[pygame.K_a]:
        player_x -= player_speed
        facing = (-1, 0)
    if keys[pygame.K_d]:
        player_x += player_speed
        facing = (1, 0)
    if keys[pygame.K_w]:
        player_y -= player_speed
        facing = (0, -1)
    if keys[pygame.K_s]:
        player_y += player_speed
        facing = (0, 1)

    player_x = max(0, min(player_x, WIDTH - player_size))
    player_y = max(0, min(player_y, HEIGHT - player_size))

    # ---------- CREATE SLASH ----------
    if attack:
        center = (
            player_x + player_size // 2,
            player_y + player_size // 2
        )

        slash = create_slash_rect(
            player_center=center,
            facing=facing,
            attack_range=120,
            thickness=10,
            lifespan=30,
            damage=1
        )

        slashes.append(slash)
        attack = False

    # ---------- UPDATE SLASH & HIT ----------
    for sl in slashes[:]:
        sl['age'] += 1

        for enemy in enemies[:]:
          if should_hit(sl, enemy, ):
                enemy['hp'] -= sl['damage']
                if enemy['hp'] <= 0:
                    enemies.remove(enemy)

        if sl['age'] >= sl['lifespan']:
            slashes.remove(sl)

    # ---------- NEXT WAVE ----------
    if len(enemies) == 0:
        wave += 1
        enemies = spawn_enemies(ENEMY_COUNT + wave)

    # ---------- DRAW ----------
    screen.fill(bg_color)

    pygame.draw.rect(
        screen,
        player_color,
        (player_x, player_y, player_size, player_size)
    )

    

    draw_slashes(screen, slashes, color=(0, 0, 255))

    for sl in slashes:
        pygame.draw.rect(screen, (255, 0, 0), sl['rect'], 2)

    for enemy in enemies:
        pygame.draw.circle(
        screen,
        enemy_color,
        (int(enemy['x']), int(enemy['y'])),
        ENEMY_SIZE )

    pygame.display.flip()
    clock.tick(30)


pygame.quit()
