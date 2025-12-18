import pygame
import random 

pygame.init()

width, height = 800, 600
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("the knight")


bg_color = (30, 150, 50)
player_color = (200, 50, 50)
enemy_color = (14, 135, 204)

player_x = width // 2
player_y = height // 2
player_size = 40
player_speed = 2
attackr = 60
attack = False


ENEMY = 6
ENEMY_SIZE = 15
ENEMY_SPEED = 0.5
enemies = []
wave = 1

enemies = spawn_enemies(ENEMY)

    direction = random.choice([-1,1])
    mtime = random.randint(20, 60)
    wtime = random.randint(30, 70)

    

running = True
clock = pygame.time.Clock()

def spawn_enemies(jumlah):
    enemies = []
    for i in range(jumlah):
        x = random.randint(0, width - ENEMY_SIZE)
        y = random.randint(0, height - ENEMY_SIZE)
        enemies.append({
            'x': x,
            'y': y,
            'hp': 3 + wave   # musuh makin kuat
        })
    return enemies


while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_l:
                    attack = True   
            if len(enemies) == 0:
                wave += 1
                enemies = spawn_enemies(ENEMY + wave)
    
    keys = pygame.key.get_pressed()

    if player_x < 0:
        player_x = 0
    if player_x > width - player_size:
        player_x = width - player_size
    if player_y < 0:
        player_y = 0
    if player_y > height - player_size:
        player_y = height - player_size
    
    if attack:
    for enemy in enemies[:]:
        dx = enemy['x'] - player_x
        dy = enemy['y'] - player_y
        distance = (dx*dx + dy*dy) ** 0.5

        if distance <= attackr:
            enemy['hp'] -= 1

        if enemy['hp'] <= 0:
            enemies.remove(enemy)

    attack = False
            
    
    
    if keys[pygame.K_a]:
        player_x -= player_speed
    if keys[pygame.K_d]:
        player_x += player_speed
    if keys[pygame.K_w]:
        player_y -= player_speed
    if keys[pygame.K_s]:
        player_y += player_speed
    
        


    screen.fill(bg_color)
    pygame.draw.rect(screen, player_color, (player_x, player_y, player_size, player_size))

    

    for ENEMY in enemies:
            pygame.draw.circle(screen, enemy_color, (int(ENEMY['x']), int(ENEMY['y'])), ENEMY_SIZE)





    pygame.display.flip()
    clock.tick(30)


pygame.quit()



 







