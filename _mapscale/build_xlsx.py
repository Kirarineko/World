"""生成新地图比例尺标定表（xlsx）。"""

import json

import xlsxwriter

OUT = r'C:\Users\Kirar\Documents\World\_mapscale'
with open(OUT + r'\result.json', encoding='utf-8') as f:
    R = json.load(f)

A = R['scheme_a']
B = R['scheme_b']
PA = R['pixel_of']
TOTAL_PX = R['total_px']
TOTAL_AREA = B['total_area']

wb = xlsxwriter.Workbook(r'C:\Users\Kirar\Documents\World\地图比例尺标定.xlsx')

TITLE = wb.add_format({'bold': True, 'font_size': 14, 'font_color': '#1F3864'})
HEAD = wb.add_format({'bold': True, 'bg_color': '#D9E2F3', 'border': 1, 'align': 'center',
                      'valign': 'vcenter', 'text_wrap': True})
CELL = wb.add_format({'border': 1, 'valign': 'vcenter'})
NUM = wb.add_format({'border': 1, 'num_format': '#,##0', 'valign': 'vcenter'})
DEC = wb.add_format({'border': 1, 'num_format': '0.0000', 'valign': 'vcenter'})
DEC6 = wb.add_format({'border': 1, 'num_format': '0.000000', 'valign': 'vcenter'})
PCT = wb.add_format({'border': 1, 'num_format': '0.00%', 'valign': 'vcenter'})
NOTE = wb.add_format({'text_wrap': True, 'valign': 'top', 'font_color': '#555555'})
KEY = wb.add_format({'bold': True, 'bg_color': '#FFF2CC', 'border': 1, 'valign': 'vcenter'})
KEYNUM = wb.add_format({'bold': True, 'bg_color': '#FFF2CC', 'border': 1, 'num_format': '#,##0',
                        'valign': 'vcenter'})
KEYDEC = wb.add_format({'bold': True, 'bg_color': '#FFF2CC', 'border': 1, 'num_format': '0.000000',
                        'valign': 'vcenter'})

# ---------------- 总表 ----------------
ws = wb.add_worksheet('比例尺总表')
ws.set_column('A:A', 14)
ws.set_column('B:D', 16)
ws.set_column('E:E', 22)
ws.set_column('F:H', 18)

ws.merge_range('A1:H1', '《青空归处：心火长明》新世界地图 · 比例尺标定表', TITLE)
ws.merge_range('A2:H2', '源图：C:\\Users\\Kirar\\Pictures\\NewWorldmap.png（15000×7500 px, RGBA）'
                        '　判定口径：alpha ≥ 128 视为陆地', NOTE)

row = 3
ws.write(row, 0, '全图陆地像素', HEAD)
ws.merge_range(row, 1, row, 2, TOTAL_PX, KEYNUM)
ws.write(row, 3, '原设定四大陆总面积（km²）', HEAD)
ws.merge_range(row, 4, row, 5, TOTAL_AREA, KEYNUM)
ws.write(row, 6, '统一比例尺（km/px）', HEAD)
ws.merge_range(row, 7, row, 7, B['km_per_px'], KEYDEC)

row += 1
ws.write(row, 0, '每像素面积（km²）', HEAD)
ws.merge_range(row, 1, row, 2, B['km2_per_px'], DEC)
ws.write(row, 3, '每像素边长（m）', HEAD)
ws.merge_range(row, 4, row, 5, B['km_per_px'] * 1000, DEC)
ws.write(row, 6, '1000 px 对应（km）', HEAD)
ws.write(row, 7, B['km_per_px'] * 1000, NUM)

row += 2
headers = ['大陆', '陆地像素', '像素占比', '原设定面积 km²',
           '方案A 比例尺 km/px', '方案A 面积 km²', '方案B 面积 km²', '方案B 相对原设定变化']
for c, h in enumerate(headers):
    ws.write(row, c, h, HEAD)
