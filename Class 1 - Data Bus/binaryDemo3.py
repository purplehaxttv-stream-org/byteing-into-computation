import pygame

pygame.init()

WIDTH, HEIGHT = 700, 540

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Binary Demo 3 - Human Speed vs Computer Speed")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 40)
label_font = pygame.font.SysFont(None, 32)
small_font = pygame.font.SysFont(None, 26)
button_font = pygame.font.SysFont(None, 26)

alphabet = "abcdefghijklmnopqrstuvwxyz"

# real published clock speeds - used to compute real elapsed time, not to drive the on-screen animation speed
# select with number keys 1-7
systems = [
    {"name": "Atari 2600", "year": 1977, "mhz": 1.19},
    {"name": "Apple II", "year": 1977, "mhz": 1.02},
    {"name": "Commodore 64", "year": 1982, "mhz": 1.02},
    {"name": "ZX Spectrum", "year": 1982, "mhz": 3.5},
    {"name": "NES", "year": 1985, "mhz": 1.79},
    {"name": "Sega Master System", "year": 1985, "mhz": 3.58},
    {"name": "Game Boy", "year": 1989, "mhz": 4.19},
]
KEY_TO_SYSTEM = {
    pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3,
    pygame.K_5: 4, pygame.K_6: 5, pygame.K_7: 6,
}

place_values = [16, 8, 4, 2, 1]
bits = [False] * 5

led_radius = 35
spacing = 100
start_x = 150
led_y = 100

led_centers = [(start_x + i * spacing, led_y) for i in range(5)]
led_rects = [pygame.Rect(cx - led_radius, cy - led_radius, led_radius * 2, led_radius * 2) for cx, cy in led_centers]

human_button = pygame.Rect(140, 370, 200, 50)
computer_button = pygame.Rect(360, 370, 200, 50)

OFF_COLOR = (60, 60, 60)
ON_COLOR = (255, 40, 40)
BG_COLOR = (20, 20, 20)
TEXT_COLOR = (230, 230, 230)
MISS_COLOR = (150, 60, 60)
HUMAN_BUTTON_COLOR = (70, 130, 70)
COMPUTER_BUTTON_COLOR = (60, 90, 150)
BUTTON_TEXT_COLOR = (255, 255, 255)
DETAIL_COLOR = (150, 200, 255)
SELECT_COLOR = (180, 180, 100)

HUMAN_INTERVAL_MS = 150   # actually watchable, human-perceptible pace
FLASH_INTERVAL_MS = 15    # fast flicker for the "computer" run - just for visibility, NOT the real speed

mode = None            # "human" or "computer"
animating = False
current_index = 0
last_tick = 0
interval_ms = HUMAN_INTERVAL_MS
selected_system_idx = 4  # default to NES


def set_bits_from_value(n):
    for i, pv in enumerate(place_values):
        bits[i] = bool(n & pv)


def format_seconds(s):
    if s < 1e-3:
        return f"{s * 1e6:.2f} microseconds"
    if s < 1:
        return f"{s * 1e3:.2f} ms"
    return f"{s:.2f} s"


running = True
while running:
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key in KEY_TO_SYSTEM:
                selected_system_idx = KEY_TO_SYSTEM[event.key]
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if human_button.collidepoint(event.pos):
                mode = "human"
                interval_ms = HUMAN_INTERVAL_MS
                animating = True
                current_index = 0
                set_bits_from_value(current_index)
                last_tick = now
            elif computer_button.collidepoint(event.pos):
                mode = "computer"
                interval_ms = FLASH_INTERVAL_MS
                animating = True
                current_index = 0
                set_bits_from_value(current_index)
                last_tick = now
            elif not animating:
                for i, rect in enumerate(led_rects):
                    if rect.collidepoint(event.pos):
                        bits[i] = not bits[i]

    if animating and now - last_tick >= interval_ms:
        current_index += 1
        last_tick = now
        if current_index >= len(alphabet):
            animating = False
        else:
            set_bits_from_value(current_index)

    screen.fill(BG_COLOR)

    for i, (cx, cy) in enumerate(led_centers):
        pygame.draw.circle(screen, ON_COLOR if bits[i] else OFF_COLOR, (cx, cy), led_radius)
        label = label_font.render(str(place_values[i]), True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=(cx, cy - led_radius - 20)))

    decimal = sum(pv for pv, on in zip(place_values, bits) if on)
    binary_str = "".join("1" if on else "0" for on in bits)
    hex_str = f"{decimal:X}"

    if decimal < len(alphabet):
        letter_line = f"letter: {alphabet[decimal]}"
        letter_color = TEXT_COLOR
    else:
        letter_line = f"letter: (unused - only {len(alphabet)} letters exist)"
        letter_color = MISS_COLOR

    lines = [
        (f"binary: {binary_str}", TEXT_COLOR),
        (f"decimal: {decimal}", TEXT_COLOR),
        (f"hex: 0x{hex_str}", TEXT_COLOR),
        (letter_line, letter_color),
    ]
    for i, (line, color) in enumerate(lines):
        text = font.render(line, True, color)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 170 + i * 36))

    selected_system = systems[selected_system_idx]
    select_line = f"system: {selected_system['name']} ({selected_system['year']}) @ {selected_system['mhz']} MHz  -  press 1-7 to change"
    select_text = small_font.render(select_line, True, SELECT_COLOR)
    screen.blit(select_text, (WIDTH // 2 - select_text.get_width() // 2, 335))

    pygame.draw.rect(screen, HUMAN_BUTTON_COLOR, human_button, border_radius=8)
    screen.blit(button_font.render("HUMAN SPEED", True, BUTTON_TEXT_COLOR),
                button_font.render("HUMAN SPEED", True, BUTTON_TEXT_COLOR).get_rect(center=human_button.center))

    pygame.draw.rect(screen, COMPUTER_BUTTON_COLOR, computer_button, border_radius=8)
    screen.blit(button_font.render("COMPUTER SPEED", True, BUTTON_TEXT_COLOR),
                button_font.render("COMPUTER SPEED", True, BUTTON_TEXT_COLOR).get_rect(center=computer_button.center))

    if mode == "human":
        if animating:
            status = f"reading letter {current_index + 1}/{len(alphabet)} - one every {HUMAN_INTERVAL_MS}ms"
        else:
            total = len(alphabet) * HUMAN_INTERVAL_MS / 1000
            status = f"done - all 26 letters in {total:.2f}s - about as fast as a human can consciously track"
        detail = ""
    elif mode == "computer":
        real_time = len(alphabet) / (selected_system["mhz"] * 1_000_000)
        if animating:
            status = f"{selected_system['name']} reading letter {current_index + 1}/{len(alphabet)}"
        else:
            status = f"{selected_system['name']} @ {selected_system['mhz']} MHz done - press 1-7 then COMPUTER SPEED to compare another"
        detail = f"real time for 26 letters: {format_seconds(real_time)}  (simplified: ~1 clock cycle per letter)"
    else:
        status = "click HUMAN SPEED or COMPUTER SPEED to begin"
        detail = ""

    status_text = small_font.render(status, True, TEXT_COLOR)
    screen.blit(status_text, (WIDTH // 2 - status_text.get_width() // 2, 440))

    if detail:
        detail_text = small_font.render(detail, True, DETAIL_COLOR)
        screen.blit(detail_text, (WIDTH // 2 - detail_text.get_width() // 2, 470))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
