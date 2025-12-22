import pygame

def main_menu(screen, clock, width, height, bg_color2):
    font = pygame.font.SysFont(None, 48)
    font_btn = pygame.font.SysFont(None, 32)
    start_rect = pygame.Rect(width//2-100, height//2-20, 200, 50)
    quit_rect  = pygame.Rect(width//2-100, height//2+50, 200, 50)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                     return True
                if event.key == pygame.K_ESCAPE:
                    return False
                


        mx, my = pygame.mouse.get_pos()
        screen.fill(bg_color2)

        title = font.render("THE KNIGHT", True, (255, 255, 255))
        screen.blit(title, (width//2 - title.get_width()//2, 100))

        for rect, text in [(start_rect, "Start"), (quit_rect, "Quit")]:
            color = (200,200,200) if rect.collidepoint((mx,my)) else (100,100,100)
            pygame.draw.rect(screen, color, rect)
            txt = font_btn.render(text, True, (0,0,0))
            screen.blit(txt, (rect.centerx - txt.get_width()//2, rect.centery - txt.get_height()//2))



            

        pygame.display.flip()
        clock.tick(30)

    
