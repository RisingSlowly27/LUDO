import pygame, sys
pygame.init()
WIDTH = 600          # <-- set to the same WIDTH your game uses
screen = pygame.display.set_mode((WIDTH, WIDTH))
board = pygame.image.load("LUDO/assets/LUDO.jpg")
board = pygame.transform.scale(board, (WIDTH, WIDTH))
font = pygame.font.SysFont(None, 24)

print("Click squares in the order you want. Press ESC or close window to finish.")

coords = []
running = True
while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            running = False
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            x,y = e.pos
            print(len(coords), (x,y))
            coords.append((x,y))

    screen.blit(board, (0,0))
    # show pointer and number of captured coords
    if coords:
        msg = font.render(f"Captured: {len(coords)} (ESC to finish)", True, (0,0,0))
    else:
        msg = font.render("Click squares in order (ESC to finish)", True, (0,0,0))
    screen.blit(msg, (10, WIDTH - 30))
    pygame.display.flip()

print("\nFinal list (copy this):")
print(coords)
pygame.quit()
sys.exit()
