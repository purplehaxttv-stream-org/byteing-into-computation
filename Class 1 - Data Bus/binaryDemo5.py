import pygame

pygame.init()

WIDTH, HEIGHT = 880, 520

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Binary Demo 5")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 40)
label_font = pygame.font.SysFont(None, 26)
small_font = pygame.font.SysFont(None, 24)
button_font = pygame.font.SysFont(None, 24)
box_font = pygame.font.SysFont(None, 44)

place_values = [128, 64, 32, 16, 8, 4, 2, 1]

sources = [
    {"name": "Source 1", "value": 0x41},
    {"name": "Source 2", "value": 0x9C},
    {"name": "Source 3", "value": 0x0F},
]

source_box_w, source_box_h = 150, 90
source_x = 30
source_ys = [40, 195, 350]
source_boxes = [pygame.Rect(source_x, y, source_box_w, source_box_h) for y in source_ys]
drive_buttons = [pygame.Rect(box.x + 15, box.bottom - 28, box.width - 30, 24) for box in source_boxes]

alphabet_button = pygame.Rect(WIDTH // 2 - 150, 445, 300, 40)

wire_x_start = 210
wire_x_end = 620
wire_y_top, wire_y_bottom = 60, 420
wire_ys = [wire_y_top + i * (wire_y_bottom - wire_y_top) / 7 for i in range(8)]

cpu_box = pygame.Rect(620, 40, 230, 400)

WIRE_IDLE_COLOR = (55, 55, 60)
WIRE_ON_COLOR = (255, 70, 40)
PULSE_COLOR = (255, 220, 120)
BG_COLOR = (20, 20, 20)
TEXT_COLOR = (230, 230, 230)
BOX_COLOR = (50, 50, 60)
DRIVE_BUTTON_COLOR = (70, 100, 150)
ALPHABET_BUTTON_COLOR = (70, 130, 70)
BUTTON_TEXT_COLOR = (255, 255, 255)
CPU_BOX_IDLE = (90, 90, 100)
CPU_BOX_ACTIVE = (255, 200, 90)

ANIM_DURATION_MS = 600     # how long a single pulse takes to travel the wire
LETTER_INTERVAL_MS = 700   # human-watchable: a little longer than the pulse itself

mode = None            # "manual" or "alphabet"
driven_by = None       # index into sources, only meaningful when mode == "manual"
current_value = None   # the byte currently decoded onto the wires

alphabet_running = False
letter_index = 0
last_letter_tick = 0

anim_active = False
anim_start = 0


def decode_bits(value):
    return [bool(value & pv) for pv in place_values]


def draw_text_centered(surface, text, fnt, color, center):
    rendered = fnt.render(text, True, color)
    surface.blit(rendered, rendered.get_rect(center=center))


def start_pulse(now):
    global anim_active, anim_start
    anim_active = True
    anim_start = now


running = True
while running:
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if alphabet_button.collidepoint(event.pos):
                mode = "alphabet"
                driven_by = None
                alphabet_running = True
                letter_index = 0
                current_value = ord("a") + letter_index
                last_letter_tick = now
                start_pulse(now)
            else:
                for i, btn in enumerate(drive_buttons):
                    if btn.collidepoint(event.pos):
                        mode = "manual"
                        alphabet_running = False
                        driven_by = i
                        current_value = sources[i]["value"]
                        start_pulse(now)

    if anim_active and now - anim_start >= ANIM_DURATION_MS:
        anim_active = False

    if alphabet_running and now - last_letter_tick >= LETTER_INTERVAL_MS:
        letter_index += 1
        last_letter_tick = now
        if letter_index >= 26:
            alphabet_running = False
        else:
            current_value = ord("a") + letter_index
            start_pulse(now)

    screen.fill(BG_COLOR)

    bits = decode_bits(current_value) if current_value is not None else [False] * 8
    progress = min(1.0, (now - anim_start) / ANIM_DURATION_MS) if anim_active else 1.0

    for i, wy in enumerate(wire_ys):
        color = WIRE_ON_COLOR if bits[i] else WIRE_IDLE_COLOR
        pygame.draw.line(screen, color, (wire_x_start, wy), (wire_x_end, wy), 4)
        label = label_font.render(str(place_values[i]), True, TEXT_COLOR)
        screen.blit(label, (wire_x_start - 40, wy - 12))

        if anim_active and bits[i]:
            px = wire_x_start + (wire_x_end - wire_x_start) * progress
            pygame.draw.circle(screen, PULSE_COLOR, (int(px), int(wy)), 7)

    for i, box in enumerate(source_boxes):
        is_driving = mode == "manual" and driven_by == i
        border_color = WIRE_ON_COLOR if is_driving else BOX_COLOR
        pygame.draw.rect(screen, BOX_COLOR, box, border_radius=8)
        pygame.draw.rect(screen, border_color, box, width=3, border_radius=8)
        draw_text_centered(screen, sources[i]["name"], small_font, TEXT_COLOR, (box.centerx, box.y + 20))
        draw_text_centered(screen, f"0x{sources[i]['value']:02X}", small_font, TEXT_COLOR, (box.centerx, box.y + 42))

        btn = drive_buttons[i]
        pygame.draw.rect(screen, DRIVE_BUTTON_COLOR, btn, border_radius=6)
        draw_text_centered(screen, "DRIVE", button_font, BUTTON_TEXT_COLOR, btn.center)

    pygame.draw.rect(screen, ALPHABET_BUTTON_COLOR, alphabet_button, border_radius=6)
    draw_text_centered(screen, "SEND ALPHABET (HUMAN SPEED)", button_font, BUTTON_TEXT_COLOR, alphabet_button.center)

    cpu_border = CPU_BOX_ACTIVE if anim_active else CPU_BOX_IDLE
    pygame.draw.rect(screen, BOX_COLOR, cpu_box, border_radius=10)
    pygame.draw.rect(screen, cpu_border, cpu_box, width=4, border_radius=10)
    draw_text_centered(screen, "CLASS 2", box_font, TEXT_COLOR, (cpu_box.centerx, cpu_box.centery - 15))
    draw_text_centered(screen, "(more on this later)", small_font, TEXT_COLOR, (cpu_box.centerx, cpu_box.centery + 25))

    if mode == "alphabet":
        if alphabet_running:
            status = f"sending '{chr(current_value)}' (0x{current_value:02X}) - letter {letter_index + 1}/26"
        else:
            status = "done - all 26 letters sent (click SEND ALPHABET to replay)"
    elif mode == "manual" and driven_by is not None:
        status = f"driven by {sources[driven_by]['name']}"
    else:
        status = "click DRIVE or SEND ALPHABET to begin"
    status_text = small_font.render(status, True, TEXT_COLOR)
    screen.blit(status_text, (WIDTH // 2 - status_text.get_width() // 2, 495))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