row += 1
for name in ['承明大陆', '离火大陆', '北星洲', '南溟洲']:
    ws.write(row, 0, name, CELL)
    ws.write(row, 1, PA[name], NUM)
    ws.write(row, 2, PA[name] / TOTAL_PX, PCT)
    ws.write(row, 3, A[name]['area'], NUM)
    ws.write(row, 4, A[name]['km_per_px'], DEC6)
    ws.write(row, 5, A[name]['area'], NUM)
    ws.write(row, 6, B['areas'][name], NUM)
    ws.write(row, 7, B['areas'][name] / A[name]['area'] - 1, PCT)
    row += 1
ws.write(row, 0, '合计', KEY)
ws.write(row, 1, TOTAL_PX, KEYNUM)
ws.write(row, 2, 1.0, PCT)
ws.write(row, 3, TOTAL_AREA, KEYNUM)
ws.write(row, 5, TOTAL_AREA, KEYNUM)
ws.write(row, 6, TOTAL_AREA, KEYNUM)
ws.write(row, 7, 0, PCT)

row += 2
ws.merge_range(row, 0, row, 7,
               '方案A：四大陆各自保留原面积 → 每块大陆一套比例尺（彼此不一致，仅适合分大陆作图）。'
               '方案B：总面积锁定 98,201,000 km²，按像素占比重分配 → 全图唯一比例尺 1 px = 1.877 km。'
               '你选择「大陆面积配比可变、总面积不变」，因此正式采用方案B。', NOTE)

row += 2
ws.merge_range(row, 0, row, 7, '抗锯齿阈值敏感性（同一总面积下的比例尺波动）', HEAD)
row += 1
for t, px, s in [(1, 27929107, 1.875122), (64, 27896144, 1.876229), (128, 27873231, 1.877000),
                 (192, 27845235, 1.877943), (250, 27790548, 1.879790)]:
    ws.write(row, 0, f'alpha ≥ {t}', CELL)
    ws.write(row, 1, px, NUM)
    ws.write(row, 2, s, DEC6)
    ws.write(row, 3, s * 1000, DEC)
    ws.write(row, 4, '差异 < 0.25%，可忽略', NOTE)
    row += 1

# ---------------- 离岛表 ----------------
ws2 = wb.add_worksheet('离岛清单')
ws2.set_column('A:A', 8)
ws2.set_column('B:B', 12)
ws2.set_column('C:C', 10)
ws2.set_column('D:D', 12)
ws2.set_column('E:G', 10)
ws2.set_column('H:H', 16)
ws2.set_column('I:I', 18)
heads = ['连通域', '像素', '归属', '中心X', '中心Y', '等效边长 km', '面积 km²', '范围 X', '范围 Y']
for c, h in enumerate(heads):
    ws2.write(0, c, h, HEAD)
for i, isl in enumerate(R['islands'], start=1):
    ws2.write(i, 0, isl['root'], CELL)
    ws2.write(i, 1, isl['px'], NUM)
    ws2.write(i, 2, isl['owner'], CELL)
    ws2.write(i, 3, isl['cx'], NUM)
    ws2.write(i, 4, isl['cy'], NUM)
    ws2.write(i, 5, (isl['px'] ** 0.5) * B['km_per_px'], DEC)
    ws2.write(i, 6, isl['px'] * B['km2_per_px'], NUM)
    ws2.write(i, 7, f"{isl['x0']}–{isl['x1']}", CELL)
    ws2.write(i, 8, f"{isl['y0']}–{isl['y1']}", CELL)

# ---------------- 待改数值 ----------------
ws3 = wb.add_worksheet('待改数值清单')
ws3.set_column('A:A', 6)
ws3.set_column('B:B', 42)
ws3.set_column('C:C', 30)
ws3.set_column('D:D', 30)
ws3.set_column('E:E', 12)
heads = ['序号', '来源文件:行', '原值', '新值/处理方式', '类型']
for c, h in enumerate(heads):
    ws3.write(0, c, h, HEAD)

