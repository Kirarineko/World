"""按方案B（总面积 98,201,000 km² 锁定、配比随新图）重算待改数值。"""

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
KM = B['km_per_px']          # 1.877000 km/px
KM2 = B['km2_per_px']        # 3.523129 km²/px

wb = xlsxwriter.Workbook(r'C:\Users\Kirar\Documents\World\地图比例尺标定.xlsx')

TITLE = wb.add_format({'bold': True, 'font_size': 14, 'font_color': '#1F3864'})
HEAD = wb.add_format({'bold': True, 'bg_color': '#D9E2F3', 'border': 1, 'align': 'center',
                      'valign': 'vcenter', 'text_wrap': True})
CELL = wb.add_format({'border': 1, 'valign': 'vcenter'})
WRAP = wb.add_format({'border': 1, 'valign': 'top', 'text_wrap': True})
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
BAD = wb.add_format({'border': 1, 'valign': 'top', 'text_wrap': True, 'bg_color': '#FFC7CE'})
GOOD = wb.add_format({'border': 1, 'valign': 'top', 'text_wrap': True, 'bg_color': '#C6EFCE'})
WARN = wb.add_format({'border': 1, 'valign': 'top', 'text_wrap': True, 'bg_color': '#FFEB9C'})

# ---------------- 比例尺总表 ----------------
ws = wb.add_worksheet('比例尺总表')
ws.set_column('A:A', 14)
ws.set_column('B:C', 16)
ws.set_column('D:D', 22)
ws.set_column('E:E', 20)
ws.set_column('F:G', 18)
ws.set_column('H:H', 20)

ws.merge_range('A1:H1', '《青空归处：心火长明》新世界地图 · 比例尺标定表（方案B定稿）', TITLE)
ws.merge_range('A2:H2', '源图：C:\\Users\\Kirar\\Pictures\\NewWorldmap.png（15000×7500 px, RGBA）'
                        '　判定口径：alpha ≥ 128 视为陆地　总面积锁定：98,201,000 km²', NOTE)

row = 3
ws.write(row, 0, '全图陆地像素', HEAD)
ws.write(row, 1, TOTAL_PX, KEYNUM)
ws.write(row, 2, '锁定总面积（km²）', HEAD)
ws.write(row, 3, TOTAL_AREA, KEYNUM)
ws.write(row, 4, '每像素面积（km²）', HEAD)
ws.write(row, 5, KM2, DEC)
ws.write(row, 6, '每像素边长（m）', HEAD)
ws.write(row, 7, KM * 1000, DEC)

row += 1
ws.write(row, 0, '比例尺', HEAD)
ws.merge_range(row, 1, row, 2, f'1 px = {KM:.4f} km', KEY)
ws.write(row, 3, '1000 px', HEAD)
ws.write(row, 4, 1000 * KM, NUM)
ws.write(row, 5, '5000 px', HEAD)
ws.write(row, 6, 5000 * KM, NUM)
ws.write(row, 7, '（km）', CELL)

row += 2
headers = ['大陆', '陆地像素', '像素占比', '原设定面积 km²', '新面积 km²', '变化', '新占比', '说明']
for c, h in enumerate(headers):
    ws.write(row, c, h, HEAD)
row += 1
notes = {
    '承明大陆': '原为基准大陆，新图占比下降',
    '离火大陆': '基本持平',
    '北星洲': '刻意加大：原设定面积过小',
    '南溟洲': '新图占比最高',
}
for name in ['承明大陆', '离火大陆', '北星洲', '南溟洲']:
    ws.write(row, 0, name, CELL)
    ws.write(row, 1, PA[name], NUM)
    ws.write(row, 2, PA[name] / TOTAL_PX, PCT)
    ws.write(row, 3, A[name]['area'], NUM)
    ws.write(row, 4, B['areas'][name], NUM)
    ws.write(row, 5, B['areas'][name] / A[name]['area'] - 1, PCT)
    ws.write(row, 6, B['areas'][name] / TOTAL_AREA, PCT)
    ws.write(row, 7, notes[name], CELL)
    row += 1
ws.write(row, 0, '合计', KEY)
ws.write(row, 1, TOTAL_PX, KEYNUM)
ws.write(row, 2, 1.0, PCT)
ws.write(row, 3, TOTAL_AREA, KEYNUM)
ws.write(row, 4, TOTAL_AREA, KEYNUM)
ws.write(row, 5, 0, PCT)
ws.write(row, 6, 1.0, PCT)
ws.write(row, 7, '总面积不变', CELL)

