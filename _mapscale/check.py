import json

import numpy as np

OUT = r'C:\Users\Kirar\Documents\World\_mapscale'
with open(OUT + r'\result.json', encoding='utf-8') as f:
    R = json.load(f)

KM_PER_PX = R['scheme_b']['km_per_px']
flat = np.load(OUT + r'\labels.npy')
areas = R['scheme_b']['areas']

# 标注的近似锚点（像素坐标，据 1500x750 预览按 10 倍换算）
anchors = {
    '承明大陆': (2280, 1800),
    '离火大陆': (7050, 3800),
    '北星洲': (9450, 1600),
    '南溟洲': (12000, 6100),
}

print('=== 各大陆按统一比例尺的"等效半径"（面积折算为圆） ===')
for name, a in areas.items():
    print(f'{name}: 面积 {a:,.0f} km², 等效半径 {np.sqrt(a / np.pi):,.0f} km, 跨径 {2 * np.sqrt(a / np.pi):,.0f} km')

print('\n=== 锚点间距换算（方案B，1 px = {:.4f} km） ==='.format(KM_PER_PX))
pairs = [('承明大陆', '离火大陆'), ('承明大陆', '南溟洲'), ('承明大陆', '北星洲'),
         ('离火大陆', '北星洲'), ('离火大陆', '南溟洲'), ('北星洲', '南溟洲')]
for p, q in pairs:
    (x1, y1), (x2, y2) = anchors[p], anchors[q]
    d_px = np.hypot(x2 - x1, y2 - y1)
    print(f'{p}—{q}: {d_px:,.0f} px = {d_px * KM_PER_PX:,.0f} km')

print('\n=== 主要离岛（前 12 个） ===')
for isl in R['islands'][:12]:
    side = np.sqrt(isl['px'])
    print(f"root {isl['root']:>5} px {isl['px']:>7,} 归属 {isl['owner']} 中心 ({isl['cx']:.0f},{isl['cy']:.0f}) "
          f"等效边长 {side * KM_PER_PX:.1f} km 面积 {isl['px'] * R['scheme_b']['km2_per_px']:.0f} km²")

# 像素阈值敏感性：直接对原图重新计数
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
a = np.array(Image.open(r'C:\Users\Kirar\Pictures\NewWorldmap.png'))[:, :, 3]
print('\n=== 抗锯齿阈值敏感性（总面积不变，统一比例尺） ===')
total = R['scheme_b']['total_area']
for t in (1, 64, 128, 192, 250):
    px = int((a >= t).sum())
    s = np.sqrt(total / px)
    print(f'alpha>={t}: {px:,} px -> {s:.6f} km/px ({s * 1000:.2f} m/px)')
