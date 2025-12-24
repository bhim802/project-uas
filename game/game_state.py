from player import create_player
from enemy import spawn_enemies

def reset_game(width, height, start_sound):
    if start_sound:
        start_sound.play()

    player = create_player(width, height)
    wave = 1
    score = 0
    buffs_on_ground = []
    active_buffs = {}
    enemies, is_boss_wave = spawn_enemies(wave, 5)

    return player, enemies, buffs_on_ground, active_buffs, wave, score, is_boss_wave
