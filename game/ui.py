import pygame

def draw_lobby(screen, fonts, width, height):
    screen.fill((20,20,40))
    title = fonts["title"].render("THE KNIGHT", True, (255,215,0))
    screen.blit(title, title.get_rect(center=(width//2, height//4)))

    start = pygame.Rect(width//2-100, height//2-50, 200, 60)
    quit_ = pygame.Rect(width//2-100, height//2+50, 200, 60)

    pygame.draw.rect(screen, (50,200,50), start, border_radius=10)
    pygame.draw.rect(screen, (200,50,50), quit_, border_radius=10)

    screen.blit(fonts["button"].render("START", True, (255,255,255)), start.center)
    screen.blit(fonts["button"].render("QUIT", True, (255,255,255)), quit_.center)

    return start, quit_
