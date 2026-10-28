
import cv2
import mediapipe as mp
import pygame
import math
import random
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

# ============================================================
# I LOVE YOU EMAN | KHALED'S ROMANTIC UNIVERSE
# Interactive particles, glowing hearts, roses and hand gestures
# ============================================================

pygame.init()

W, H = 1200, 760
FPS = 60
N = 3200

screen = pygame.display.set_mode((W, H), pygame.DOUBLEBUF)
pygame.display.set_caption("To Eman ♥ | A Universe Made of Love")
clock = pygame.time.Clock()

# Fonts
def get_font(size):
    for name in ["Tahoma", "Arial", "DejaVu Sans"]:
        try:
            return pygame.font.SysFont(name, size, bold=True)
        except Exception:
            pass
    return pygame.font.Font(None, size)

font_title = get_font(55)
font_sub = get_font(28)
font_small = get_font(21)

# Optional Arabic shaping
def draw_text(text, size, color, center, arabic=False):
    font = get_font(size)
    if arabic:
        try:
            text = get_display(arabic_reshaper.reshape(text))
        except Exception:
            pass

    surface = font.render(text, True, color)
    screen.blit(
        surface,
        (int(center[0] - surface.get_width() / 2),
         int(center[1] - surface.get_height() / 2))
    )

# Colors
BLACK = (5, 3, 17)
PINK = (255, 45, 115)
ROSE = (255, 70, 100)
GOLD = (255, 205, 125)
WHITE = (255, 245, 250)
PURPLE = (145, 65, 255)
BLUE = (70, 180, 255)

# Background stars
stars = [
    [random.randrange(W), random.randrange(H),
     random.uniform(0.3, 1.8), random.random() * 6.28]
    for _ in range(180)
]

# Particle format: x, y, z, vx, vy, phase
particles = [
    [
        random.uniform(0, W),
        random.uniform(0, H),
        random.uniform(0.2, 1.0),
        random.uniform(-1, 1),
        random.uniform(-1, 1),
        random.random() * math.tau
    ]
    for _ in range(N)
]

# Floating rose petals
petals = [
    [
        random.randrange(W), random.randrange(H),
        random.uniform(0.6, 2.0),
        random.uniform(-0.7, 0.7),
        random.uniform(0.5, 2.0),
        random.random() * math.tau
    ]
    for _ in range(100)
]

# Scene modes
SCENES = ["galaxy", "heart", "roses", "hug", "message"]
current_scene = "galaxy"
scene_since = 0
start_time = pygame.time.get_ticks() / 1000

# Hand tracking
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=2,
    model_complexity=1,
    min_detection_confidence=0.65,
    min_tracking_confidence=0.6
)

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Camera unavailable. The animation will run without hand tracking.")
    cap.release()
    cap = None

def heart_point(t):
    """Classic heart outline."""
    x = 16 * math.sin(t) ** 3
    y = (
        13 * math.cos(t)
        - 5 * math.cos(2 * t)
        - 2 * math.cos(3 * t)
        - math.cos(4 * t)
    )
    return x, y

def heart_surface_point(t, rng):
    """Fill the heart, not just its outline."""
    x, y = heart_point(t)
    fill = math.sqrt(rng)
    return x * fill, y * fill

def make_targets(scene, now):
    result = []

    if scene == "heart":
        pulse = 1.0 + 0.045 * math.sin(now * 3.2)
        angle = now * 0.15

        for i in range(N):
            t = random.random() * math.tau
            x, y = heart_surface_point(t, random.random())
            x *= 17.5 * pulse
            y *= 17.5 * pulse

            # Gentle 3D-like rotation
            xr = x * math.cos(angle) - y * math.sin(angle) * 0.22
            yr = y * math.cos(angle) + x * math.sin(angle) * 0.22

            depth = random.uniform(0.65, 1.0)
            result.append((
                W / 2 + xr * depth,
                H / 2 - yr * depth - 15
            ))

    elif scene == "roses":
        for i in range(N):
            flower = i % 5
            cx = W / 2 + (flower - 2) * 145
            cy = H / 2 + math.sin(flower * 2) * 55

            t = random.random() * math.tau
            r = random.random()

            # Layered petals around five imaginary roses
            petal = 35 + 50 * abs(math.sin(5 * t))
            radius = r * petal

            result.append((
                cx + math.cos(t) * radius,
                cy + math.sin(t) * radius * 0.8
            ))

    elif scene == "hug":
        # A large heart embraced by two sweeping particle arms
        for i in range(N):
            if i < int(N * 0.55):
                t = random.random() * math.tau
                x, y = heart_surface_point(t, random.random())
                result.append((
                    W / 2 + x * 15,
                    H / 2 - y * 15
                ))
            else:
                side = -1 if i % 2 == 0 else 1
                u = random.random()
                x = W / 2 + side * (100 + 310 * u)
                y = H / 2 + 140 * math.sin(u * math.pi)
                y += random.uniform(-12, 12)
                result.append((x, y))

    elif scene == "message":
        # Particle heart around the romantic message
        for i in range(N):
            if i < int(N * 0.55):
                t = random.random() * math.tau
                x, y = heart_surface_point(t, random.random())
                result.append((
                    W / 2 + x * 13,
                    H / 2 - y * 13 - 35
                ))
            else:
                result.append((
                    random.uniform(W * 0.22, W * 0.78),
                    random.uniform(H * 0.25, H * 0.75)
                ))

    else:
        # Galaxy spiral
        for i in range(N):
            arm = random.randrange(4)
            radius = random.random() ** 0.65 * 330
            angle = radius * 0.018 + arm * math.tau / 4
            angle += random.uniform(-0.18, 0.18)

            result.append((
                W / 2 + math.cos(angle) * radius,
                H / 2 + math.sin(angle) * radius * 0.55
            ))

    return result

