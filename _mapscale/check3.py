import numpy as np
from PIL import Image

OUT = r'C:\Users\Kirar\Documents\World\_mapscale'
Image.MAX_IMAGE_PIXELS = None
a = np.array(Image.open(r'C:\Users\Kirar\Pictures\NewWorldmap.png'))
alpha = a[:, :, 3]
rgb = a[:, :, :3].astype(np.int16)

# 半透明像素所在位置是否贴近陆地边缘（判断是抗锯齿还是被海洋填色盖住的地物）
semi = (alpha > 0) & (alpha < 128)
print('半透明像素数:', int(semi.sum()))
ys, xs = np.nonzero(semi)
print('半透明像素包围盒: x', xs.min(), xs.max(), ' y', ys.min(), ys.max())

# 找出与"陆地绿色"差异很大的不透明像素（可能是水系/冰面/其他标记）
land_green = (np.abs(rgb[:, :, 0] - 149) < 60) & (np.abs(rgb[:, :, 1] - 190) < 60) & (np.abs(rgb[:, :, 2] - 140) < 60)
opaque = alpha >= 128
odd = opaque & ~land_green
print('不透明但非陆地绿色的像素:', int(odd.sum()))
if odd.sum():
    ys2, xs2 = np.nonzero(odd)
    print('  包围盒: x', xs2.min(), xs2.max(), ' y', ys2.min(), ys2.max())
    sample = rgb[odd]
    print('  平均 RGB:', sample.mean(axis=0).round(1))

# 逐个报告较大离岛，便于确认归属
flat = np.load(OUT + r'\labels.npy')
vals, cnts = np.unique(flat[flat > 0], return_counts=True)
big = [(int(v), int(c)) for v, c in zip(vals, cnts) if c >= 5000]
for v, c in sorted(big, key=lambda t: -t[1]):
    ys3, xs3 = np.nonzero(flat == v)
    print(f'root {v:>5} px {c:>7,} 中心 ({xs3.mean():.0f},{ys3.mean():.0f}) 范围 x[{xs3.min()},{xs3.max()}] y[{ys3.min()},{ys3.max()}]')
