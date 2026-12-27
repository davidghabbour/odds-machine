"""Channel picture and banner. Usage: python art.py FONT.ttf"""
import sys, math
from PIL import Image, ImageDraw, ImageFont
BG, INK, RED, TEAL, GOLD = '#F3EBDD', '#1D2A35', '#D1432A', '#1F7A74', '#D99A1C'
def ring(d, cx, cy, r, s, n=8):
    """A loop of boxes with one opened: the riddle from episode 1."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=int(s * .14))
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.rounded_rectangle([x - s/2, y - s/2, x + s/2, y + s/2], s * .18, fill=RED if i == 0 else BG)
def font(size, w):
    f = ImageFont.truetype(sys.argv[1], size); f.set_variation_by_axes([w]); return f
im = Image.new('RGB', (1600, 1600), INK); d = ImageDraw.Draw(im)
ring(d, 800, 800, 440, 210); d.text((800, 800), '%', font=font(420, 700), fill=BG, anchor='mm')
im.resize((800, 800), Image.LANCZOS).save('profile.png')
im = Image.new('RGB', (5120, 2880), INK); d = ImageDraw.Draw(im)   # text stays in the middle 1546x423, which phones show
ring(d, 1400, 1440, 260, 124)
d.text((1860, 1370), 'Ten Thousand Tries', font=font(200, 700), fill=BG, anchor='lm')
d.text((1866, 1560), 'Impossible puzzles, simulated.', font=font(104, 500), fill=GOLD, anchor='lm')
im.resize((2560, 1440), Image.LANCZOS).save('banner.png')
