import pygame

pygame.init()

WIDTH, HEIGHT = 400, 300

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Binary Demo 1")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 48)

led_on = False

led_center = (200, 100)
led_radius = 40
button_0_rect = pygame.Rect(100, 200, 60, 60)
button_1_rect = pygame.Rect(240, 200, 60, 60)

OFF_COLOR = (60, 60, 60)
ON_COLOR = (255,40, 40)
BG_COLOR = (20, 20, 20)
BUTTON_COLOR = (80, 80, 80)
TEXT_COLOR = (230, 230, 230)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if button_1_rect.collidepoint(event.pos):
                led_on = True
            elif button_0_rect.collidepoint(event.pos):
                led_on = False

    screen.fill(BG_COLOR)

    pygame.draw.circle(screen, ON_COLOR if led_on else OFF_COLOR, led_center, led_radius)

    pygame.draw.rect(screen, BUTTON_COLOR, button_0_rect)
    pygame.draw.rect(screen, BUTTON_COLOR, button_1_rect)
    screen.blit(font.render("0", True, TEXT_COLOR), font.render("0", True, TEXT_COLOR).get_rect(center=button_0_rect.center))
    screen.blit(font.render("1", True, TEXT_COLOR), font.render("1", True, TEXT_COLOR).get_rect(center=button_1_rect.center))

    state_text = font.render(f"state: {1 if led_on else 0}", True, TEXT_COLOR)
    screen.blit(state_text, (WIDTH // 2 - state_text.get_width() // 2, 20))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()