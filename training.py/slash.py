
"""
Simple, beginner-friendly slash helpers (rect-based).
Versi ini sengaja berisi beberapa TODO agar kamu bisa mengerjakannya sendiri.

- TODO: ganti `should_hit` dengan versi jarak+sudut (arc) untuk efek busur
- TODO: ubah `draw_slashes` agar gambar fade sesuai umur
- TODO: tambahkan cooldown supaya tidak bisa spam
"""

import pygame
from typing import List


def create_slash_rect(player_center, facing, attack_range=80, thickness=20, lifespan=6, damage=1):
    """Buat slash sederhana sebagai sebuah Rect.

    Kembalian: {'rect': Rect, 'age': 0, 'lifespan': int, 'damage': int}
    Kamu boleh ubah struktur ini sesuai kebutuhan.
    """
    px, py = player_center
    # arah: (1,0)=kanan, (-1,0)=kiri, (0,-1)=atas, (0,1)=bawah
    if facing == (1, 0) or facing == [1, 0]:
        rect = pygame.Rect(px, py - thickness//2, attack_range, thickness)
    elif facing == (-1, 0) or facing == [-1, 0]:
        rect = pygame.Rect(px - attack_range, py - thickness//2, attack_range, thickness)
    elif facing == (0, -1) or facing == [0, -1]:
        rect = pygame.Rect(px - thickness//2, py - attack_range, thickness, attack_range)
    else:
        rect = pygame.Rect(px - thickness//2, py, thickness, attack_range)

    return {'rect': rect, 'age': 0, 'lifespan': lifespan, 'damage': damage}


def should_hit(slash: dict, enemy: dict) -> bool:
    """Tentukan apakah `enemy` kena oleh `slash`.

    Saat ini fungsi default menggunakan collidepoint (sederhana).
    Silakan ubah ke pendekatan jarak+sudut sebagai latihan.
    """
    # Versi sederhana (boleh dikosongkan jika mau untuk latihan):
    rx = slash['rect']
    return rx.collidepoint(int(enemy['x']), int(enemy['y']))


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


def draw_slashes(surface, slashes: List[dict], color=(255, 200, 100)):
    """Gambar setiap slash.

    TODO: ubah agar fading berdasarkan sl['age'] atau gambar outline.
    Contoh (opsional): buat Surface dengan SRCALPHA lalu ubah alpha.
    """
    for sl in slashes:
        pygame.draw.rect(surface, color, sl['rect'])


# TODO: latihan untukmu — implementasikan fungsi ini untuk mengganti
#      `should_hit` default di atas. Jangan lupa normalisasi sudut.
# def should_hit_angle(slash, enemy, radius=80, arc_deg=90):
#     # EXERCISE: hitung dx, dy, jarak. jika jarak > radius -> False
#     #           hitung sudut ke enemy dan bandingkan dengan arah slash
#     #           return True jika dalam arc
#     pass

