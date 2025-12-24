import pygame

def load_assets():
    pygame.mixer.init()
    try:
        start_sound = pygame.mixer.Sound("start.wav")
    except:
        start_sound = None
        print("assets/start.wav not found")

    try:
        hit_sound = pygame.mixer.Sound("hit.wav")
    except:
        hit_sound = None
        # don't spam console for missing optional sound

    fonts = {
        "title": pygame.font.SysFont("Arial", 80, bold=True),
        "button": pygame.font.SysFont("Arial", 36, bold=True),
        "game": pygame.font.SysFont("Arial", 24, bold=True),
        "small": pygame.font.SysFont("Arial", 18, bold=True),
    }

    # Robustly look for a player image in several likely locations.
    import os
    player_img = None
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    candidates = [
        os.path.join(base_dir, "assets", ".png"),
        os.path.join(base_dir, "assets", "player.png"),
        os.path.join(base_dir, ".png"),
        os.path.join(base_dir, ".png"),
        os.path.join(base_dir, "player.png"),
        os.path.join(os.path.dirname(__file__), ".png"),
        os.path.join(os.path.dirname(__file__), "player.png"),
        ".png",
        ".png",
    ]
    for candidate in candidates:
        try:
            player_img = pygame.image.load(candidate).convert_alpha()
            fonts["player_img"] = player_img
            print(f"assets: loaded player sprite from {candidate}")
            break
        except Exception:
            player_img = None
    if not player_img:
        fonts["player_img"] = None

    slash_frames = []
    # try numbered frames 1..8 by default
    for i in range(1, 9):
        try:
            f = pygame.image.load(f"assets/slash_{i}.png").convert_alpha()
            slash_frames.append(f)
        except Exception:
            pass
    fonts["slash_frames"] = slash_frames

    # Wire slash frames into the slash module if available (optional)
    try:
        import game.slash as slash_mod
        slash_mod.SLASH_FRAMES = slash_frames
    except Exception:
        # if slash module not importable at load time, ignore
        pass

    return start_sound, hit_sound, fonts
