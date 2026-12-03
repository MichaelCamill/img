import pygame
import cv2
import numpy as np
import random
import math

pygame.init()
W, H = 720, 1000
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("coded by Michael | Love in code")
clock = pygame.time.Clock()

BG = (0, 5, 15)
FPS = 60
WAIT = 1.2
DRAW = 9.0
TEXT = 2.5
FINAL = 3.0

random.seed(42)

COLORS = (
    (255, 165, 205),
    (205, 165, 255),
    (145, 210, 255),
    (255, 215, 175),
    (255, 190, 225)
)

# Load and process image
img = cv2.imread(r"E:\img\download.jpg")
if img is None:
    raise FileNotFoundError("Image not found at E:\\img\\download.jpg")

ih, iw = img.shape[:2]
# Fit below the top quote
scale = min(620 / iw, 820 / ih)
nw, nh = int(iw * scale), int(ih * scale)
img = cv2.resize(img, (nw, nh))

# Contrast enhancement and bilateral filter to extract complete outline of the subjects
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
enhanced = clahe.apply(gray)
filtered = cv2.bilateralFilter(enhanced, 7, 50, 50)
edges = cv2.Canny(filtered, 20, 60)

# Clear boundary borders
edges[:4, :] = 0
edges[-4:, :] = 0
edges[:, :4] = 0
edges[:, -4:] = 0

# Remove speckle noise smaller than 5px to keep outlines clean and sharp
num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(edges, connectivity=8)
clean_edges = np.zeros_like(edges)
for i in range(1, num_labels):
    if stats[i, cv2.CC_STAT_AREA] >= 5:
        clean_edges[labels == i] = 255

ox = (W - nw) // 2
oy = 120

ys, xs = np.where(clean_edges > 0)
points = list(zip(xs, ys))
random.shuffle(points)

canvas = pygame.Surface((W, H), pygame.SRCALPHA)
font = pygame.font.SysFont("georgia", 30, italic=True)
QUOTE = "In every version of my life, I'd find you."


def sparkle(surface, x, y, color, size):
    # Horizontal and vertical star lines with a glowing center
    pygame.draw.line(surface, color, (x - size, y), (x + size, y), 1)
    pygame.draw.line(surface, color, (x, y - size), (x, y + size), 1)
    surface.set_at((x, y), (255, 255, 255))


# Main animation loop
start_ticks = pygame.time.get_ticks()
drawn_index = 0
total_points = len(points)
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    elapsed = (pygame.time.get_ticks() - start_ticks) / 1000.0
    screen.fill(BG)

    # Phase 1: Draw sparkles along image edges after WAIT seconds
    if elapsed > WAIT and total_points > 0:
        progress = min(1.0, (elapsed - WAIT) / DRAW)
        target_index = int(progress * total_points)

        while drawn_index < target_index:
            px, py = points[drawn_index]
            color = random.choice(COLORS)
            size = random.randint(1, 2)
            sparkle(canvas, ox + px, oy + py, color, size)
            drawn_index += 1

    screen.blit(canvas, (0, 0))

    # Phase 2: Fade in the quote text at the top (matching the reel)
    if elapsed > WAIT + DRAW:
        text_progress = min(1.0, (elapsed - (WAIT + DRAW)) / TEXT)
        text_surf = font.render(QUOTE, True, (255, 215, 235))
        text_surf.set_alpha(int(text_progress * 255))
        text_rect = text_surf.get_rect(center=(W // 2, 70))
        screen.blit(text_surf, text_rect)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
