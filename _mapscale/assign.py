import json

import numpy as np

OUT = r'C:\Users\Kirar\Documents\World\_mapscale'

flat = np.load(OUT + r'\labels.npy')

# 依据预览图目视确定的大陆主体连通域（左上→承明，中→离火，右上→北星，右下→南溟）
continents = {
    '承明大陆': 1,
    '离火大陆': 4448,
    '北星洲': 1250,
    '南溟洲': 7174,
}

AREAS_KM2 = {
    '承明大陆': 38_400_000,
    '离火大陆': 19_630_000,
    '北星洲': 4_451_000,
    '南溟洲': 35_720_000,
}
# 原设定总陆地面积（四大陆之和）
OLD_TOTAL = sum(AREAS_KM2.values())

vals, cnts = np.unique(flat[flat > 0], return_counts=True)
main = set(continents.values())
centroids = {}
for r in main:
    ys, xs = np.nonzero(flat == r)
    centroids[int(r)] = (float(xs.mean()), float(ys.mean()))


def nearest_main(r):
    ys, xs = np.nonzero(flat == r)
    cx, cy = xs.mean(), ys.mean()
    best, bd = None, 1e18
    for k, (mx, my) in centroids.items():
        d = (cx - mx) ** 2 + (cy - my) ** 2
        if d < bd:
            bd, best = d, k
    return best


pixel_of = {name: 0 for name in continents}
island_detail = []
for r, c in zip(vals, cnts):
    r = int(r)
    if r in main:
        pixel_of[[k for k, v in continents.items() if v == r][0]] += int(c)
    else:
        owner = nearest_main(r)
        owner_name = [k for k, v in continents.items() if v == owner][0]
        pixel_of[owner_name] += int(c)
        ys, xs = np.nonzero(flat == r)
        island_detail.append({
            'root': r, 'px': int(c), 'owner': owner_name,
            'cx': round(float(xs.mean()), 1), 'cy': round(float(ys.mean()), 1),
            'x0': int(xs.min()), 'x1': int(xs.max()), 'y0': int(ys.min()), 'y1': int(ys.max()),
        })

total_px = sum(pixel_of.values())
print('=== 像素统计（含离岛，归入最近大陆）===')
for name, px in pixel_of.items():
    print(f'{name}: {px:,} px  ({px / total_px * 100:.2f}%)')
print('合计陆地像素:', f'{total_px:,}')

# 方案 A：保持四大陆各自原面积 → 每像素面积不同
print('\n=== 方案A：各大陆保留原面积（各自独立比例尺）===')
for name, px in pixel_of.items():
    a_px = AREAS_KM2[name] / px
    print(f'{name}: {AREAS_KM2[name]:,} km² / {px:,} px = {a_px:.4f} km²/px, 边长 {np.sqrt(a_px):.6f} km/px')

# 方案 B：总面积不变，按像素占比重分配面积 → 统一比例尺
print('\n=== 方案B：总面积不变（{:,} km²），按像素占比重分配 ==='.format(OLD_TOTAL))
a_px = OLD_TOTAL / total_px
side = np.sqrt(a_px)
print(f'统一比例尺: {a_px:.6f} km²/px, 边长 {side:.6f} km/px ({side * 1000:.3f} m/px)')
for name, px in pixel_of.items():
    new_area = px * a_px
    print(f'{name}: {new_area:,.0f} km²  (原 {AREAS_KM2[name]:,}, 变化 {(new_area / AREAS_KM2[name] - 1) * 100:+.2f}%)')

result = {
    'pixel_of': pixel_of, 'total_px': total_px,
    'scheme_a': {n: {'area': AREAS_KM2[n], 'px': p, 'km2_per_px': AREAS_KM2[n] / p, 'km_per_px': float(np.sqrt(AREAS_KM2[n] / p))} for n, p in pixel_of.items()},
    'scheme_b': {'total_area': OLD_TOTAL, 'km2_per_px': a_px, 'km_per_px': side,
                 'areas': {n: p * a_px for n, p in pixel_of.items()}},
    'islands': sorted(island_detail, key=lambda d: -d['px']),
}
with open(OUT + r'\result.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print('\nsaved result.json; 离岛连通域数:', len(island_detail))
