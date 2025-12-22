
"""
Simple, beginner-friendly slash helpers (rect-based).
Versi ini sengaja berisi beberapa TODO agar kamu bisa mengerjakannya sendiri.

- TODO: ganti `should_hit` dengan versi jarak+sudut (arc) untuk efek busur
- TODO: ubah `draw_slashes` agar gambar fade sesuai umur
- TODO: tambahkan cooldown supaya tidak bisa spam
"""

import pygame
import math
from typing import List


def create_slash_rect(player_center, facing, attack_range=80, thickness=20, lifespan=6, damage=1):
    cx, cy = player_center
    half_t = thickness // 2

    if facing == (1, 0):  # kanan
        rect = pygame.Rect(
            cx,
            cy - half_t,
            attack_range,
            thickness
        )

    elif facing == (-1, 0):  # kiri
        rect = pygame.Rect(
            cx - attack_range,
            cy - half_t,
            attack_range,
            thickness
        )

    elif facing == (0, -1):  # atas
        rect = pygame.Rect(
            cx - half_t,
            cy - attack_range,
            thickness,
            attack_range
        )

    else:  # bawah
        rect = pygame.Rect(
            cx - half_t,
            cy,
            thickness,
            attack_range
        )

    return {
        'rect': rect,
        'age': 0,
        'lifespan': lifespan,
        'damage': damage
    }



def should_hit(slash, enemy, radius=80): 
   
    px, py = slash['rect'].center
    dx = enemy['x'] - px
    dy = enemy ['y'] - py

    distance = math.hypot(dx, dy)

    if distance > radius:
        return False
    
    return True


def update_slashes(slashes: List[dict], enemies: List[dict]):
    """Update umur slash dan terapkan damage.

    TODO: kamu bisa menambahkan cooldown, efek knockback, atau efek partikel.
    """
    for sl in slashes[:]:
        sl['age'] += 1
        for e in enemies[:]:
            if should_hit(sl, e):
                # Terapkan damage sederhana
                e['hp'] -= sl['damage']
                # TODO: jika ingin, kosongkan baris ini dan biarkan pemain
                #       yang menghapus musuh saat hp <= 0 sebagai latihan
                if e['hp'] <= 0:
                    enemies.remove(e)
        if sl['age'] >= sl['lifespan']:
            slashes.remove(sl)


def draw_slashes(surface, slashes, color=(255, 200, 100)):
    
    for sl in slashes:
        
        
        alpha = int(255 * (1 - sl['age'] / sl['lifespan'] ))
        alpha = max(0, min(255, alpha))

        slash_surf = pygame.Surface(sl['rect'].size, pygame.SRCALPHA)
        slash_surf.fill((*color, alpha))

        surface.blit(slash_surf, sl['rect'].topleft)


# TODO: latihan untukmu — implementasikan fungsi ini untuk mengganti
#      `should_hit` default di atas. Jangan lupa normalisasi sudut.
# def should_hit_angle(slash, enemy, radius=80, arc_deg=90):
#     # EXERCISE: hitung dx, dy, jarak. jika jarak > radius -> False
#     #           hitung sudut ke enemy dan bandingkan dengan arah slash
#     #           return True jika dalam arc
#     pass