targets = make_targets(current_scene, 0)

def glow_circle(surface, color, pos, radius, strength=3):
    """Layered circles create a soft glow without shaders."""
    x, y = int(pos[0]), int(pos[1])

    for layer in range(strength, 0, -1):
        r = int(radius * (1 + layer * 0.9))
        alpha = max(5, 28 // layer)
        glow = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(
            glow, (*color, alpha),
            (r + 1, r + 1), r
        )
        surface.blit(glow, (x - r - 1, y - r - 1))

    pygame.draw.circle(surface, color, (x, y), max(1, int(radius)))

def draw_rose(surface, x, y, size, now):
    """A stylized rose made from layered petals and a stem."""
    x, y, size = int(x), int(y), max(2, int(size))

    # Stem and leaves
    pygame.draw.line(
        surface, (60, 210, 125),
        (x, y + size // 2),
        (x + 2, y + size * 2),
        max(1, size // 7)
    )
    pygame.draw.ellipse(
        surface, (45, 190, 105),
        (x - size, y + size, size, max(3, size // 2))
    )

    # Petal layers
    for layer in range(3):
        count = 7 + layer * 2
        radius = size * (0.25 + layer * 0.24)

        for i in range(count):
            a = i * math.tau / count + now * 0.12
            px = x + math.cos(a) * radius
            py = y + math.sin(a) * radius * 0.75

            color = [
                (255, 115, 155),
                (245, 45, 105),
                (185, 15, 75)
            ][layer]

            pygame.draw.circle(
                surface, color,
                (int(px), int(py)),
                max(2, size // (3 + layer))
            )

    pygame.draw.circle(surface, (255, 210, 100), (x, y), max(1, size // 7))

def count_fingers(lm):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    return sum(lm[t].y < lm[p].y for t, p in zip(tips, pips))

def set_scene(scene, now):
    global current_scene, targets, scene_since
    if scene != current_scene:
        current_scene = scene
        targets = make_targets(scene, now)
        scene_since = now

running = True
camera_frame = None
last_hand_scene = None
last_hand_change = 0
manual_scene = False

try:
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.04)
        now = pygame.time.get_ticks() / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_1:
                    manual_scene = True
                    set_scene("galaxy", now)
                elif event.key == pygame.K_2:
                    manual_scene = True
                    set_scene("heart", now)
                elif event.key == pygame.K_3:
                    manual_scene = True
                    set_scene("roses", now)
                elif event.key == pygame.K_4:
                    manual_scene = True
                    set_scene("hug", now)
                elif event.key == pygame.K_5:
                    manual_scene = True
                    set_scene("message", now)
                elif event.key == pygame.K_0:
                    manual_scene = False

        # ----------------------------------------------------
        # CAMERA AND HAND GESTURES
        # ----------------------------------------------------
        if cap is not None:
            ret, frame = cap.read()

            if ret:
                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)

                camera_frame = frame.copy()

                if result.multi_hand_landmarks:
                    for hand in result.multi_hand_landmarks:
                        mp_draw.draw_landmarks(
                            camera_frame,
                            hand,
                            mp_hands.HAND_CONNECTIONS
                        )

                    lm = result.multi_hand_landmarks[0].landmark
                    fingers = count_fingers(lm)

                    # Thumb-index distance
                    distance = math.hypot(
                        lm[8].x - lm[4].x,
                        lm[8].y - lm[4].y
                    )

                    # Gesture mapping with a cooldown
                    gesture = None

                    if len(result.multi_hand_landmarks) >= 2:
                        gesture = "hug"
                    elif fingers == 0:
                        gesture = "heart"
                    elif distance < 0.055:
                        gesture = "message"
                    elif fingers >= 4:
                        gesture = "roses"
                    elif fingers == 3:
                        gesture = "hug"
                    else:
                        gesture = "galaxy"

                    if not manual_scene and now - last_hand_change > 1.0:
                        if gesture != last_hand_scene:
                            set_scene(gesture, now)
                            last_hand_scene = gesture
                            last_hand_change = now

                # Show camera preview
                cv2.imshow("Eman - Hand Gesture Control", camera_frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    running = False

        # ----------------------------------------------------
        # BACKGROUND
        # ----------------------------------------------------
        screen.fill(BLACK)

        # Stars twinkle
        for x, y, speed, phase in stars:
            brightness = int(100 + 100 * (0.5 + 0.5 * math.sin(now * speed + phase)))
            brightness = min(255, brightness)
            pygame.draw.circle(
                screen, (brightness, brightness // 2, brightness),
                (int(x), int(y)), 1
            )

        # Scene colors
        palette = {
            "galaxy": BLUE,
            "heart": PINK,
            "roses": ROSE,
            "hug": GOLD,
            "message": PURPLE
        }
        color = palette[current_scene]

        # ----------------------------------------------------
        # PARTICLE MOVEMENT
        # ----------------------------------------------------
        for i, p in enumerate(particles):
            tx, ty = targets[i]

            x, y, z, vx, vy, phase = p
            wobble = math.sin(now * 2 + phase) * (1.2 + z)

            attraction = 3.0 if current_scene != "galaxy" else 1.4
            vx = (vx + (tx - x) * 0.018 * attraction) * 0.90
            vy = (vy + (ty - y) * 0.018 * attraction) * 0.90

            x += vx + wobble * 0.15
            y += vy

            p[0], p[1], p[3], p[4] = x, y, vx, vy

            # Particle size and color variations
            radius = max(1, int(1 + z * 2))
            sparkle = 0.75 + 0.25 * math.sin(now * 4 + phase)

            c = (
                min(255, int(color[0] * sparkle)),
                min(255, int(color[1] * sparkle)),
                min(255, int(color[2] * sparkle))
            )

            pygame.draw.circle(
                screen, c, (int(x), int(y)), radius
            )

        # ----------------------------------------------------
        # FLOATING ROSE PETALS
        # ----------------------------------------------------
        for petal in petals:
            x, y, size, speed_x, speed_y, phase = petal

            x += speed_x + math.sin(now * 2 + phase) * 0.5
            y += speed_y

            if y > H + 15:
                y = -15
                x = random.randrange(W)

            if x < -15:
                x = W + 15
            elif x > W + 15:
                x = -15

            petal[0], petal[1] = x, y

            if current_scene in ("roses", "hug", "message"):
                pygame.draw.ellipse(
                    screen, (255, 75, 135),
                    (int(x), int(y), int(size * 4), int(size * 2))
                )

        # ----------------------------------------------------
        # ROMANTIC VISUAL EFFECTS
        # ----------------------------------------------------
        pulse = 1 + 0.08 * math.sin(now * 3)
        center = (W // 2, H // 2)

        if current_scene == "heart":
            glow_circle(screen, PINK, center, 16 * pulse, 5)

            # A rotating orbit of glowing particles
            for i in range(60):
                a = now * 0.8 + i * math.tau / 60
                r = 225 + 12 * math.sin(now * 2 + i)
                x = center[0] + math.cos(a) * r
                y = center[1] + math.sin(a) * r * 0.65
                pygame.draw.circle(
                    screen, GOLD if i % 4 == 0 else PINK,
                    (int(x), int(y)), 2
                )

        elif current_scene == "roses":
            for i in range(5):
                x = W // 2 + (i - 2) * 145
                y = H // 2 + math.sin(i * 2 + now) * 50
                draw_rose(screen, x, y, 30 + int(4 * pulse), now)

        elif current_scene == "hug":
            # Two embracing arcs around the heart
            for side in (-1, 1):
                rect = pygame.Rect(
                    W // 2 - 250,
                    H // 2 - 160,
                    500, 320
                )
                start = math.pi * (0.1 if side < 0 else 1.1)
                end = math.pi * (0.9 if side < 0 else 1.9)

                pygame.draw.arc(
                    screen, GOLD, rect, start, end, 5
                )

            glow_circle(screen, ROSE, center, 13 * pulse, 4)

        elif current_scene == "message":
            glow_circle(screen, PURPLE, center, 10 * pulse, 4)

        # ----------------------------------------------------
        # ROMANTIC MESSAGES
        # ----------------------------------------------------
        if current_scene == "message":
            draw_text(
                "I LOVE YOU, EMAN",
                48, WHITE, (W / 2, H * 0.28)
            )
            draw_text(
                "أحبك إيمان يا روحي",
                38, (255, 140, 190),
                (W / 2, H * 0.70), arabic=True
            )
            draw_text(
                "You are my favorite universe",
                23, GOLD, (W / 2, H * 0.77)
            )

        elif current_scene == "hug":
            draw_text(
                "A HUG MADE OF STARS",
                34, WHITE, (W / 2, H * 0.16)
            )
            draw_text(
                "حضنٌ يجمع القلبين",
                32, GOLD, (W / 2, H * 0.84),
                arabic=True
            )

        else:
            draw_text(
                "TO EMAN ♥",
                34, WHITE, (W / 2, 65)
            )

        # Bottom interface
        draw_text(
            "1 Galaxy   2 Heart   3 Roses   4 Hug   5 Love Message",
            19, (190, 180, 220), (W / 2, H - 38)
        )
        draw_text(
            "Press 0 for hand control | ESC to exit",
            16, (120, 125, 160), (W / 2, H - 15)
        )

        pygame.display.flip()

finally:
    if cap is not None:
        cap.release()

    cv2.destroyAllWindows()
    hands.close()
    pygame.quit()
