"""Counts the single lit pixels on black inside a side view's shadow (M1-T19b, M1-D37).

    python3 milestones/m1/tasks/M1-T19b_probe/dots.py <h_<step>.png> <hole mass in sb>

A pixel counts when its brightest channel is 12 of 255 or more, the median of its 8 neighbours is 4 or less, and it lies
inside the shadow, 3√3 M_d from the picture's centre (less 5 px). Under 10,000 sb: the frame is 50 cells across.
"""
import math
import sys

from PIL import Image

image = Image.open(sys.argv[1]).convert("RGB")
width, height = image.size
pixels = image.load()
m_d = 1.5 * float(sys.argv[2]) / 7000 * width / 50  # pixels
shadow = 3 * math.sqrt(3) * m_d

lit = []
for y in range(1, height - 1):
    for x in range(1, width - 1):
        r = math.hypot(x + 0.5 - width / 2, y + 0.5 - height / 2)
        if r > shadow - 5 or max(pixels[x, y]) < 12:
            continue
        around = sorted(max(pixels[x + i, y + j]) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)
        if around[4] <= 4:
            lit.append((r / m_d, max(pixels[x, y])))

print(f"{len(lit)} single lit pixels inside the shadow", end="")
if lit:
    print(f", brightest {max(v for _, v in lit)} of 255, at {min(r for r, _ in lit):.1f} to {max(r for r, _ in lit):.1f} M_d")
else:
    print()
