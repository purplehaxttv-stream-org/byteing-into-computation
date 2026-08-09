import pygame

pygame.init()

WIDTH, HEIGHT = 500, 350

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Binary Demo 2 - Place Value Chart")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 40)
label_font = pygame.font.SysFont(None, 32)

place_values = [8, 4, 2, 1]
bits = [False, False, False, False]

led_radius = 35
spacing = 110
start_x = 90
led_y = 140

led_centers = [(start_x + i * spacing, led_y) for i in range(4)]
led_rects = [pygame.Rect(cx - led_radius, cy - led_radius, led_radius * 2, led_radius * 2) for cx, cy in led_centers]

OFF_COLOR = (60, 60, 60)
ON_COLOR = (255, 40, 40)
BG_COLOR = (20, 20, 20)
TEXT_COLOR = (230, 230, 230)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            for i, rect in enumerate(led_rects):
                if rect.collidepoint(event.pos):
                    bits[i] = not bits[i]

    screen.fill(BG_COLOR)

    for i, (cx, cy) in enumerate(led_centers):
        pygame.draw.circle(screen, ON_COLOR if bits[i] else OFF_COLOR, (cx, cy), led_radius)
        label = label_font.render(str(place_values[i]), True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=(cx, cy - led_radius - 20)))

    decimal = sum(pv for pv, on in zip(place_values, bits) if on)
    binary_str = "".join("1" if on else "0" for on in bits)
    hex_str = f"{decimal:X}"

    lines = [f"binary: {binary_str}", f"decimal: {decimal}", f"hex: 0x{hex_str}"]
    for i, line in enumerate(lines):
        text = font.render(line, True, TEXT_COLOR)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 230 + i * 40))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
