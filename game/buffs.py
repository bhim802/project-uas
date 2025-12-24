import random
import pygame
import math

def drop_buff(buffs, x, y):
    if random.random() < 0.25:
        buff = random.choice([
            {"type": "DAMAGE", "color": (255,50,50)},
            {"type": "RANGE", "color": (50,50,255)},
            {"type": "SHIELD", "color": (255,215,0)}
        ])
        buffs.append({
            "x": x,
            "y": y,
            "type": buff["type"],
            "color": buff["color"],
            "expiry": pygame.time.get_ticks() + 8000
        })

def update_buffs(player_center, buffs_on_ground, active_buffs, current_time, player_size):
    for b in buffs_on_ground[:]:
        if current_time > b["expiry"]:
            buffs_on_ground.remove(b)
        elif math.hypot(b["x"] - player_center[0], b["y"] - player_center[1]) < player_size:
            active_buffs[b["type"]] = current_time + 15000
            buffs_on_ground.remove(b)

    return {k:v for k,v in active_buffs.items() if v > current_time}
