"""Channel picture and banner. Usage: python art.py FONT.ttf"""
import sys
from PIL import Image, ImageDraw, ImageFont
BG, GREY, RED, INK = '#0D1015', '#4A5362', '#FF3B30', '#E9EDF2'
def font(size, w):
    f = ImageFont.truetype(sys.argv[1], size); f.set_variation_by_axes([w]); return f
def dot(d, x, y, r, c): d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def crowd(d, x0, y0, nx, ny, gap, r, hot):
    """A grid of grey dots with one red one."""
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * gap, y0 + j * gap
            if (i, j) != hot: dot(d, x, y, r, GREY)
            else: dot(d, x, y, r * 2.1, '#4A1618'); dot(d, x, y, r * 1.45, RED)
im = Image.new('RGB', (1600, 1600), BG); d = ImageDraw.Draw(im)
crowd(d, 400, 400, 5, 5, 200, 52, (3, 1)); im.resize((800, 800), Image.LANCZOS).save('profile.png')
im = Image.new('RGB', (5120, 2880), BG); d = ImageDraw.Draw(im)
crowd(d, 80, 80, 32, 18, 160, 20, (21, 8))
d.rectangle([960, 1120, 3360, 1760], fill=BG)            # text stays in the middle 1546x423, which phones show
d.text((1130, 1370), 'One Red Dot', font=font(320, 700), fill=INK, anchor='lm')
d.text((1140, 1620), 'One person. One secret. One whole town.', font=font(104, 500), fill=RED, anchor='lm')
im.resize((2560, 1440), Image.LANCZOS).save('banner.png')