row += 2
ws.merge_range(row, 0, row, 7,
               '定稿口径：总面积锁定 98,201,000 km²，四大陆配比以新图实际像素为准，全图唯一比例尺。'
               '北星洲加大是有意为之，承明大陆相应缩小、南溟洲略增。', NOTE)

row += 2
ws.merge_range(row, 0, row, 7, '抗锯齿阈值敏感性（同一总面积下比例尺波动 < 0.25%）', HEAD)
row += 1
for t, px, s in [(1, 27929107, 1.875122), (64, 27896144, 1.876229), (128, 27873231, 1.877000),
                 (192, 27845235, 1.877943), (250, 27790548, 1.879790)]:
    ws.write(row, 0, f'alpha ≥ {t}', CELL)
    ws.write(row, 1, px, NUM)
    ws.write(row, 2, s, DEC6)
    ws.write(row, 3, s * 1000, DEC)
    row += 1

# ---------------- 大陆面积同步 ----------------
ws5 = wb.add_worksheet('大陆面积同步')
ws5.set_column('A:A', 46)
ws5.set_column('B:B', 26)
ws5.set_column('C:C', 26)
ws5.set_column('D:D', 40)
for c, h in enumerate(['文件:行', '原值', '新值', '备注']):
    ws5.write(0, c, h, HEAD)
rows = [
    ('基础/宇宙/本地泡/地理/总览.md:11', '承明大陆 38,400,000 km²',
     '33,921,000 km²', '面积列同步；位置列「基准」不变'),
    ('基础/宇宙/本地泡/地理/总览.md:12', '离火大陆 19,630,000 km²',
     '19,254,000 km²', ''),
    ('基础/宇宙/本地泡/地理/总览.md:13', '南溟洲 35,720,000 km²',
     '38,291,000 km²', ''),
    ('基础/宇宙/本地泡/地理/总览.md:14', '北星洲 4,451,000 km²',
     '6,736,000 km²', '北星洲已加大，需同步'),
    ('基础/宇宙/本地泡/地理/总览.md:14', '北星洲「离火东北角」',
     '保留或改为「离火东北方」', '方位词本身与新图是否吻合待你确认'),
    ('基础/宇宙/本地泡/地理/南溟洲.md:5', '面积约 35,720,000 km²', '38,291,000 km²',
     '同时「仅次于承明大陆的第二大陆块」需改写为「面积第一」'),
    ('基础/宇宙/本地泡/地理/南溟洲/文化分布.md:3', '面积达 35,720,000 km²',
     '38,291,000 km²', '同上，含「第二大陆块」表述'),
    ('基础/宇宙/本地泡/地理/离火大陆/文化分布.md:3', '面积约 19,630,000 km²',
     '19,254,000 km²', ''),
    ('基础/宇宙/本地泡/地理/北星洲/文化分布.md:3', '面积最小的大陆（约 4,451,000 km²）',
     '6,736,000 km²；仍是最小大陆', '「最小」仍成立（承明 33.9M）'),
    ('基础/宇宙/本地泡/地理/北星洲.md:5', '最小的大陆', '仍成立，但建议补一句面积',
     '北星洲与承明已不是同一量级'),
    ('基础/宇宙/本地泡/地理/承明大陆.md:80', '承明大陆总人口约 11.8 亿',
     '保留；但人口密度随面积下降需复核', '面积缩小 11.66%，密度上升约 13%'),
    ('基础/宇宙/本地泡/地理/总览.md:5', '全球约 36 亿人', '保留', '与四大陆人口合计一致即可'),
]
for i, (src, old, new, note) in enumerate(rows, start=1):
    ws5.write(i, 0, src, CELL)
    ws5.write(i, 1, old, WRAP)
    ws5.write(i, 2, new, WRAP)
    ws5.write(i, 3, note, WRAP)

# ---------------- 距离待改 ----------------
ws3 = wb.add_worksheet('距离待改')
ws3.set_column('A:A', 6)
ws3.set_column('B:B', 40)
ws3.set_column('C:C', 30)
ws3.set_column('D:D', 14)
ws3.set_column('E:E', 34)
ws3.set_column('F:F', 12)
for c, h in enumerate(['序号', '来源文件:行', '原值', '新值（像素）', '新值（公里）', '类型']):
    ws3.write(0, c, h, HEAD)


def p(km):
    return round(km / KM)


