"""修正后的间距测量：按连通域逐个大陆求最近陆地距离。"""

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
H, W = land.shape

# 按预览定位四块大陆主体的粗略区域
regions = {
    '承明大陆': (slice(100, 4110), slice(555, 4810)),
    '离火大陆': (slice(2500, 5480), slice(5500, 9060)),
    '北星洲': (slice(620, 2690), slice(8490, 10470)),
    '南溟洲': (slice(3850, 7250), slice(8700, 14280)),
}

# 每个大陆的边界像素集合（用外框内陆地像素的边界近似）
edges = {}
for name, sl in regions.items():
    m = np.zeros_like(land)
    m[sl] = land[sl]
    # 边界 = 自身为陆地且四邻有不透明差异（用切片位移近似）
    er = m.copy()
    er[1:, :] &= m[:-1, :]
    er[:-1, :] &= m[1:, :]
    er[:, 1:] &= m[:, :-1]
    er[:, :-1] &= m[:, 1:]
    b = m & ~er
    ys, xs = np.nonzero(b)
    edges[name] = (ys, xs)
    print(name, '边界像素', len(ys))

print()


def min_gap(a, b, step=1):
    ya, xa = edges[a]
    yb, xb = edges[b]
    idx = np.arange(0, len(ya), step)
    best = None
    for i in idx:
        d = (xb - xa[i]) ** 2 + (yb - ya[i]) ** 2
        j = int(np.argmin(d))
        if best is None or d[j] < best[2]:
            best = (i, j, int(d[j]), xa[i], ya[i], xb[j], yb[j])
    return best


names = list(edges)
print('=== 大陆之间最近陆地距离 ===')
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        r = min_gap(names[i], names[j], step=7)
        i_, j_, d2, ax, ay, bx, by = r
        d = float(np.sqrt(d2))
        print(f'{names[i]} — {names[j]}: {d:,.0f} px = {d * KM:,.0f} km  '
              f'(承明侧点 {ax},{ay} / 另一侧点 {bx},{by})')
