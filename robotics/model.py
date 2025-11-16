import pygame
import math
import os
from dataclasses import dataclass

pygame.init()
FONT = pygame.font.SysFont("consolas", 18)

WINDOW_SIZE = (1000, 700)
BG_COLOR = (255, 255, 255)

MM2P = 0.5
WHEELBASE_MM = 300
L_PIX = WHEELBASE_MM * MM2P

IMG_PATH = r"C:\Users\HP\Desktop\f1.png"

DEFAULT_SPEED = 80 * MM2P    # safe for circles

screen = pygame.display.set_mode(WINDOW_SIZE)
pygame.display.set_caption("Robot Simulator")
clock = pygame.time.Clock()


def forward(vl, vr, L):
    v = (vl + vr) / 2
    w = (vr - vl) / L
    return v, w

def inverse(v, w, L):
    vr = v + (L/2)*w
    vl = v - (L/2)*w
    return vl, vr


@dataclass
class Robot:
    x: float
    y: float
    theta: float
    L: float

    vl: float = 0
    vr: float = 0
    trail: list = None
    img = None

    def __post_init__(self):
        self.trail = []

        if os.path.isfile(IMG_PATH):
            raw = pygame.image.load(IMG_PATH).convert_alpha()
            self.img = pygame.transform.scale(raw, (80, 40))
        else:
            self.img = None

    def setVW(self, v, w):
        self.vl, self.vr = inverse(v, w, self.L)

    def update(self, dt):
        v, w = forward(self.vl, self.vr, self.L)

        # Differential drive exact integration
        if abs(w) < 1e-6:
            # Straight line
            self.x += v * math.cos(self.theta) * dt
            self.y += v * math.sin(self.theta) * dt
        else:
            # Exact differential-drive circular motion
            R = v / w
            cx = self.x - R * math.sin(self.theta)
            cy = self.y + R * math.cos(self.theta)

            self.theta += w * dt

            self.x = cx + R * math.sin(self.theta)
            self.y = cy - R * math.cos(self.theta)

        self.trail.append((self.x, self.y))
        if len(self.trail) > 800:
            self.trail.pop(0)

    def draw(self, surf):
        if len(self.trail) > 1:
            pygame.draw.lines(surf, (0, 0, 180), False, self.trail, 2)

        if self.img:
            rotated = pygame.transform.rotozoom(self.img, -math.degrees(self.theta), 1)
            rect = rotated.get_rect(center=(self.x, self.y))
            surf.blit(rotated, rect)
        else:
            pygame.draw.circle(surf, (200, 0, 0), (int(self.x), int(self.y)), 10)

class Controller:
    def __init__(self, robot):
        self.robot = robot
        self.mode = "keyboard"
        self.active = False
        self.arc = 0
        self.arc_target = 0
        self.lastx = robot.x
        self.lasty = robot.y

    def straight(self, mm):
        px = mm * MM2P
        self.arc_target = px
        self.arc = 0
        self.mode = "straight"
        self.active = True

        v = DEFAULT_SPEED
        if px < 0:
            v = -v
        self.robot.setVW(v, 0)

    def circle(self, radius_mm, clockwise):
        Rpx = radius_mm * MM2P

        # main fix → LOWER SPEED FOR SMALL RADIUS
        v = min(DEFAULT_SPEED, Rpx * 2)
        w = v / Rpx
        if clockwise:
            w = -w

        self.robot.setVW(v, w)

        self.arc_target = 2 * math.pi * abs(Rpx)
        self.arc = 0
        self.mode = "circle"
        self.active = True

    def update(self, dt):
        if not self.active:
            return

        # previous point
        px = self.robot.x
        py = self.robot.y

        self.robot.update(dt)

        # arc distance traveled
        d = math.hypot(self.robot.x - px, self.robot.y - py)
        self.arc += d

        if self.arc >= self.arc_target:
            self.robot.vl = 0
            self.robot.vr = 0
            self.active = False


robot = Robot(300, 300, 0, L_PIX)
controller = Controller(robot)

running = True

instructions = [
    "K = Keyboard Mode",
    "S = Straight 100mm",
    "C = Circle 150mm",
    "I = Input Mode",
]

while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_i:
                print("\n--- Input Mode ---")
                print("1 = Straight")
                print("2 = Circle")
                ch = int(input("Enter choice: "))

                if ch == 1:
                    mm = float(input("Distance in mm: "))
                    controller.straight(mm)

                if ch == 2:
                    r = float(input("Radius in mm: "))
                    d = input("Direction (l/r): ").lower()
                    cw = True if d == "r" else False
                    controller.circle(r, cw)

            # QUICK MODES
            if event.key == pygame.K_s:
                controller.straight(100)

            if event.key == pygame.K_c:
                controller.circle(150, False)

            if event.key == pygame.K_k:
                controller.active = False
                controller.mode = "keyboard"

    keys = pygame.key.get_pressed()

    if controller.mode == "keyboard":
        v = 0
        w = 0
        if keys[pygame.K_UP]: v = DEFAULT_SPEED
        if keys[pygame.K_DOWN]: v = -DEFAULT_SPEED
        if keys[pygame.K_LEFT]: w = math.radians(90)
        if keys[pygame.K_RIGHT]: w = -math.radians(90)

        robot.setVW(v, w)
        robot.update(dt)

    else:
        controller.update(dt)

    screen.fill(BG_COLOR)
    robot.draw(screen)

    y = 10
    for t in instructions:
        screen.blit(FONT.render(t, True, (0,0,0)), (10, y))
        y += 22

    pygame.display.flip()

pygame.quit()