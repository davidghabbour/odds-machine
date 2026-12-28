"""Usage: python thumbnail.py ASSET_DIR"""
import sys
from PIL import Image, ImageDraw, ImageFont
def font(s): f = ImageFont.truetype(sys.argv[1] + '/font.ttf', s); f.set_variation_by_axes([700]); return f
im = Image.new('RGB', (2560, 1440), '#0D1015'); d = ImageDraw.Draw(im)
def bill(cx, cy, a):
    b = Image.new('RGBA', (1240, 560)); q = ImageDraw.Draw(b); q.rounded_rectangle([0, 0, 1239, 559], 30, fill='#DCE8D6'); q.rounded_rectangle([40, 40, 1199, 519], 20, outline='#4C7355', width=14)
    q.ellipse([90, 130, 390, 430], fill='#4C7355'); q.text((240, 280), '10', font=font(190), fill='#DCE8D6', anchor='mm')
    q.text((800, 280), '4471', font=font(290), fill='#E5261B', anchor='mm'); b = b.rotate(a, expand=True, resample=Image.BICUBIC); im.paste(b, (cx - b.width // 2, cy - b.height // 2), b)
bill(665, 370, 7); bill(1885, 640, -5)
d.text((1280, 1180), 'NOBODY NOTICED', font=font(270), fill='#FFFFFF', anchor='mm')
im.resize((1280, 720), Image.LANCZOS).save('thumbnail.png')
