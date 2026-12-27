"""Usage: python thumbnail.py ASSET_DIR"""
from make import *
im = Image.new('RGB', (W * K, H * K), BG); d = ImageDraw.Draw(im)
for i in range(100): box(d, *grid(i), 76, i, WIN[i], RED if i in TRAIL else INK, 1 if i in TRAIL else 0)
line(d, [grid(b) for b in TRAIL], GOLD, 9)
for b in TRAIL: box(d, *grid(b), 84, b, WIN[b], RED, 1)
text(d, 1060, 210, '0%', 230, '#9AA0A3', 700); line(d, [(1050, 350), (1400, 350)], RED, 16)
text(d, 1060, 520, '31%', 330, TEAL, 700)
im.resize((1280, 720), Image.LANCZOS).save('thumbnail.png')
