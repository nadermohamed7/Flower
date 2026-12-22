import math
import random
import sys

import pygame

# -------------------------
# Easy gift configuration
# -------------------------
NAME = "Hana"
SUBTITLE = "A little gift, just for you"
WIDTH, HEIGHT = 1100, 720
FPS = 60

BG = (3, 1, 7)
PINK = (255, 145, 202)
PALE = (255, 224, 241)
DEEP = (205, 42, 120)
GREEN = (160, 235, 130)
GOLD = (255, 175, 72)


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def ease(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def _mixc(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * clamp(t)) for i in range(3))


def glow(surface, x, y, radius, color, alpha=120):
    """Draw a soft radial glow without external image assets.

    Concentric *outline* rings whose alpha falls off quadratically give a
    smooth gradient (filled concentric circles just saturate into a hard disc).
    """
    radius = max(2, int(radius))
    layer = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    step = 3 if radius > 40 else 2
    for r in range(radius, 0, -step):
        fall = 1.0 - r / radius
        a = int(alpha * fall * fall)
        if a <= 0:
            continue
        pygame.draw.circle(layer, (*color, a), (radius, radius), r)
    surface.blit(layer, (int(x - radius), int(y - radius)))


def text_center(surface, font, text, y, color):
    image = font.render(text, True, color)
    surface.blit(image, (WIDTH // 2 - image.get_width() // 2, y))


def _petal_color(s, vn, speckled):
    """Stargazer shading: deep base -> bright pink -> magenta tip,
    with a broad pale midrib, pale rim and a warm throat."""
    if s < 0.5:
        col = _mixc(DEEP, PINK, s * 2.0)
    else:
        col = _mixc(PINK, (215, 60, 135), (s - 0.5) * 2.0)
    # warm glowing throat near the base
    if s < 0.20:
        col = _mixc(col, (245, 222, 135), (0.20 - s) / 0.20 * 0.45)
    # broad pale midrib stripe down the centre
    midrib = math.exp(-((vn / 0.22) ** 2)) * (1.0 - s * 0.55)
    col = _mixc(col, PALE, midrib * 0.55)
    # pale rim towards the petal edges
    edge = clamp((abs(vn) - 0.78) / 0.22)
    col = _mixc(col, PALE, edge * 0.50)
    # tiny dark-crimson speckles near the throat
    if speckled:
        col = _mixc(col, (140, 18, 65), 0.65)
    return col


def make_particles():
    particles = []
    # Floating pink/white smoke field
    for _ in range(260):
        particles.append({
            "kind": "smoke",
            "angle": random.random() * math.tau,
            "radius": random.uniform(100, 390),
            "speed": random.uniform(.15, .55),
            "phase": random.random() * math.tau,
            "size": random.uniform(1, 3.5),
            "color": random.choice([(255, 125, 190), (229, 92, 167), (255, 220, 242)]),
        })

    # Diamond-like points forming six petals, shaded like a real stargazer
    for petal in range(6):
        base = petal * math.tau / 6
        for _ in range(1050):
            s = random.random()
            width = math.sin(math.pi * s) ** 0.72
            vn = random.uniform(-1, 1)          # -1..1 across the petal
            v = vn * width
            speckled = s < 0.5 and random.random() < 0.10
            particles.append({
                "kind": "petal",
                "petal": base,
                "s": s,
                "v": v,
                "phase": random.random() * math.tau,
                "size": random.uniform(2.0, 4.0),
                "color": _petal_color(s, vn, speckled),
            })

    # One tall closed bud standing to the right of the open flower
    for _ in range(650):
        t = random.random()                     # 0 = bud base, 1 = tip
        xr = random.uniform(-1, 1)
        col = _mixc(GREEN, DEEP, clamp(t * 1.6 - 0.15))
        col = _mixc(col, PINK, clamp((t - 0.35) * 1.4))
        col = _mixc(col, PALE, clamp((abs(xr) - 0.8) / 0.2) * 0.5)
        particles.append({
            "kind": "bud",
            "t": t,
            "xr": xr,
            "size": random.uniform(2.0, 4.2),
            "color": col,
        })

    # Stamens and sparkles
    for _ in range(85):
        particles.append({
            "kind": "spark",
            "angle": random.random() * math.tau,
            "radius": random.uniform(20, 230),
            "speed": random.uniform(.5, 1.5),
            "phase": random.random() * math.tau,
            "size": random.uniform(1.5, 4),
            "color": random.choice([PALE, GOLD, PINK]),
        })
    return particles


def draw_leaf(screen, x, y, angle, length, color):
    """A simple lanceolate leaf: filled ellipse + centre vein, rotated into place."""
    h = max(12, length // 5)
    surf = pygame.Surface((length, h), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, color, (0, int(h * 0.16), length, int(h * 0.68)))
    pygame.draw.line(surf, (140, 200, 120), (4, h // 2), (length - 6, h // 2), 2)
    rot = pygame.transform.rotate(surf, angle)
    screen.blit(rot, (int(x - rot.get_width() / 2), int(y - rot.get_height() / 2)))


def draw_stem_and_leaves(screen, cx, cy, sway_x):
    top = (cx + sway_x, cy + 30)
    bottom = (cx + sway_x * 0.3, HEIGHT - 55)
    # gently curved stem, tapering towards the top
    mid = ((top[0] + bottom[0]) / 2 + 26, (top[1] + bottom[1]) / 2)
    prev = None
    for i in range(21):
        t = i / 20.0
        x = (1 - t) ** 2 * bottom[0] + 2 * (1 - t) * t * mid[0] + t * t * top[0]
        y = (1 - t) ** 2 * bottom[1] + 2 * (1 - t) * t * mid[1] + t * t * top[1]
        if prev is not None:
            pygame.draw.line(screen, (55, 140, 72), prev, (x, y), max(2, int(5 - 2 * t)))
        prev = (x, y)
    # two drooping leaves
    draw_leaf(screen, cx - 78, HEIGHT - 165, 28, 170, (46, 120, 62))
    draw_leaf(screen, cx + 92, HEIGHT - 205, -24, 150, (38, 105, 55))


def draw_scene(screen, particles, elapsed, bloom):
    cx, cy = WIDTH // 2, HEIGHT // 2 + 50
    sway_x = math.sin(elapsed * 0.8) * 12
    sway_y = math.cos(elapsed * 0.65) * 5

    # Atmospheric glows
    glow(screen, cx, cy - 70, 260, (130, 15, 80), 70)
    glow(screen, cx, cy + 100, 180, (70, 15, 55), 45)

    draw_stem_and_leaves(screen, cx, cy, sway_x)

    # Closed bud on the right (drawn behind the open flower)
    bud_x, bud_base_y = cx + 258 + sway_x * 0.7, cy + 36 + sway_y
    bud_len = 80 + 135 * bloom
    for p in particles:
        if p["kind"] != "bud":
            continue
        visible = ease((bloom - 0.25 - p["t"] * 0.45) / 0.30)
        if visible <= 0:
            continue
        halfw = 42 * (math.sin(math.pi * (p["t"] ** 0.85)) ** 0.75) * (0.45 + 0.55 * bloom)
        x = bud_x + p["xr"] * halfw
        y = bud_base_y - p["t"] * bud_len
        size = max(1, int(p["size"] * (0.6 + visible)))
        pygame.draw.rect(screen, p["color"], (int(x), int(y), size, size))

    for p in particles:
        if p["kind"] == "smoke":
            a = p["angle"] + elapsed * p["speed"]
            r = p["radius"] + math.sin(elapsed * .8 + p["phase"]) * 32
            x = cx + sway_x + math.cos(a) * r
            y = cy - 80 + sway_y + math.sin(a * 1.7) * r * .42
            glow(screen, x, y, p["size"] * 4, p["color"], 20)
            pygame.draw.circle(screen, _mixc(BG, p["color"], 0.35), (int(x), int(y)), max(1, int(p["size"] * 0.8)))

        elif p["kind"] == "petal":
            # s=0 is the flower center, s=1 is the pointed outer tip
            visible = ease((bloom - p["s"] * .72) / .38)
            if visible <= 0:
                continue
            angle = p["petal"] + math.sin(elapsed * .35) * .025
            length = 35 + 245 * bloom
            radial = p["s"] * length
            side = p["v"] * (13 + 88 * math.sin(math.pi * p["s"]) * bloom)
            # A subtle recurved star shape
            bend = math.sin(p["s"] * math.pi) * 10 * bloom
            x = cx + sway_x + math.cos(angle) * radial - math.sin(angle) * side
            y = cy + sway_y - 25 - math.sin(angle) * radial - math.cos(angle) * side - bend * p["s"]
            size = max(1, int(p["size"] * (.6 + visible)))
            if random.random() < .03:
                glow(screen, x, y, 12, p["color"], 70)
            pygame.draw.rect(screen, p["color"], (int(x), int(y), size, size))

        elif p["kind"] == "spark":
            a = p["angle"] + elapsed * p["speed"] * .15
            r = p["radius"] + math.sin(elapsed * 2 + p["phase"]) * 12
            x = cx + math.cos(a) * r
            y = cy - 50 + math.sin(a) * r * .6
            twinkle = .25 + .75 * (0.5 + 0.5 * math.sin(elapsed * 4 + p["phase"]))
            if twinkle > .62:
                glow(screen, x, y, p["size"] * 4, p["color"], int(70 * twinkle))
                pygame.draw.line(screen, p["color"], (x - 6, y), (x + 6, y), 1)
                pygame.draw.line(screen, p["color"], (x, y - 6), (x, y + 6), 1)


def main():
    pygame.init()
    pygame.display.set_caption(f"For {NAME} - A Glowing Lily Gift")
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont("serif", 44, italic=True)
    small_font = pygame.font.SysFont("serif", 20, italic=True)
    button_font = pygame.font.SysFont("serif", 25, italic=True)

    particles = make_particles()
    opened = False
    start_time = 0.0
    muted = False
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        elapsed = pygame.time.get_ticks() / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    opened = True
                    start_time = elapsed
                elif event.key == pygame.K_m:
                    muted = not muted
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not opened:
                    opened = True
                    start_time = elapsed
                else:
                    # Bottom-right replay button
                    if WIDTH - 120 < event.pos[0] < WIDTH - 30 and HEIGHT - 70 < event.pos[1] < HEIGHT - 20:
                        start_time = elapsed

        screen.fill(BG)
        if opened:
            bloom = ease((elapsed - start_time) / 4.6)
            draw_scene(screen, particles, elapsed, bloom)
            text_center(screen, title_font, NAME, 35, (255, 240, 248))
            text_center(screen, small_font, SUBTITLE, 88, PINK)
            pygame.draw.rect(screen, (35, 12, 38), (WIDTH - 120, HEIGHT - 70, 90, 42), border_radius=20)
            text_center_at = button_font.render("Replay", True, PALE)
            screen.blit(text_center_at, (WIDTH - 105, HEIGHT - 61))
            if muted:
                text_center(screen, small_font, "Muted", HEIGHT - 38, (180, 150, 175))
        else:
            glow(screen, WIDTH // 2, HEIGHT // 2, 170, (150, 15, 85), 55)
            panel = pygame.Surface((300, 170), pygame.SRCALPHA)
            pygame.draw.rect(panel, (20, 8, 25, 225), panel.get_rect(), border_radius=24)
            pygame.draw.rect(panel, (255, 160, 210, 100), panel.get_rect(), 1, border_radius=24)
            screen.blit(panel, (WIDTH // 2 - 150, HEIGHT // 2 - 85))
            text_center(screen, button_font, "Open", HEIGHT // 2 - 14, PINK)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
