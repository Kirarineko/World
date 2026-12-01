import json

import numpy as np
from PIL import Image

OUT = r'C:\Users\Kirar\Documents\World\_mapscale'
with open(OUT + r'\result.json', encoding='utf-8') as f:
    R = json.load(f)
KM = R['scheme_b']['km_per_px']
PA = R['pixel_of']
B = R['scheme_b']['areas']

print('=== 方案B下各大陆等效尺寸（面积折圆） ===')
for n, a in B.items():
    r = np.sqrt(a / np.pi)
    print(f'{n}: {a:,.0f} km²  等效半径 {r:,.0f} km  跨径 {2 * r:,.0f} km')

print('\n=== 面积比值 ===')
order = ['南溟洲', '承明大陆', '离火大陆', '北星洲']
for i, n in enumerate(order):
    print(f'{n:5s} {B[n]:>14,.0f} km²  = 北星洲 × {B[n] / B["北星洲"]:.1f}')
print('北星洲 / 承明大陆 =', f'{B["北星洲"] / B["承明大陆"]:.3f}')

print('\n=== 若要让北星洲达到指定面积所需的像素（像素数固定，反推比例尺） ===')
for target in (4_451_000, 8_000_000, 10_000_000, 15_000_000, 20_000_000):
    print(f'北星洲目标 {target:,} km² -> 需比例尺边长 {np.sqrt(target / PA["北星洲"]):.4f} km/px '
          f'(当前 1.877)，届时全图陆地总面积约 {PA["北星洲"] and target / PA["北星洲"] * R["total_px"]:,.0f} km²')

# 原设定比值对照
OLD = {'承明大陆': 38_400_000, '离火大陆': 19_630_000, '北星洲': 4_451_000, '南溟洲': 35_720_000}
print('\n=== 原设定 / 方案B 比值对照 ===')
for n in order:
    print(f'{n:5s} 原 {OLD[n]:>12,} | 新 {B[n]:>14,.0f} | 倍数 {B[n] / OLD[n]:.2f}x')

# 实际投影宽度：北星洲陆地跨度
Image.MAX_IMAGE_PIXELS = None
a = np.array(Image.open(r'C:\Users\Kirar\Pictures\NewWorldmap.png'))[:, :, 3]
m = a >= 128
boxes = {
    '承明大陆': (555, 4810, 100, 4110),
    '离火大陆': (5500, 9060, 2500, 5480),
    '北星洲': (8490, 11040, 620, 2690),
    '南溟洲': (8700, 14280, 3850, 7250),
}
print('\n=== 实际陆地包围盒（含附近离岛）换算 ===')
for n, (x0, x1, y0, y1) in boxes.items():
    sub = m[y0:y1, x0:x1]
    ys, xs = np.nonzero(sub)
    w = xs.max() - xs.min() + 1
    h = ys.max() - ys.min() + 1
    print(f'{n:5s} 宽 {w:>5} px = {w * KM:>6,.0f} km | 高 {h:>5} px = {h * KM:>6,.0f} km')
