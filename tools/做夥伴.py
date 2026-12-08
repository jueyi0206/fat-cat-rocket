# 貓窩夥伴（神隊友貓拳）的貓 → img/partners/<id>.webp ＋ data/partners.js
#
# 用法（在 fatmao 資料夾裡跑）：python tools/做夥伴.py
#
# 做什麼：
#   1. 讀官網 data/cats.js，只挑 status 是 wait（等家中）的貓；胖毛自己不算，EXCLUDE 裡的也不算
#   2. 照片用擼貓拆彈已經去背好的 lumao/img/cats/sil/<id>.webp（沒有的就跳過）
#   3. 外面加一圈白色貼紙邊（跟胖毛的貼紙風一致），最長邊縮到 SIZE，存 webp
#   4. 寫 data/partners.js（id、名字），遊戲開場讀這份
#   5. 寫 dev/夥伴預覽.jpg 檢查
# 官網有貓送養或新上架，重跑一次就好。
import os, re, json
import numpy as np, cv2
from PIL import Image

SITE_CATS = r'E:\日日暖暖官網\data\cats.js'
SIL = r'E:\日暖宇宙\lumao\img\cats\sil'
SIZE, BORDER = 220, 7          # 輸出最長邊、白邊粗細（px，以原圖大小算）
# 官網還沒更新、但其實已經不是送養中的貓：手動排除（官網改好之後可以拿掉）
EXCLUDE = {
    'qiufeng': '秋楓 2026-12 去當店貓了（用戶告知，官網還寫等家中）',
    'qiumei': '秋妹 2026-12 去當店貓了（用戶告知，官網還寫等家中）',
}

s = open(SITE_CATS, encoding='utf-8').read()
cats = re.findall(r'"id":\s*"([a-z0-9]+)",\s*"name":\s*"([^"]+)",\s*"status":\s*"([a-z]+)"', s)
os.makedirs('img/partners', exist_ok=True); os.makedirs('data', exist_ok=True); os.makedirs('dev', exist_ok=True)
out, thumbs = [], []
for cid, name, status in cats:
    if status != 'wait' or cid == 'panmao': continue
    if cid in EXCLUDE: print(f'排除 {name}：{EXCLUDE[cid]}'); continue
    src = os.path.join(SIL, cid + '.webp')
    if not os.path.exists(src): print(f'跳過 {name}（{cid}）：沒有去背照片'); continue
    im = Image.open(src).convert('RGBA')
    pad = BORDER * 2
    big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2)); big.paste(im, (pad, pad))
    a = np.asarray(big.getchannel('A'))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (BORDER * 2 + 1, BORDER * 2 + 1))
    edge = cv2.GaussianBlur(cv2.dilate((a > 60).astype(np.uint8) * 255, k), (3, 3), 0)
    white = Image.new('RGBA', big.size, (255, 255, 255, 0)); white.putalpha(Image.fromarray(edge))
    white.alpha_composite(big)
    white = white.crop(white.getchannel('A').getbbox())
    white.thumbnail((SIZE, SIZE), Image.LANCZOS)
    white.save(f'img/partners/{cid}.webp', 'WEBP', quality=82, method=6)
    out.append({'id': cid, 'name': name}); thumbs.append(white)

with open('data/partners.js', 'w', encoding='utf-8') as f:
    f.write('// 貓窩夥伴：官網上等家中的貓（tools/做夥伴.py 產生，不要手改；官網有變動就重跑）\n')
    f.write('const PARTNERS = ' + json.dumps(out, ensure_ascii=False) + ';\n')
total = sum(os.path.getsize(f'img/partners/{c["id"]}.webp') for c in out)
print(f'{len(out)} 隻，圖片共 {total / 1024:.0f} KB')

cols = 10; cw = SIZE + 10; rows = (len(thumbs) + cols - 1) // cols
prev = Image.new('RGBA', (cols * cw + 10, rows * cw + 10), (40, 40, 40, 255))
for i, t in enumerate(thumbs): prev.alpha_composite(t, (10 + (i % cols) * cw, 10 + (i // cols) * cw + SIZE - t.height))
prev.convert('RGB').save('dev/夥伴預覽.jpg', quality=80)
