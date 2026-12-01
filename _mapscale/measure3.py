"""以连通域为精确归属，测量大陆间最近陆地距离。"""

import json

import numpy as np
from PIL import Image

OUT = r'C:\Users\Kirar\Documents\World\_mapscale'
with open(OUT + r'\result.json', encoding='utf-8') as f:
    R = json.load(f)
KM = R['scheme_b']['km_per_px']
MAIN = {'承明大陆': 1, '离火大陆': 4448, '北星洲': 1250, '南溟洲': 7174}

Image.MAX_IMAGE_PIXELS = None
alpha = np.array(Image.open(r'C:\Users\Kirar\Pictures\NewWorldmap.png'))[:, :, 3]
land = alpha >= 128
H, W = land.shape

# 重新做一次连通域（行扫描 + 并查集）
labels = np.zeros((H, W), dtype=np.int32)
parent = [0]


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(x, y):
    rx, ry = find(x), find(y)
    if rx != ry:
        if rx < ry:
            parent[ry] = rx
        else:
            parent[rx] = ry


nxt = 1
for y in range(H):
    row = land[y]
    lab = labels[y]
    prev = labels[y - 1] if y > 0 else None
    for x in np.nonzero(row)[0]:
        up = prev[x] if y > 0 else 0
        left = lab[x - 1] if x > 0 else 0
        if up and left:
            lab[x] = min(up, left)
            union(up, left)
        elif up:
            lab[x] = up
        elif left:
            lab[x] = left
        else:
            parent.append(nxt)
            lab[x] = nxt
            nxt += 1
roots = np.array([find(i) for i in range(len(parent))], dtype=np.int32)
flat = roots[labels]
np.save(OUT + r'\labels.npy', flat)


def edge_points(root, step=3):
    m = flat == root
    er = m.copy()
    er[1:, :] &= m[:-1, :]
    er[:-1, :] &= m[1:, :]
    er[:, 1:] &= m[:, :-1]
    er[:, :-1] &= m[:, 1:]
    ys, xs = np.nonzero(m & ~er)
    return ys[::step], xs[::step]


pts = {name: edge_points(root) for name, root in MAIN.items()}
for k, (ys, xs) in pts.items():
    print(k, '边界采样点', len(ys))

print('\n=== 大陆最近陆地距离（只算主体连通域）===')
names = list(pts)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        ya, xa = pts[names[i]]
        yb, xb = pts[names[j]]
        best = None
        for k in range(len(ya)):
            d = (xb - xa[k]) ** 2 + (yb - ya[k]) ** 2
            m = int(np.argmin(d))
            if best is None or d[m] < best[0]:
                best = (int(d[m]), xa[k], ya[k], xb[m], yb[m])
        d = np.sqrt(best[0])
        print(f'{names[i]} — {names[j]}: {d:,.0f} px = {d * KM:,.0f} km   '
              f'({best[1]},{best[2]}) ↔ ({best[3]},{best[4]})')
