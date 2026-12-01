"""按方案B比例尺，测量新图上各地物的像素跨度，并与文档原值对照。"""

import json

import numpy as np
from PIL import Image

OUT = r'C:\Users\Kirar\Documents\World\_mapscale'
with open(OUT + r'\result.json', encoding='utf-8') as f:
    R = json.load(f)
KM = R['scheme_b']['km_per_px']

Image.MAX_IMAGE_PIXELS = None
alpha = np.array(Image.open(r'C:\Users\Kirar\Pictures\NewWorldmap.png'))[:, :, 3]
land = alpha >= 128

CONT = {'承明大陆': 1, '离火大陆': 4448, '北星洲': 1250, '南溟洲': 7174}

print(f'比例尺 1 px = {KM:.4f} km\n')

print('=== 各大陆主体外接框（像素与公里）===')
# 用连通域重新定位主体（不依赖已删除的 labels.npy，用 bbox 近似）
boxes = {
    '承明大陆': (555, 100, 4810, 4110),
    '离火大陆': (5500, 2500, 9060, 5480),
    '北星洲': (8490, 620, 10470, 2690),
    '南溟洲': (8700, 3850, 14280, 7250),
}
for name, (x0, y0, x1, y1) in boxes.items():
    w, h = x1 - x0, y1 - y0
    print(f'{name}: {w}×{h} px = {w * KM:,.0f}×{h * KM:,.0f} km')

print('\n=== 大陆间距（外接框最短间隙）===')
names = list(boxes)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = boxes[names[i]], boxes[names[j]]
        gx = max(0, max(a[0], b[0]) - min(a[2], b[2]))
        gy = max(0, max(a[1], b[1]) - min(a[3], b[3]))
        gap = float(np.hypot(gx, gy))
        print(f'{names[i]} — {names[j]}: 间隙 {gap:,.0f} px = {gap * KM:,.0f} km')

print('\n=== 文档原值 vs 新图可用空间 ===')
checks = [
    ('海渊城→最近大陆海岸 900 km', 900),
    ('海渊城→星月湾 1550 km', 1550),
    ('篷瀛→南溟洲海岸 1000 km', 1000),
    ('望城→西海岸 400 km', 400),
    ('雾城西迁 240 km', 240),
    ('星银山脉→空难点 340 km', 340),
    ('望城→白虹城 280 km', 280),
    ('云梦泽→望城 400 km', 400),
]
for label, km in checks:
    print(f'{label:32s} → {km / KM:7.1f} px')

# 海渊城候选位置检查：离火南部群岛一带的最近大陆距离
print('\n=== 离火大陆南部海岸到南溟洲北岸的最短海面间距 ===')
# 在 x∈[7000,9100] 区间，逐列找离火最南端与南溟北端
xs = range(7000, 9101, 50)
best = None
for x in xs:
    col = land[:, x]
    ys = np.nonzero(col)[0]
    if ys.size == 0:
        continue
    # 离火部分 y<5500，南溟部分 y>3800
    li_ys = ys[(ys > 2500) & (ys < 5500)]
    nm_ys = ys[(ys > 3800)]
    if li_ys.size and nm_ys.size:
        south = li_ys.max()
        north = nm_ys.min()
        if north > south:
            gap = north - south
            if best is None or gap < best[2]:
                best = (x, south, north, gap)
if best:
    x, s, n, gap = best
    print(f'最窄处在 x={x}: 离火南端 y={s}, 南溟北端 y={n}, 间距 {gap} px = {gap * KM:,.0f} km')