KM = B['km_per_px']
items = [
    ('基础/宇宙/本地泡/地理/总览.md:11-14', '四大陆面积 38.4M / 19.63M / 35.72M / 4.451M km²',
     f'方案B：33.92M / 19.25M / 38.29M / 6.74M km²（总和 98.2M 不变）', '大陆面积'),
    ('基础/宇宙/本地泡/地理/承明大陆.md:45、云梦泽.md:7,13', '云梦泽约 70,000 km²', '按新比例尺复核；约 37,300 px 面积对应 70,000 km²', '陆地面貌'),
    ('基础/宇宙/本地泡/地理/承明大陆/云梦泽.md:13', '海拔 −36～65 m，均水面 −28 m', '与地形图无关，保留', '高程'),
    ('基础/宇宙/本地泡/地理/承明大陆/云梦泽.md:56', '湿地公园约 180 km²', '约 51 px 面积；可保留', '陆地面貌'),
    ('基础/宇宙/本地泡/地理/承明大陆/云梦泽.md:91', '望城东北侧约 400 km', f'≈ {400 / KM:.0f} px', '城际距离'),
    ('基础/宇宙/本地泡/地理/篷瀛群岛.md:13、总览.md:29、南溟洲.md:24', '距南溟洲海岸约千余千米',
     f'1000 km ≈ {1000 / KM:.0f} px；若定为 1200 km ≈ {1200 / KM:.0f} px', '城际距离'),
    ('基础/宇宙/本地泡/地理/篷瀛群岛.md:66、3500_篷瀛.md:36,110、3620_总览.md:133',
     '裂隙位于群岛东北侧约 120 余千米', f'≈ {120 / KM:.0f} px；注意方位与 3500:91 冲突', '城际距离'),
    ('基础/宇宙/本地泡/地理/篷瀛群岛.md:19,43', '展布近万 km²；原孤岛数千 km²',
     f'近万 km² ≈ {10000 / B["km2_per_px"]:.0f} px', '陆地面貌'),
    ('基础/宇宙/本地泡/地理/交通.md:78-82', '出行分界 500 / 1500 km', f'≈ {500 / KM:.0f} px / {1500 / KM:.0f} px（阈值本身不变）', '交通'),
    ('基础/宇宙/本地泡/地理/交通.md:21,32', '高铁 320 km/h；普铁 100–200 km/h', '与地图无关，保留', '交通'),
    ('基础/宇宙/本地泡/地理/北星洲/文化分布.md:76', '过渡腹地宽约 200 公里', f'≈ {200 / KM:.0f} px', '陆地面貌'),
    ('基础/宇宙/本地泡/地理/承明大陆.md:26', '东部内陆丘陵高 200–1000 米', '高程，保留', '高程'),
    ('基础/宇宙/本地泡/地理/南溟洲.md:21、文化分布.md:82', '冰盖厚数千米 / 海拔 3000 米以上', '高程，保留', '高程'),
    ('基础/宇宙/本地泡/地理/离火大陆/文化分布.md:91', '沙尘暴高达千米', '高程，保留', '高程'),
    ('history/元年前/洋能峰值时代/3620_总览.md:98,124', '星银山脉向北约 340 km = 飑髓发现地',
     f'≈ {340 / KM:.0f} px；与飑髓空难文档联动', '城际距离'),
    ('history/元年前/洋能峰值时代/3620_总览.md:125,173', '海平面上升 20 米', '高程，保留', '高程'),
    ('history/元年前/洋能峰值时代/3620_总览.md:126', '洛水泽最深达 113 米的盆地', '高程，保留', '高程'),
    ('history/元年前/沉沦战争/0003_北境裂谷.md:18,32', '战壕相距 700 米；裂谷 400 m – 1 km',
     f'≈ {700 / KM:.1f} px；{400 / KM:.1f}–{1000 / KM:.1f} px', '战术尺度'),
    ('history/元年前/沉沦战争/0005_第一次沉沦爆发.md:32-34', '魔力扩散半径约 40 m / 120 m',
     f'≈ {40 / KM:.1f} px / {120 / KM:.1f} px（地图上无法表现）', '战术尺度'),
    ('City/雾城/基础档案.md:24,42,44、承明大陆.md:68', '西迁约 240 km', f'≈ {240 / KM:.0f} px', '城际距离'),
    ('City/望城/基础档案.md:32', '距西侧海岸约 400 公里', f'≈ {400 / KM:.0f} px', '城际距离'),
    ('City/望城/基础档案.md:49', '白虹城在南侧二百八十公里外', f'≈ {280 / KM:.0f} px；需与云梦泽条目互校', '城际距离'),
    ('City/海渊城/基础档案.md:46', '星月湾「北偏西约 1550km，再折向东约 400km」',
     f'≈ {1550 / KM:.0f} px + {400 / KM:.0f} px；需在新图上验证可达', '城际距离'),
    ('City/海渊城/基础档案.md:47', '距最近大陆海岸线约 900 km', f'≈ {900 / KM:.0f} px', '城际距离'),
    ('City/海渊城/基础档案.md:37,110；饮食.md:8,53；KOU/总览.md:42；科考船队.md:25',
     '「一千五百多公里」共 6 处', '统一按新图实测值改写，避免 6 处各写各的', '城际距离'),
    ('City/海渊城/景观/岛屿区划.md:28,50', '岛间距 100–400 m；桥梁数十米–2 km；南弦桥 1.6 km',
     f'岛间距 {100 / KM:.2f}–{400 / KM:.2f} px；南弦桥 {1.6 / KM:.3f} px（不可见）', '城市尺度'),
    ('City/海渊城/机构/海渊城海洋大学/深渊研究所/总览.md:27', '10 km 内海床降至 4000 m',
     f'≈ {10 / KM:.1f} px 水平距离', '城市尺度'),
    ('City/昭明京/机构/雷云科技昭明京园区（在建）.md:98', '距长宁 15 km / 距承天 25 km',
     f'≈ {15 / KM:.1f} px / {25 / KM:.1f} px', '城市尺度'),
    ('Character/望舒/经历.md:59,103；朔夜/经历.md:156,198；望舒/基础档案.md:41；望舒/能力与习惯.md:6',
     '望城郊外 / 东偏北约 50 公里裂隙', f'≈ {50 / KM:.0f} px；同时要满足「望城距西海岸 400 km」', '城际距离'),
    ('Character/望舒/经历.md:29；history/元年前/0340_梦台.md:49', '裂隙锚定地月 L2 点',
     '与地图比例尺无关；但 38万+5万 km 与「六百万千米」需作者裁定', '地外'),
    ('基础/宇宙/本地泡/基础设定.md:8', '7 颗恒星散布在 4–115 光年', '与行星地图无关', '地外'),
    ('基础/时分复用.md:19,45、亚空间志.md:136', '数万亿光年 / 数百万公里', '亚空间尺度，与行星地图无关', '地外'),
    ('基础/宇宙/本地泡/基础设定.md:12', '7 颗恒星中 6 颗肉眼可见', '需与夜空设定一致，与地图无关', '地外'),
]
for i, (src, old, new, typ) in enumerate(items, start=1):
    ws3.write(i, 0, i, CELL)
    ws3.write(i, 1, src, CELL)
    ws3.write(i, 2, old, CELL)
    ws3.write(i, 3, new, CELL)
    ws3.write(i, 4, typ, CELL)

# ---------------- 比例尺尺 ----------------
ws4 = wb.add_worksheet('比例尺尺')
ws4.set_column('A:A', 18)
ws4.set_column('B:B', 18)
ws4.set_column('C:C', 18)
ws4.write(0, 0, '像素长度', HEAD)
ws4.write(0, 1, '对应公里', HEAD)
ws4.write(0, 2, '对应米', HEAD)
steps = [1, 10, 50, 100, 200, 500, 1000, 2000, 3000, 5000, 8000, 10000, 12000]
for i, px in enumerate(steps, start=1):
    ws4.write(i, 0, px, NUM)
    ws4.write(i, 1, px * KM, DEC)
    ws4.write(i, 2, px * KM * 1000, NUM)

ws4.write(0, 4, '目标公里', HEAD)
ws4.write(0, 5, '对应像素', HEAD)
targets = [1, 5, 10, 50, 100, 200, 240, 280, 340, 400, 500, 900, 1000, 1200, 1500, 1550, 2000, 3000, 5000, 10000]
for i, km in enumerate(targets, start=1):
    ws4.write(i, 4, km, NUM)
    ws4.write(i, 5, km / KM, DEC)

wb.close()
print('written 地图比例尺标定.xlsx')
