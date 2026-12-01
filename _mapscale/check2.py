import json

import numpy as np
from PIL import Image

OUT = r'C:\Users\Kirar\Documents\World\_mapscale'
with open(OUT + r'\result.json', encoding='utf-8') as f:
    R = json.load(f)
KM_PER_PX = R['scheme_b']['km_per_px']

Image.MAX_IMAGE_PIXELS = None
im = Image.open(r'C:\Users\Kirar\Pictures\NewWorldmap.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
bg.alpha_composite(im)

# 离火大陆、北星洲、南溟洲区域（便于看清海渊城所在的南部群岛）
for tag, box in {
    'lihuo': (5300, 2300, 9300, 5700),
    'beixing': (8300, 500, 11700, 2800),
    'nanming': (8500, 3700, 14400, 7300),
}.items():
    crop = bg.crop(box).convert('RGB')
    w, h = crop.size
    scale = 900 / w
    crop = crop.resize((900, int(h * scale)), Image.LANCZOS)
    crop.save(OUT + rf'\view_{tag}.png')
    print(tag, box, '->', crop.size)
