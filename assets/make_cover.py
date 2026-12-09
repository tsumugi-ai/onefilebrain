"""Regenerate assets/cover.png (1200x630) — run from this directory:
python3 make_cover.py. Design: product name, claim, measured numbers,
graph motif in the demo's colours. No logos or third-party marks."""
import os
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
BG = (11, 18, 32)
TEXT = (226, 232, 240)
MUTED = (148, 163, 184)
GREEN = (52, 211, 153)
SKY = (56, 189, 248)
PURPLE = (167, 139, 250)
AMBER = (251, 191, 36)
PINK = (244, 114, 182)
YELLOW = (250, 204, 21)
ORANGE = (251, 146, 60)

FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, size)

TITLE = font("DejaVuSans-Bold.ttf", 84)
SUB = font("DejaVuSans.ttf", 30)
STAT = font("DejaVuSans-Bold.ttf", 40)
SMALL = font("DejaVuSans.ttf", 24)
LABEL = font("DejaVuSans.ttf", 21)
FOOT = font("DejaVuSans.ttf", 17)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img, "RGBA")

random.seed(20261208)
COLORS = [GREEN, GREEN, GREEN, SKY, PURPLE, AMBER, PINK, ORANGE]
nodes = []
for _ in range(46):
    x = random.uniform(690, 1170)
    y = random.uniform(30, 600)
    nodes.append((x, y, random.choice(COLORS), random.uniform(4, 9)))
for i, (x, y, c, r) in enumerate(nodes):
    for j, (x2, y2, c2, r2) in enumerate(nodes):
        if j <= i:
            continue
        dist = ((x - x2) ** 2 + (y - y2) ** 2) ** 0.5
        if dist < 130:
            d.line([(x, y), (x2, y2)], fill=(100, 116, 139, 90), width=1)
path = sorted(nodes, key=lambda n: -n[3])[:5]
path.sort(key=lambda n: n[0])
for a, b in zip(path, path[1:]):
    d.line([(a[0], a[1]), (b[0], b[1])], fill=YELLOW + (230,), width=3)
for x, y, c, r in nodes:
    d.ellipse([x - r, y - r, x + r, y + r], fill=c + (255,))
for x, y, c, r in path:
    d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], outline=YELLOW + (255,), width=2)

d.text((56, 64), "OneFile", font=TITLE, fill=TEXT)
w1 = d.textlength("OneFile", font=TITLE)
d.text((56 + w1, 64), "Brain", font=TITLE, fill=GREEN)
d.text((58, 168), "One agent's memory. One file.", font=SUB, fill=TEXT)
d.text((58, 208), "Any agent can pick it up and keep working.", font=SUB, fill=MUTED)

stats = [
    ("304/304", "vs 90/304", "real-world recall - 583 source-cited facts in 225 chains"),
    ("25/25", "vs 8/25", "project-memory recall - multi-hop, provenance, as-of"),
    ("7/7 tasks", "vs 1/7 - 0 stale-fact errors", "agent-level task completion"),
]
y = 292
for big, small, label in stats:
    d.text((58, y), big, font=STAT, fill=GREEN)
    bw = d.textlength(big, font=STAT)
    d.text((66 + bw, y + 12), small, font=SMALL, fill=AMBER)
    d.text((58, y + 52), label, font=LABEL, fill=MUTED)
    y += 96

d.text((58, H - 44), "Three sealed (SHA-256) evaluations - Built for the Relate by Neo4j Hackathon",
       font=FOOT, fill=MUTED)
img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cover.png"))
print("saved assets/cover.png", img.size)