items = [
    ('基础/宇宙/本地泡/地理/承明大陆/云梦泽.md:91', '望城东北侧约 400 km', 400, '云梦泽→望城'),
    ('City/望城/基础档案.md:32', '距西侧海岸约 400 公里', 400, '望城→西海岸'),
    ('City/望城/基础档案.md:49', '白虹城在南侧二百八十公里外', 280, '望城→白虹城'),
    ('City/雾城/基础档案.md:24,42,44、承明大陆.md:68', '西迁约 240 km', 240, '雾城新旧城'),
    ('history/元年前/洋能峰值时代/3620_总览.md:98,124', '星银山脉向北约 340 km = 飑髓发现地', 340, '星银山脉→空难点'),
    ('基础/宇宙/本地泡/地理/篷瀛群岛.md:66、3500_篷瀛.md:36,110、3620_总览.md:133',
     '裂隙位于群岛东北侧约 120 余千米', 120, '篷瀛→裂隙'),
    ('基础/宇宙/本地泡/地理/篷瀛群岛.md:13、总览.md:29、南溟洲.md:24', '距南溟洲海岸约千余千米', 1000,
     '篷瀛→南溟洲'),
    ('City/海渊城/基础档案.md:47', '距最近大陆海岸线约 900 km', 900, '海渊城→大陆'),
    ('City/海渊城/基础档案.md:46', '星月湾「北偏西约 1550km，再折向东约 400km」', 1550, '海渊城→星月湾（需新图实测）'),
    ('City/海渊城/基础档案.md:110；饮食.md:8,53；KOU/总览.md:42；科考船队.md:25',
     '「一千五百多公里」共 6 处', 1550, '统一改写，勿各写各的'),
    ('Character/望舒/经历.md:59,103；朔夜/经历.md:156,198；望舒/基础档案.md:41；望舒/能力与习惯.md:6',
     '望城郊外/东偏北约 50 公里裂隙', 50, '望城→补给洞'),
    ('City/昭明京/机构/雷云科技昭明京园区（在建）.md:98', '距长宁机场 15 km', 15, '园区→机场'),
    ('City/昭明京/机构/雷云科技昭明京园区（在建）.md:98', '距承天机场 25 km', 25, '园区→机场'),
    ('基础/宇宙/本地泡/地理/北星洲/文化分布.md:76', '过渡腹地宽约 200 公里', 200, '北星洲内部'),
    ('基础/宇宙/本地泡/地理/交通.md:78-82', '出行分界 500 / 1500 km', 500, '阈值本身不变'),
]
for i, (src, old, km, typ) in enumerate(items, start=1):
    ws3.write(i, 0, i, CELL)
    ws3.write(i, 1, src, CELL)
    ws3.write(i, 2, old, WRAP)
    ws3.write(i, 3, p(km), NUM)
    ws3.write(i, 4, f'{km} km', CELL)
    ws3.write(i, 5, typ, CELL)
r = len(items) + 2
ws3.merge_range(r, 0, r, 5,
                '新值列 = 原公里数 ÷ 1.877（四舍五入）。改图时把地标放到「相隔这么多像素」的位置即可，'
                '公里数本身尽量不动，这样剧情与运输设定不需要改。', NOTE)

# ---------------- 不需改 ----------------
ws6 = wb.add_worksheet('不需改')
ws6.set_column('A:A', 44)
ws6.set_column('B:B', 30)
ws6.set_column('C:C', 46)
for c, h in enumerate(['文件:行', '数值', '理由']):
    ws6.write(0, c, h, HEAD)
