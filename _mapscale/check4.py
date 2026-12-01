import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
a = np.array(Image.open(r'C:\Users\Kirar\Pictures\NewWorldmap.png'))
alpha = a[:, :, 3]
rgb = a[:, :, :3].astype(np.int16)
r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]

opaque = alpha >= 128
# 分类：水系（蓝绿偏青）、植被绿、地形着色（黄/橙/白）、其他
waterish = opaque & (b > g) & (b > r)
print('蓝绿色像素（疑似水系/海洋）:', int(waterish.sum()))

greenish = opaque & (g > r) & (g > b)
print('绿色主导像素:', int(greenish.sum()))
warm = opaque & (r > g)
print('暖色（黄/橙/红）像素:', int(warm.sum()))
bright = opaque & (r > 230) & (g > 230) & (b > 230)
print('近白像素（雪线/最高地形）:', int(bright.sum()))

# 统计承明大陆范围内颜色分布，判断是否有内陆水体
sub = (slice(100, 4110), slice(555, 4810))
for name, m in [('水系', waterish), ('绿色', greenish), ('暖色', warm), ('近白', bright)]:
    print(f'  承明大陆内 {name}: {int(m[sub].sum()):,}')

# 主大陆 vs 各大陆的"暖色占比"，用于判断地形绘制的完成度
regions = {
    '承明大陆': (slice(100, 4110), slice(555, 4810)),
    '离火大陆': (slice(2500, 5480), slice(5500, 9060)),
    '北星洲': (slice(620, 2690), slice(8490, 10470)),
    '南溟洲': (slice(3850, 7250), slice(8700, 14280)),
}
print('\n各大陆颜色构成占比：')
for name, sl in regions.items():
    tot = int(opaque[sl].sum())
    print(f'  {name}: 陆地 {tot:,} px | 暖色 {int(warm[sl].sum()) / tot * 100:5.2f}% | '
          f'绿 {int(greenish[sl].sum()) / tot * 100:5.2f}% | 水系 {int(waterish[sl].sum()) / tot * 100:5.2f}% | '
          f'近白 {int(bright[sl].sum()) / tot * 100:5.2f}%')
