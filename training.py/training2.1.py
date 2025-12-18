import pygame
import random

pygame.init()


WIDTH, HEIGHT = 800, 600
PLAYER_SIZE = 40
PLAYER_SPEED = 2
ATTACK_RADIUS = 60

ENEMY_COUNT = 6
ENEMY_SIZE = 15

BG_COLOR = (30, 150, 50)
PLAYER_COLOR = (200, 50, 50)
ENEMY_COLOR = (14, 135, 204)


screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("The Knight")
clock = pygame.time.Clock()

player_x = WIDTH // 2
player_y = HEIGHT // 2
attack = False



def spawn_enemies(count):
    enemies = []
    for _ in range(count):
        x = random.randint(0, WIDTH - ENEMY_SIZE)
        y = random.randint(0, HEIGHT - ENEMY_SIZE)
        enemies.append({
            'x': x,
            'y': y,
            'hp': 3
        })
    return enemies


def handle_input(player_x, player_y):
    keys = pygame.key.get_pressed()

    if keys[pygame.K_a]:
        player_x -= PLAYER_SPEED
    if keys[pygame.K_d]:
        player_x += PLAYER_SPEED
    if keys[pygame.K_w]:
        player_y -= PLAYER_SPEED
    if keys[pygame.K_s]:
        player_y += PLAYER_SPEED

    # batas layar
    player_x = max(0, min(WIDTH - PLAYER_SIZE, player_x))
    player_y = max(0, min(HEIGHT - PLAYER_SIZE, player_y))

    return player_x, player_y


def attack_enemy(player_x, player_y, enemies):
    for enemy in enemies[:]:
        dx = enemy['x'] - player_x
        dy = enemy['y'] - player_y
        distance = (dx*dx + dy*dy) ** 0.5

        if distance <= ATTACK_RADIUS:
            enemy['hp'] -= 1

        if enemy['hp'] <= 0:
            enemies.remove(enemy)


def draw(screen, player_x, player_y, enemies):
    screen.fill(BG_COLOR)

    pygame.draw.rect(
        screen,
        PLAYER_COLOR,
        (player_x, player_y, PLAYER_SIZE, PLAYER_SIZE)
    )

    for enemy in enemies:
        pygame.draw.circle(
            screen,
            ENEMY_COLOR,
            (int(enemy['x']), int(enemy['y'])),
            ENEMY_SIZE
        )

    pygame.display.flip()


# ================== MAIN LOOP ==================

enemies = spawn_enemies(ENEMY_COUNT)
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_l:
                attack = True

    player_x, player_y = handle_input(player_x, player_y)

    if attack:
        attack_enemy(player_x, player_y, enemies)
        attack = False

    draw(screen, player_x, player_y, enemies)
    clock.tick(60)

pygame.quit()