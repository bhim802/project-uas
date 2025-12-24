import random
from config import WIDTH, HEIGHT

def spawn_enemies(wave, jumlah):
    enemies = []
    is_boss_wave = wave == 10

    if is_boss_wave:
        enemies.append({
            "x": WIDTH // 2,
            "y": 100,
            "vx": 2.5,
            "vy": 1.5,
            "hp": 50,
            "max_hp": 50,
            "size": 40,
            "color": (255, 255, 0),
            "is_boss": True
        })
    else:
        color = (
            random.randint(50,255),
            random.randint(50,255),
            random.randint(50,255)
        )
        for _ in range(jumlah):
            enemies.append({
                "x": random.randint(50, WIDTH-50),
                "y": random.randint(50, HEIGHT-50),
                "vx": random.uniform(-1.5, 1.5),
                "vy": random.uniform(-1.5, 1.5),
                # base enemies have 3 HP (require 3 hits)
                "hp": 3,
                "max_hp": 3,
                "size": 15,
                "color": color,
                "is_boss": False
            })
    return enemies, is_boss_wave
