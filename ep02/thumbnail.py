"""Usage: python thumbnail.py ASSET_DIR"""
from make import *
im, d = canvas()
table(d, lambda i: 0 if i == 5 else 1, lambda i: 0)
clock(d, 480, 280, 215, 17); text(d, 780, 280, '84% late', 210, LATE, 700, 'lm')
im.resize((1280, 720), Image.LANCZOS).save('thumbnail.png')
