# 胖毛 7 姿勢（Gemini 生的綠底一整張）→ 去背、切開、存成 img/fatmao-<姿勢>.webp
#
# 用法（在 fatmao 資料夾裡跑）：
#   python tools/切胖毛.py                          用 art/胖毛7姿勢_原圖.jpg
#   python tools/切胖毛.py art/別張.png             換一張原圖（排法一樣：上排 4、下排 3）
#   python tools/切胖毛.py art/胖毛放屁3姿勢_原圖.jpg fartShy,fartSmug,fartTail
#                                                   第二個參數＝姿勢名稱（由上到下、由左到右），一排三張也可以
#
# 做什麼：
#   1. 綠色越多越透明，邊緣的綠色反光拿掉（跟擼貓拆彈的 去綠幕.py 一樣）
#   2. 大塊的＝一隻胖毛；小塊的（飛出來的飼料）跟著離它最近的那隻走
#   3. 由上到下、由左到右排好，照 ORDER 對到姿勢
#   4. 裁到圖案大小、最長邊縮到 SIZE，存 webp；印出寬高比給遊戲用
#   5. 寫 dev/胖毛預覽.jpg（深色底）檢查有沒有去乾淨
import os, sys
import numpy as np, cv2
from PIL import Image

ORDER = sys.argv[2].split(',') if len(sys.argv) > 2 else ['lie', 'fly', 'sit', 'eat', 'sleep', 'box', 'float']   # 上排左→右，再下排左→右
SIZE = 420

src = sys.argv[1] if len(sys.argv) > 1 else 'art/胖毛7姿勢_原圖.jpg'
im = Image.open(src).convert('RGB')
rgb = np.asarray(im).astype(np.float32)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
green = g - np.maximum(r, b)
alpha = 1 - np.clip((green - 40) / 80, 0, 1)
g2 = np.minimum(g, np.maximum(r, b))
rgb = np.dstack([r, g2, b])

solid = (alpha > 0.5).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(solid, 8)
areas = stats[1:, cv2.CC_STAT_AREA]
big = areas.max()
bigs = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= big * 0.15]
if len(bigs) != len(ORDER):
    sys.exit(f'找到 {len(bigs)} 隻，應該要 {len(ORDER)} 隻：原圖可能黏在一起或多畫了，請重生一張')

# 排序：先分上下排（中心 y 跟第一隻差超過圖高 1/5 就算下一排），再由左到右
bigs.sort(key=lambda i: cent[i][1])
rows, cur = [], [bigs[0]]
for i in bigs[1:]:
    if cent[i][1] - cent[cur[0]][1] > im.height / 5: rows.append(cur); cur = [i]
    else: cur.append(i)
rows.append(cur)
ordered = [i for row in rows for i in sorted(row, key=lambda i: cent[i][0])]

# 小塊跟最近的大塊（雜點太小的直接丟掉）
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
    dst = f'img/fatmao-{name}.webp'
    out.save(dst, 'WEBP', quality=85, method=6)
    outs.append(out)
    print(f'{name:6s} {out.width}x{out.height}  寬/高={out.width / out.height:.2f}  {os.path.getsize(dst) / 1024:.1f} KB')

# 預覽：深色底排一排
W = sum(o.width for o in outs) + 20 * (len(outs) + 1); H = max(o.height for o in outs) + 40
prev = Image.new('RGBA', (W, H), (40, 40, 40, 255)); x = 20
for o in outs: prev.alpha_composite(o, (x, H - 20 - o.height)); x += o.width + 20
prev.convert('RGB').save('dev/胖毛預覽.jpg', quality=85)
print('預覽：dev/胖毛預覽.jpg')
