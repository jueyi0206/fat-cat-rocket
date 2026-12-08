# 沿路地標（Gemini 生的「洋紅底」一整張，2 排 × 3 個）→ 去背、切開、存成 img/lm-<名稱>.webp
# 從 切屁雲.py 改的。
#
# 用法（在 fatmao 資料夾裡跑）：
#   python tools/切地標.py art/地標A_原圖.jpg t85,lotus,harborbridge,chihkan,alishan,opera
#
# 地標有綠色（樹、龍宮、海草），所以用洋紅底。白色貼紙邊圍起來的「裡面」一律不透明、不扣顏色，
# 這樣荷花、珊瑚這些小小的粉紅色才不會被當成背景挖掉。
#
# 做什麼：
#   1. 綠色越多越透明，邊緣的綠色反光拿掉（跟擼貓拆彈的 去綠幕.py 一樣）
#   2. 大塊的＝一朵屁雲；小塊的（旁邊的小氣泡）跟著離它最近的那朵走
#   3. 由上到下、由左到右排好，照 ORDER 對到姿勢
#   4. 裁到圖案大小、最長邊縮到 SIZE，存 webp；印出寬高比給遊戲用
#   5. 寫 dev/屁雲預覽.jpg（深色底）檢查有沒有去乾淨
import os, sys
import numpy as np, cv2
from PIL import Image

src = sys.argv[1]
ORDER = sys.argv[2].split(',')   # 上排左→右，再下排左→右
SIZE = 400
im = Image.open(src).convert('RGB')
rgb = np.asarray(im).astype(np.float32)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
mag = np.minimum(r, b) - g                      # 洋紅＝紅、藍都高，綠低
alpha = 1 - np.clip((mag - 40) / 80, 0, 1)
spill = np.clip(np.minimum(r, b) - g, 0, None)   # 邊緣的洋紅反光：紅、藍一起扣掉（黃、白、棕的藍或紅不比綠高，不受影響）
rgb0 = rgb.copy()
rgb = np.dstack([r - spill, g, b - spill])

# 改成白色屁雲（用戶 2026-12-08：屁改白色就好）：亮的地方（雲身、臭臭線、貼紙白邊）去掉顏色再提亮，深色描邊維持原本的深棕色
WHITE = False
if WHITE:
    lum = rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11
    grey = 255 - (255 - lum) * 0.55                       # 越亮越接近白，陰影留一點淡灰
    k = np.clip((lum - 90) / 60, 0, 1)[..., None]         # 亮度 90 以下（描邊）不動，150 以上全換
    rgb = rgb * (1 - k) + np.dstack([grey, grey, grey + 4]) * k

solid = (alpha > 0.5).astype(np.uint8)
# 填洞：從四邊灌水灌得到的洋紅才是背景，貼紙裡面被圍住的（粉紅荷花、珊瑚）算圖案
bg = (1 - solid).copy(); ff = np.zeros((bg.shape[0] + 2, bg.shape[1] + 2), np.uint8)
outside = bg.copy()
for x0, y0 in [(0, 0), (bg.shape[1] - 1, 0), (0, bg.shape[0] - 1), (bg.shape[1] - 1, bg.shape[0] - 1)]:
    if outside[y0, x0] == 1: cv2.floodFill(outside, ff, (x0, y0), 2)
inside = (outside != 2) & (solid == 0) & (mag < 150)   # 被圍住但還是正洋紅色（水花縫隙）的，照樣當背景
inside = cv2.erode(inside.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)   # 邊緣留給原本的去背
alpha[inside] = 1; rgb[inside] = rgb0[inside]
solid = (alpha > 0.5).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(solid, 8)
areas = stats[1:, cv2.CC_STAT_AREA]
big = areas.max()
bigs = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= big * 0.15]
if len(bigs) != len(ORDER):
    sys.exit(f'找到 {len(bigs)} 個，應該要 {len(ORDER)} 個：原圖可能黏在一起或多畫了，請重生一張')

# 排序：先分上下排（中心 y 跟第一隻差超過圖高 1/5 就算下一排），再由左到右
bigs.sort(key=lambda i: cent[i][1])
rows, cur = [], [bigs[0]]
for i in bigs[1:]:
    if cent[i][1] - cent[cur[0]][1] > im.height / 5: rows.append(cur); cur = [i]
    else: cur.append(i)
rows.append(cur)
ordered = [i for row in rows for i in sorted(row, key=lambda i: cent[i][0])]

# 小塊（小氣泡）跟最近的大塊（雜點太小的直接丟掉）
owner = {i: i for i in ordered}
for i in range(1, n):
    if i in owner or stats[i, cv2.CC_STAT_AREA] < 30: continue
    owner[i] = min(ordered, key=lambda j: (cent[i][0] - cent[j][0]) ** 2 + (cent[i][1] - cent[j][1]) ** 2)

os.makedirs('img', exist_ok=True); os.makedirs('dev', exist_ok=True)
outs = []
for name, idx in zip(ORDER, ordered):
    m = np.isin(lab, [k for k, v in owner.items() if v == idx]).astype(np.uint8)
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))          # 半透明邊緣跟著走
    a = alpha * m
    out = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
    box = out.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
    out = out.crop(box)
    out.thumbnail((SIZE, SIZE), Image.LANCZOS)
    dst = f'img/lm-{name}.webp'
    out.save(dst, 'WEBP', quality=85, method=6)
    outs.append(out)
    print(f'{name:6s} {out.width}x{out.height}  寬/高={out.width / out.height:.2f}  {os.path.getsize(dst) / 1024:.1f} KB')

# 預覽：深色底排一排
W = sum(o.width for o in outs) + 20 * (len(outs) + 1); H = max(o.height for o in outs) + 40
prev = Image.new('RGBA', (W, H), (40, 40, 40, 255)); x = 20
for o in outs: prev.alpha_composite(o, (x, H - 20 - o.height)); x += o.width + 20
pv = 'dev/地標預覽_' + os.path.basename(src).split('_')[0] + '.jpg'
prev.convert('RGB').save(pv, quality=85)
print('預覽：' + pv)