keep = [
    ('基础/宇宙/本地泡/地理/承明大陆/云梦泽.md:13', '海拔 −36～65 m，均水面 −28 m', '高程，与水平比例尺无关'),
    ('基础/宇宙/本地泡/地理/承明大陆.md:26', '东部丘陵高 200–1000 米', '高程'),
    ('基础/宇宙/本地泡/地理/南溟洲.md:21、文化分布.md:82', '冰盖厚数千米、海拔 3000 米以上', '高程'),
    ('基础/宇宙/本地泡/地理/离火大陆/文化分布.md:91', '沙尘暴高达千米', '高程'),
    ('history/元年前/洋能峰值时代/3620_总览.md:125,173', '海平面上升 20 米', '高程'),
    ('history/元年前/洋能峰值时代/3620_总览.md:126', '洛水泽最深 113 米', '高程'),
    ('基础/宇宙/本地泡/地理/交通.md:21,32', '高铁 320 km/h；普铁 100–200 km/h', '速度，与比例尺无关'),
    ('history/元年前/沉沦战争/0003_北境裂谷.md:18,32', '战壕相距 700 米；裂谷 400 m–1 km',
     f'战术尺度（{p(0.7)} px），图上不表现'),
    ('history/元年前/沉沦战争/0005_第一次沉沦爆发.md:32-34', '魔力扩散半径 40 m / 120 m',
     f'战术尺度（{round(0.04 / KM, 3)} px），图上不表现'),
    ('City/海渊城/景观/岛屿区划.md:28,50', '岛间距 100–400 m；南弦桥 1.6 km', '城市尺度，图上不表现'),
    ('City/海渊城/机构/海渊城海洋大学/深渊研究所/总览.md:27', '10 km 内降至 4000 m', '城市尺度'),
    ('Character/望舒/经历.md:29、0340_梦台.md:49', '裂隙锚定地月 L2 点', '地外几何，与行星地图无关'),
    ('Character/望舒/经历.md:73、朔夜/经历.md:168', '38 万 + 5 万公里', '地外；但与「六百万千米」冲突，需单独裁定'),
    ('基础/宇宙/本地泡/基础设定.md:8', '7 颗恒星散布 4–115 光年', '地外'),
    ('基础/时分复用.md:19,45、亚空间志.md:136', '数万亿光年 / 数百万公里', '亚空间尺度'),
]
for i, (src, val, why) in enumerate(keep, start=1):
    ws6.write(i, 0, src, CELL)
    ws6.write(i, 1, val, WRAP)
    ws6.write(i, 2, why, WRAP)

# ---------------- 比例尺尺 ----------------
ws4 = wb.add_worksheet('比例尺尺')
ws4.set_column('A:A', 18)
ws4.set_column('B:B', 18)
ws4.set_column('C:C', 18)
ws4.write(0, 0, '像素长度', HEAD)
ws4.write(0, 1, '对应公里', HEAD)
ws4.write(0, 2, '对应米', HEAD)
ws4.write(0, 4, '目标公里', HEAD)
ws4.write(0, 5, '对应像素', HEAD)
steps = [1, 10, 50, 100, 200, 500, 1000, 2000, 3000, 5000, 8000, 10000, 12000]
for i, px in enumerate(steps, start=1):
    ws4.write(i, 0, px, NUM)
    ws4.write(i, 1, px * KM, DEC)
    ws4.write(i, 2, px * KM * 1000, NUM)
targets = [1, 5, 10, 50, 100, 200, 240, 280, 340, 400, 500, 900, 1000, 1200, 1500, 1550, 2000, 3000, 5000, 10000]
for i, km in enumerate(targets, start=1):
    ws4.write(i, 4, km, NUM)
    ws4.write(i, 5, km / KM, DEC)

# ---------------- 离岛清单 ----------------
ws2 = wb.add_worksheet('离岛清单')
ws2.set_column('A:A', 8)
ws2.set_column('B:B', 12)
ws2.set_column('C:C', 10)
ws2.set_column('D:G', 12)
ws2.set_column('H:H', 16)
ws2.set_column('I:I', 16)
for c, h in enumerate(['连通域', '像素', '归属', '中心X', '中心Y', '等效边长 km', '面积 km²', '范围 X', '范围 Y']):
    ws2.write(0, c, h, HEAD)
for i, isl in enumerate(R['islands'], start=1):
    ws2.write(i, 0, isl['root'], CELL)
    ws2.write(i, 1, isl['px'], NUM)
    ws2.write(i, 2, isl['owner'], CELL)
    ws2.write(i, 3, isl['cx'], NUM)
    ws2.write(i, 4, isl['cy'], NUM)
    ws2.write(i, 5, (isl['px'] ** 0.5) * KM, DEC)
    ws2.write(i, 6, isl['px'] * KM2, NUM)
    ws2.write(i, 7, f"{isl['x0']}–{isl['x1']}", CELL)
    ws2.write(i, 8, f"{isl['y0']}–{isl['y1']}", CELL)

wb.close()
print('updated 地图比例尺标定.xlsx')
print(f'scale {KM:.6f} km/px, area {KM2:.6f} km²/px')
for n in ['承明大陆', '离火大陆', '北星洲', '南溟洲']:
    print(n, f"{B['areas'][n]:,.0f}", f"{B['areas'][n]/A[n]['area']-1:+.2%}")
