import pygame
import math
from config import PLAYER_SIZE, PLAYER_SPEED, PLAYER_HP

def create_player(width, height):
    return {
        "pos": [width // 2, height // 2],
        "hp": PLAYER_HP,
        "size": PLAYER_SIZE,
        "speed": PLAYER_SPEED,
        "angle": 0.0,
        "last_hit": 0,
        "last_attack": 0
    }

def move_player(player, keys, width, height):
    dx = dy = 0

    if keys[pygame.K_a]:
        dx -= 1
    if keys[pygame.K_d]:
        dx += 1
    if keys[pygame.K_w]:
        dy -= 1
    if keys[pygame.K_s]:
        dy += 1

    # update angle 
    if dx != 0 or dy != 0:
        player["angle"] = math.atan2(dy, dx)

    player["pos"][0] = max(0, min(width - player["size"], player["pos"][0] + dx * player["speed"]))
    player["pos"][1] = max(0, min(height - player["size"], player["pos"][1] + dy * player["speed"]))

def player_center(player):
    return (
        int(player["pos"][0] + player["size"] // 2),
        int(player["pos"][1] + player["size"] // 2),
    )

