import pygame, sys, math

from config import *
from assets import load_assets
from ui import draw_lobby
from game_state import reset_game
from player import move_player, player_center
from enemy import spawn_enemies
from buffs import drop_buff, update_buffs
from slash import create_slash, update_slash, draw_slash, should_hit


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("The Knight Adventure - Buff Edition")
clock = pygame.time.Clock()

start_sound, hit_sound, fonts = load_assets()
state = "LOBBY"

# ================= GAME VARIABLES =================
player = None
enemies = []
buffs_on_ground = []
active_buffs = {}
wave = 1
score = 0
is_boss_wave = False
last_hit_time = 0

# hit particles
hit_sparks = []

def spawn_hit_spark(x, y, now, duration=300, max_radius=18):
    hit_sparks.append({
        "x": x,
        "y": y,
        "start": now,
        "duration": duration,
        "max_radius": max_radius
    })

def update_hit_sparks(now):
    global hit_sparks
    hit_sparks = [h for h in hit_sparks if now - h["start"] < h["duration"]]

def draw_hit_sparks(screen, now):
    for h in hit_sparks:
        elapsed = now - h["start"]
        frac = max(0.0, min(1.0, elapsed / h["duration"]))
        alpha = int(255 * (1.0 - frac))
        radius = int(h["max_radius"] * frac)

        size = radius * 2 + 4
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        color = (255, 255, 200, alpha)
        pygame.draw.circle(surf, color, (size // 2, size // 2), max(1, radius))
        screen.blit(surf, (h["x"] - size // 2, h["y"] - size // 2))

# ================= MAIN LOOP =================
while True:
    current_time = pygame.time.get_ticks()

    # ================= LOBBY =================
    if state == "LOBBY":
        start_btn, quit_btn = draw_lobby(screen, fonts, WIDTH, HEIGHT)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_btn.collidepoint(event.pos):
                    player, enemies, buffs_on_ground, active_buffs, wave, score, is_boss_wave = reset_game(
                        WIDTH, HEIGHT, start_sound
                    )
                    # if a player sprite is loaded, scale it down to PLAYER_SIZE and recenter the player
                    player_img = fonts.get("player_img")
                    if player_img:
                        # create a scaled (cached) version at PLAYER_SIZE
                        scaled = pygame.transform.smoothscale(player_img, (PLAYER_SIZE, PLAYER_SIZE))
                        fonts["player_img_scaled"] = scaled
                        player["size"] = PLAYER_SIZE
                        player["pos"] = [WIDTH // 2 - player["size"] // 2, HEIGHT // 2 - player["size"] // 2]

                    state = "GAME"

                if quit_btn.collidepoint(event.pos):
                    pygame.quit(); sys.exit()

    # ================= GAME =================
    elif state == "GAME":
        # ---------- EVENT ----------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    state = "LOBBY"

                # ATTACK
                if event.key == pygame.K_l:
                    #  attack cooldown
                    if current_time - player.get("last_attack", 0) < ATTACK_COOLDOWN:
                        # on cooldown
                        continue

                    player["last_attack"] = current_time
                    p_center = player_center(player)
                    atk_range = NORMAL_ATTACK_RANGE

                    
                    k = pygame.key.get_pressed()
                    dx = (1 if k[pygame.K_d] else 0) - (1 if k[pygame.K_a] else 0)
                    dy = (1 if k[pygame.K_s] else 0) - (1 if k[pygame.K_w] else 0)
                    if dx != 0 or dy != 0:
                        ang = math.atan2(dy, dx)
                    else:
                        ang = player.get("angle", 0.0)

                    # a swing 
                    swing_dir = player.get("last_swing_dir", 1)
                    create_slash(p_center, atk_range, ang, arc_deg=90, swing_dir=swing_dir)
                    player["last_swing_dir"] = -swing_dir

                    for enemy in enemies[:]:
                        if should_hit(p_center, ang, atk_range, enemy, arc_deg=90):
                            enemy["hp"] -= 1

                            # spawn hit spark and play sound
                            spawn_hit_spark(enemy["x"], enemy["y"], current_time)
                            try:
                                if hit_sound:
                                    hit_sound.play()
                            except Exception:
                                pass

                            if enemy["hp"] <= 0:
                                drop_buff(buffs_on_ground, enemy["x"], enemy["y"])
                                enemies.remove(enemy)
                                score += 10

        # ---------- UPDATE ----------
        keys = pygame.key.get_pressed()
        move_player(player, keys, WIDTH, HEIGHT)

        # Enemy movement
        for enemy in enemies:
            enemy["x"] += enemy["vx"]
            enemy["y"] += enemy["vy"]

            if enemy["x"] <= enemy["size"] or enemy["x"] >= WIDTH - enemy["size"]:
                enemy["vx"] *= -1
            if enemy["y"] <= enemy["size"] or enemy["y"] >= HEIGHT - enemy["size"]:
                enemy["vy"] *= -1

        # Buff update
        active_buffs = update_buffs(
            player_center(player),
            buffs_on_ground,
            active_buffs,
            current_time,
            player["size"]
        )

        # Next wave
        if not enemies:
            wave += 1
            enemies, is_boss_wave = spawn_enemies(wave, 5 + wave)

        # ---------- DRAW ----------
        screen.fill((30, 30, 30))


        # Update slash 
        update_slash(current_time)
        update_hit_sparks(current_time)

        # Player (sprite if provided)
        player_img = fonts.get("player_img_scale") or fonts.get("player_im")
        pcx, pcy = player_center(player)
        if player_img:
            rotated = pygame.transform.rotate(player_img, -math.degrees(player["angle"]))
            rect = rotated.get_rect(center=(int(pcx), int(pcy)))
            screen.blit(rotated, rect.topleft)
        else:
            pygame.draw.rect(
                screen, (200, 50, 50),
                (*player["pos"], PLAYER_SIZE, PLAYER_SIZE)
            )

        # draw slashes 
        draw_slash(screen, current_time)
        draw_hit_sparks(screen, current_time)

        # Enemies
        for enemy in enemies:
            pygame.draw.circle(
                screen,
                enemy["color"],
                (int(enemy["x"]), int(enemy["y"])),
                enemy["size"]
            )

        # Buffs
        for b in buffs_on_ground:
            pygame.draw.circle(screen, b["color"], (int(b["x"]), int(b["y"])), 12)

        # UI
        screen.blit(fonts["game"].render(f"WAVE: {wave}", True, (255,255,255)), (20,20))
        screen.blit(fonts["game"].render(f"SCORE: {score}", True, (255,215,0)), (20,50))

    pygame.display.flip()
    clock.tick(FPS)
