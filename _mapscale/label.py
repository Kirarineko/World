import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

SRC = r'C:\Users\Kirar\Pictures\NewWorldmap.png'
OUT = r'C:\Users\Kirar\Documents\World\_mapscale'

a = np.array(Image.open(SRC))[:, :, 3]
m = (a >= 128).astype(np.uint8)
H, W = m.shape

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
    row = m[y]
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

vals, cnts = np.unique(flat[flat > 0], return_counts=True)
order = np.argsort(cnts)[::-1]
print('components:', len(vals))
for i in order[:15]:
    r = vals[i]
    ys, xs = np.nonzero(flat == r)
    print('root', int(r), 'px', int(cnts[i]),
          'bbox x', int(xs.min()), int(xs.max()),
          'y', int(ys.min()), int(ys.max()))
print('total land px (alpha>=128):', int(m.sum()))
print('components >=100px:', int((cnts >= 100).sum()), 'sum px', int(cnts[cnts >= 100].sum()))
print('components >=1000px:', int((cnts >= 1000).sum()), 'sum px', int(cnts[cnts >= 1000].sum()))
