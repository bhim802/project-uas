import pygame
import math

slashes = []
# duration for slashes (ms) 
SLASH_DURATION = 200
SLASH_ARC_DEG = 90

SLASH_LENGTH_MULT = 1.25

# optional frames list that can be populated by assets.load_assets
SLASH_FRAMES = []

def create_slash(center, radius, angle=0.0, arc_deg=SLASH_ARC_DEG, swing_dir=1):
    """Create a slash that will sweep from angle_start -> angle_end.
    swing_dir: 1 means start from (angle - arc/2) and sweep to (angle + arc/2).
    -1 means sweep the other way (start from angle + arc/2 and sweep to angle - arc/2).
    """
    arc_rad = math.radians(arc_deg)
    if swing_dir >= 0:
        angle_start = angle - arc_rad / 2
        angle_end = angle + arc_rad / 2
    else:
        angle_start = angle + arc_rad / 2
        angle_end = angle - arc_rad / 2

 
    drawn_radius = radius * SLASH_LENGTH_MULT

    slashes.append({
        "center": center,
        "radius": drawn_radius,
        "angle_start": angle_start,
        "angle_end": angle_end,
        "arc_deg": arc_deg,
        "start": pygame.time.get_ticks(),
        "duration": SLASH_DURATION
    })

def update_slash(now):
    global slashes
    slashes = [s for s in slashes if now - s["start"] < s["duration"]]

def draw_slash(screen, now):
    """Draw slashes by drawing the swept portion from angle_start up to the
    current sweep angle, so the slash animates smoothly across its arc.

    If `SLASH_FRAMES` contains surfaces, use them as an animated sprite
    (frame chosen by frac); otherwise fall back to line drawing.
    """
    for s in slashes:
        elapsed = now - s["start"]
        frac = max(0.0, min(1.0, elapsed / s["duration"]))
        alpha = int(255 * (1.0 - frac))

        angle_start = s["angle_start"]
        angle_end = s["angle_end"]
        current_angle = angle_start + (angle_end - angle_start) * frac

        # Sprite-based slash if frames are available
        if SLASH_FRAMES:
            frames = SLASH_FRAMES
            idx = min(len(frames) - 1, int(frac * len(frames)))
            surf = frames[idx]
            angle_deg = -math.degrees(current_angle)
            rot = pygame.transform.rotate(surf, angle_deg)
            rect = rot.get_rect(center=(int(s["center"][0]), int(s["center"][1])))
            if alpha < 255:
                tmp = rot.copy()
                tmp.fill((255,255,255,alpha), special_flags=pygame.BLEND_RGBA_MULT)
                screen.blit(tmp, rect.topleft)
            else:
                screen.blit(rot, rect.topleft)
            continue

        # fallback: sample points from angle_start up to current_angle
        total_steps = max(6, int(s.get("arc_deg", SLASH_ARC_DEG) / 4))
        steps = max(2, int(total_steps * frac))
        points = []
        if steps > 1:
            for i in range(steps + 1):
                t = i / steps
                a = angle_start + (current_angle - angle_start) * t
                px = int(s["center"][0] + math.cos(a) * s["radius"])
                py = int(s["center"][1] + math.sin(a) * s["radius"])
                points.append((px, py))

            minx = min(p[0] for p in points)
            miny = min(p[1] for p in points)
            maxx = max(p[0] for p in points)
            maxy = max(p[1] for p in points)
            pad = 8
            w = maxx - minx + pad * 2
            h = maxy - miny + pad * 2
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            rel_points = [(p[0] - minx + pad, p[1] - miny + pad) for p in points]

            color = (255, 255, 255, alpha)  # white with fade 
            if len(rel_points) > 1:
                pygame.draw.lines(surf, color, False, rel_points, 6)
                screen.blit(surf, (minx - pad, miny - pad))

def should_hit(center, angle, radius, enemy, arc_deg=SLASH_ARC_DEG):
   
    dx = enemy["x"] - center[0]
    dy = enemy["y"] - center[1]
    dist = math.hypot(dx, dy)
    if dist > radius + enemy.get("size", 0):
        return False

    angle_to_enemy = math.atan2(dy, dx)
    
    # normalize difference to [-pi, pi]
    diff = (angle_to_enemy - angle + math.pi) % (2 * math.pi) - math.pi
    
    tolerance_deg = 6
    return abs(diff) <= math.radians(arc_deg) / 2 + math.radians(tolerance_deg)
