import pygame
import math
import random
import sys

# --- 1. SETUP DASAR ---
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("The Knight Adventure - Slash Edition")
clock = pygame.time.Clock()

# Font
font_title = pygame.font.SysFont("Arial", 80, bold=True)
font_button = pygame.font.SysFont("Arial", 36, bold=True)
font_game = pygame.font.SysFont("Arial", 24, bold=True)
font_small = pygame.font.SysFont("Arial", 18, bold=True)

# --- 2. KONFIGURASI GAME ---
player_pos = [WIDTH // 2, HEIGHT // 2]
player_size = 40
player_speed = 6
player_hp = 100 
normal_attack_range = 80  
boss_attack_range = 120    
wave = 1
score = 0
enemies = []
is_boss_wave = False

# Variabel Efek & Buff
buffs_on_ground = [] 
active_buffs = {} 
slashes = [] # Untuk menyimpan data animasi tebasan
hit_sparks = [] # Untuk efek partikel saat kena musuh

# Variabel i-Frames dan Mekanik
last_hit_time = 0
invincibility_duration = 1000 
last_attack_time = 0
attack_cooldown = 300 # ms
last_swing_dir = 1 # 1 untuk kanan, -1 untuk kiri (animasi bolak-balik)

def reset_game():
    global player_pos, wave, enemies, score, player_hp, is_boss_wave, last_hit_time, buffs_on_ground, active_buffs, slashes, hit_sparks
    player_pos = [WIDTH // 2, HEIGHT // 2]
    wave = 1
    score = 0
    player_hp = 100 
    is_boss_wave = False
    last_hit_time = 0
    buffs_on_ground = []
    active_buffs = {}
    slashes = []
    hit_sparks = []
    enemies = spawn_enemies(5)

def spawn_enemies(jumlah):
    global is_boss_wave
    list_musuh = []
    if wave == 10:
        is_boss_wave = True
        list_musuh.append({'x': WIDTH // 2, 'y': 100, 'vx': 2.5, 'vy': 1.5, 'hp': 50, 'max_hp': 50, 'color': (255, 255, 0), 'size': 40, 'is_boss': True})
    else:
        is_boss_wave = False
        warna_baru = (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))
        for _ in range(jumlah):
            list_musuh.append({'x': random.randint(50, WIDTH - 50), 'y': random.randint(50, HEIGHT - 50), 'vx': random.uniform(-1.5, 1.5), 'vy': random.uniform(-1.5, 1.5), 'hp': 1 + (wave // 3), 'color': warna_baru, 'size': 15, 'is_boss': False})
    return list_musuh

def drop_buff(x, y):
    if random.random() < 0.25:
        types = [
            {'type': 'DAMAGE', 'color': (255, 50, 50)},
            {'type': 'RANGE', 'color': (50, 50, 255)},
            {'type': 'SHIELD', 'color': (255, 215, 0)}
        ]
        chosen = random.choice(types)
        buffs_on_ground.append({'x': x, 'y': y, 'type': chosen['type'], 'color': chosen['color'], 'expiry': pygame.time.get_ticks() + 8000})

# --- 3. FUNGSI EFEK VISUAL (VERSI PERBAIKAN) ---
def create_slash(pos, radius, angle):
    global last_swing_dir
    now = pygame.time.get_ticks()
    slashes.append({
        'pos': pos, 'range': radius, 'angle': angle, 
        'start_time': now, 'duration': 150, 'dir': last_swing_dir
    })
    last_swing_dir *= -1 

def spawn_hit_spark(x, y, dx=0, dy=0):
    # Jika tidak ada input arah (diam), kita beri arah random sedikit agar tetap terlihat
    if dx == 0 and dy == 0:
        vx, vy = random.uniform(-2, 2), random.uniform(-2, 2)
    else:
        vx, vy = dx * 7, dy * 7 # Angka 7 adalah kekuatan lemparan percikan

    hit_sparks.append({
        'x': x, 'y': y, 
        'vx': vx, 'vy': vy, 
        'start': pygame.time.get_ticks(), 
        'duration': 300, 'max_radius': 12
    })

def draw_visuals(screen, current_time):
    # --- BAGIAN TEBASAN ---
    for s in slashes[:]:
        elapsed = current_time - s['start_time']
        if elapsed > s['duration']:
            slashes.remove(s)
            continue
        
        # Proteksi agar tidak 0 (penyebab crash)
        s_range = max(1, int(s['range']))
        alpha = max(0, min(255, int(255 * (1 - elapsed / s['duration']))))
        
        # Buat surface transparan
        surf = pygame.Surface((s_range * 2, s_range * 2), pygame.SRCALPHA)
        
        arc_rect = pygame.Rect(0, 0, s_range * 2, s_range * 2)
        start_angle = -s['angle'] - math.radians(45)
        end_angle = -s['angle'] + math.radians(45)
        
        # PERBAIKAN: Gunakan 3 angka warna saja (RGB)
        pygame.draw.arc(surf, (255, 255, 255), arc_rect, start_angle, end_angle, 5)
        
        # Set transparansi di sini
        surf.set_alpha(alpha)
        screen.blit(surf, (s['pos'][0] - s_range, s['pos'][1] - s_range))

    # --- BAGIAN PERCIKAN (HIT SPARKS) ---
    for h in hit_sparks[:]:
        elapsed = current_time - h['start']
        if elapsed > h['duration']:
            hit_sparks.remove(h)
            continue
        
        # UPDATE POSISI: Ini yang membuat spark bergerak ke atas/bawah/samping
        h['x'] += h['vx']
        h['y'] += h['vy']
        h['vx'] *= 0.9 # Efek perlambatan (friction)
        h['vy'] *= 0.9

        frac = elapsed / h['duration']
        radius = max(1, int(h['max_radius'] * (1 - frac))) # Mengecil saat hilang
        alpha = max(0, min(255, int(255 * (1 - frac))))
        
        s_spark = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s_spark, (255, 255, 200), (radius, radius), radius, 2)
        s_spark.set_alpha(alpha)
        screen.blit(s_spark, (h['x'] - radius, h['y'] - radius))

# --- 4. FUNGSI SCREEN ---
def draw_lobby():
    screen.fill((20, 20, 40)) 
    title_text = font_title.render("THE KNIGHT", True, (255, 215, 0))
    screen.blit(title_text, title_text.get_rect(center=(WIDTH//2, HEIGHT//4)))
    
    start_rect = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 - 50, 200, 60)
    pygame.draw.rect(screen, (50, 200, 50), start_rect, border_radius=10)
    start_text = font_button.render("START", True, (255, 255, 255))
    screen.blit(start_text, start_text.get_rect(center=start_rect.center))
    
    quit_rect = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 50, 200, 60)
    pygame.draw.rect(screen, (200, 50, 50), quit_rect, border_radius=10)
    quit_text = font_button.render("QUIT", True, (255, 255, 255))
    screen.blit(quit_text, quit_text.get_rect(center=quit_rect.center))
    return start_rect, quit_rect

def run_loading_screen():
    for i in range(101):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        screen.fill((30, 30, 30))
        text = "BOSS INCOMING!" if wave == 10 else f"Preparing Battle... {i}%"
        load_text = font_button.render(text, True, (255, 255, 255))
        screen.blit(load_text, load_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 30)))
        bar_width = 400
        pygame.draw.rect(screen, (100, 100, 100), (WIDTH//2 - bar_width//2, HEIGHT//2 + 20, bar_width, 30))
        pygame.draw.rect(screen, (50, 150, 255), (WIDTH//2 - bar_width//2, HEIGHT//2 + 20, (i/100)*bar_width, 30))
        pygame.display.flip()
        pygame.time.delay(10)

# --- 5. MAIN PROGRAM ---
state = "LOBBY"

while True:
    current_time = pygame.time.get_ticks()
    
    if state == "LOBBY":
        start_btn, quit_btn = draw_lobby()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_btn.collidepoint(event.pos): 
                    run_loading_screen()
                    reset_game() 
                    state = "GAME"
                if quit_btn.collidepoint(event.pos): 
                    pygame.quit(); sys.exit()

    elif state == "GAME":
        dmg_mod = 1.3 if 'DAMAGE' in active_buffs else 1.0
        range_mod = 1.2 if 'RANGE' in active_buffs else 1.0
        has_shield = 'SHIELD' in active_buffs
        current_attack_range = (boss_attack_range if is_boss_wave else normal_attack_range) * range_mod
        
        game_quit_rect = pygame.Rect(WIDTH - 110, 20, 90, 40)
        skip_rect = pygame.Rect(WIDTH - 240, 20, 120, 40)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if game_quit_rect.collidepoint(event.pos): state = "LOBBY"
                if wave < 10 and skip_rect.collidepoint(event.pos):
                    wave = 10; run_loading_screen(); enemies = spawn_enemies(1); player_hp = 100
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_l:
                    if current_time - last_attack_time > attack_cooldown:
                        last_attack_time = current_time
                        p_center = (player_pos[0] + player_size // 2, player_pos[1] + player_size // 2)
                        
                        # Tentukan arah serangan berdasarkan input gerakan
                        keys = pygame.key.get_pressed()
                        dx_input = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
                        dy_input = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
                        atk_angle = math.atan2(dy_input, dx_input) if (dx_input or dy_input) else 0

                        # Buat Efek Visual Slash
                        create_slash(p_center, current_attack_range, atk_angle)

                        # Logika Hit Musuh
                        for enemy in enemies[:]:
                            dx = enemy['x'] - p_center[0]
                            dy = enemy['y'] - p_center[1]
                            dist = math.hypot(dx, dy)
                            
                            if dist <= current_attack_range:
                                enemy['hp'] -= (1 * dmg_mod)
                                spawn_hit_spark(enemy['x'], enemy['y'])
                                
                                if enemy['hp'] <= 0:
                                    score += 100 if enemy.get('is_boss') else 10
                                    drop_buff(enemy['x'], enemy['y'])
                                    if enemy.get('is_boss'): state = "WIN"
                                    enemies.remove(enemy)
                
                if event.key == pygame.K_ESCAPE: state = "LOBBY"

        # Pergerakan Player
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] and player_pos[0] > 0: player_pos[0] -= player_speed
        if keys[pygame.K_d] and player_pos[0] < WIDTH - player_size: player_pos[0] += player_speed
        if keys[pygame.K_w] and player_pos[1] > 0: player_pos[1] -= player_speed
        if keys[pygame.K_s] and player_pos[1] < HEIGHT - player_size: player_pos[1] += player_speed

        player_center_pt = (player_pos[0] + player_size // 2, player_pos[1] + player_size // 2)
        
        # Update Buff
        for b in buffs_on_ground[:]:
            if current_time > b['expiry']: buffs_on_ground.remove(b)
            elif math.hypot(b['x'] - player_center_pt[0], b['y'] - player_center_pt[1]) < player_size:
                active_buffs[b['type']] = current_time + 10000
                buffs_on_ground.remove(b)

        active_buffs = {k: v for k, v in active_buffs.items() if v > current_time}
        is_invincible = (current_time - last_hit_time < invincibility_duration) or has_shield

        # Update Musuh
        for enemy in enemies:
            enemy['x'] += enemy['vx']; enemy['y'] += enemy['vy']
            if enemy['x'] <= enemy['size'] or enemy['x'] >= WIDTH - enemy['size']: enemy['vx'] *= -1
            if enemy['y'] <= enemy['size'] or enemy['y'] >= HEIGHT - enemy['size']: enemy['vy'] *= -1
            
            if not is_invincible:
                if math.hypot(enemy['x'] - player_center_pt[0], enemy['y'] - player_center_pt[1]) < (player_size // 2 + enemy['size']):
                    player_hp -= 15 if enemy.get('is_boss') else 5
                    last_hit_time = current_time
                    if player_hp <= 0: player_hp = 0; state = "GAMEOVER"

        if not enemies and state == "GAME":
            wave += 1; player_hp = 100 
            enemies = spawn_enemies(5 + (wave * 2))

        # --- DRAWING PHASE ---
        screen.fill((30, 30, 30))
        
        # Gambar Buff di tanah
        for b in buffs_on_ground:
            pygame.draw.circle(screen, b['color'], (int(b['x']), int(b['y'])), 12)
            screen.blit(font_small.render("BUFF", True, (255,255,255)), (b['x']-18, b['y']-28))

        # Gambar Karakter
        p_color = (255, 215, 0) if has_shield else (200, 50, 50)
        if not is_invincible or (current_time // 100) % 2 == 0:
            pygame.draw.rect(screen, p_color, (player_pos[0], player_pos[1], player_size, player_size))
        
        # Gambar Musuh
        for enemy in enemies:
            pygame.draw.circle(screen, enemy['color'], (int(enemy['x']), int(enemy['y'])), enemy['size'])
            if enemy.get('is_boss'):
                bw = 400
                pygame.draw.rect(screen, (150,0,0), (WIDTH//2-bw//2, 50, bw, 20))
                pygame.draw.rect(screen, (255,0,0), (WIDTH//2-bw//2, 50, (enemy['hp']/enemy['max_hp'])*bw, 20))

        # GAMBAR EFEK SLASH & HIT SPARKS
        draw_visuals(screen, current_time)

        # UI Element
        screen.blit(font_game.render(f"WAVE: {wave}", True, (255, 255, 255)), (20, 20))
        screen.blit(font_game.render(f"SCORE: {score}", True, (255, 215, 0)), (20, 50))
        pygame.draw.rect(screen, (200, 0, 0), (20, 90, 200, 20))
        if player_hp > 0: pygame.draw.rect(screen, (0, 200, 0), (20, 90, player_hp * 2, 20))
        pygame.draw.rect(screen, (255, 255, 255), (20, 90, 200, 20), 2)

        # UI Timer Buff
        offset_y = HEIGHT - 30
        for b_type, expiry in active_buffs.items():
            sec = (expiry - current_time) // 1000
            lbl = {"DAMAGE": "Dmg Up", "RANGE": "Range Up", "SHIELD": "Shield"}[b_type]
            clr = {"DAMAGE": (255, 50, 50), "RANGE": (100, 100, 255), "SHIELD": (255, 215, 0)}[b_type]
            screen.blit(font_small.render(f"{lbl}: {sec}s", True, clr), (WIDTH - 150, offset_y))
            offset_y -= 25

        # Tombol Quit & Skip
        pygame.draw.rect(screen, (200, 50, 50), game_quit_rect, border_radius=5)
        screen.blit(font_small.render("QUIT", True, (255, 255, 255)), (WIDTH-95, 30))
        if wave < 10:
            pygame.draw.rect(screen, (50, 100, 200), skip_rect, border_radius=5)
            screen.blit(font_small.render("SKIP BOSS", True, (255, 255, 255)), (WIDTH-225, 30))

    elif state == "WIN":
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((20, 40, 20)) # Warna hijau gelap transparan
        screen.blit(overlay, (0,0))
        
        win_text = font_title.render("YOU WIN!", True, (255, 215, 0))
        screen.blit(win_text, win_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 80)))
        
        # Tombol PLAY AGAIN
        play_again_rect = pygame.Rect(WIDTH//2 - 120, HEIGHT//2, 240, 50)
        pygame.draw.rect(screen, (50, 200, 50), play_again_rect, border_radius=10)
        again_txt = font_button.render("PLAY AGAIN", True, (255, 255, 255))
        screen.blit(again_txt, again_txt.get_rect(center=play_again_rect.center))

        # Tombol BACK TO LOBBY
        win_lobby_rect = pygame.Rect(WIDTH//2 - 120, HEIGHT//2 + 70, 240, 50)
        pygame.draw.rect(screen, (70, 70, 70), win_lobby_rect, border_radius=10)
        lob_txt = font_button.render("LOBBY", True, (255, 255, 255))
        screen.blit(lob_txt, lob_txt.get_rect(center=win_lobby_rect.center))

        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                # Klik Play Again
                if play_again_rect.collidepoint(event.pos): 
                    run_loading_screen()
                    reset_game()
                    state = "GAME"
                # Klik Lobby
                if win_lobby_rect.collidepoint(event.pos):
                    state = "LOBBY"

    elif state == "GAMEOVER":
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0,0))
        
        lose_text = font_title.render("GAME OVER", True, (255, 50, 50))
        screen.blit(lose_text, lose_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 80)))
        
        # Tombol RESTART
        restart_rect = pygame.Rect(WIDTH//2 - 110, HEIGHT//2, 220, 50)
        pygame.draw.rect(screen, (50, 180, 50), restart_rect, border_radius=10)
        res_txt = font_button.render("RESTART", True, (255, 255, 255))
        screen.blit(res_txt, res_txt.get_rect(center=restart_rect.center))

        # Tombol BACK TO LOBBY
        back_lobby_rect = pygame.Rect(WIDTH//2 - 110, HEIGHT//2 + 70, 220, 50)
        pygame.draw.rect(screen, (70, 70, 70), back_lobby_rect, border_radius=10)
        lob_txt = font_button.render("LOBBY", True, (255, 255, 255))
        screen.blit(lob_txt, lob_txt.get_rect(center=back_lobby_rect.center))

        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                # Logika Klik Restart
                if restart_rect.collidepoint(event.pos): 
                    run_loading_screen()
                    reset_game()
                    state = "GAME"
                # Logika Klik Lobby
                if back_lobby_rect.collidepoint(event.pos):
                    state = "LOBBY"

    pygame.display.flip()
    clock.tick(60)