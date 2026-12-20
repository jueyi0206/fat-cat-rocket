# 從 lumao/tools/做封面.py 複製改字（胖毛飛彈）
# 官網「小遊戲」頁的封面（800×800），版型跟《貓貓保衛戰》《南極大冒險》一樣：
# 上面大標題＋「日日暖暖中途貓窩」＋一句介紹＋關卡數／免安裝＋網址，下面是插圖。
#
# 用法（在 fatmao 資料夾裡跑）：python tools/做封面.py
# 插圖：art/封面插圖_原圖.png（Gemini 生的，上面 35% 留白放字）
# 產出：img/cover.jpg（遊戲分享預覽也用這張）
from PIL import Image, ImageDraw, ImageFont

import os
# 2026-12-20 胖毛去彩虹橋：有紀念版插圖（飛向彩虹）就用紀念版，沒有就先用原本的
ART = next((p for p in ('art/封面插圖_紀念版.png', 'art/封面插圖_紀念版.jpg', 'art/封面插圖_紀念版.jpeg') if os.path.exists(p)), 'art/封面插圖_原圖.jpg')
MEMORIAL = '胖毛已是彩虹橋小天使・永遠是日日暖暖的一份子'   # 底部紀念文字條；改成 '' 就不加
OUT = 'img/cover.jpg'
FONT = r'E:/日日暖暖官網/assets/fonts/NotoSansTC-VF.ttf'   # 思源黑體（可變字重），官網用的同一套
S = 800

TITLE = '胖毛飛彈：蹬牆大作戰'
SUB = '日日暖暖中途貓窩'   # 2026-12-02 跟官網的正式名稱統一（原本寫「日日暖暖貓之窩」）
DESC = ['雙腳往牆上一蹬，看胖毛能飛多遠！', '撞飛紙箱和飼料碗，目標破萬公尺。']
INFO = '點兩下就發射  •  手機電腦都能玩  •  免安裝'
URL = 'jueyi0206.github.io/fat-cat-rocket'

INK, SOFT, ORANGE, OUTLINE = (59, 42, 30), (96, 74, 58), (240, 122, 63), (74, 42, 20)


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def center(d, y, text, f, fill, **kw):
    w = d.textlength(text, font=f)
    d.text(((S - w) / 2, y), text, font=f, fill=fill, **kw)


img = Image.open(ART).convert('RGB').resize((S, S), Image.LANCZOS)
SHIFT = 48 if '紀念版' in ART else 0   # 紀念版插圖的光環比較高，會壓到網址那行，整張往下移；上面空出來的用最上面一排的顏色補
if SHIFT:
    moved = Image.new('RGB', (S, S))
    moved.paste(img.crop((0, 0, S, 1)).resize((S, SHIFT)), (0, 0))
    moved.paste(img.crop((0, 0, S, S - SHIFT)), (0, SHIFT))
    img = moved
d = ImageDraw.Draw(img)
center(d, 20, TITLE, font(60, 900), ORANGE, stroke_width=6, stroke_fill=OUTLINE)   # 橘字＋深咖啡粗描邊，跟另外兩張一樣
center(d, 104, SUB, font(24, 700), SOFT)
for i, line in enumerate(DESC):
    center(d, 144 + i * 30, line, font(22, 500), SOFT)
center(d, 210, INFO, font(19, 700), INK)
center(d, 236, URL, font(19, 600), (228, 137, 45))

if MEMORIAL:   # 底部一條半透明奶油色帶子＋左邊一個小彩虹（字型沒有 🌈 表情符號，所以用畫的）
    H, PAD = 46, 18
    f = font(21, 700)
    tw = d.textlength(MEMORIAL, font=f)
    bw = tw + 44 + PAD * 2
    x0, y0 = (S - bw) / 2, S - H - 14
    band = Image.new('RGBA', (S, S), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
    bd.rounded_rectangle((x0, y0, x0 + bw, y0 + H), radius=H // 2, fill=(255, 248, 236, 235), outline=(232, 190, 150, 255), width=2)
    img.paste(Image.alpha_composite(img.convert('RGBA'), band).convert('RGB'))
    d = ImageDraw.Draw(img)
    cx, cy = x0 + PAD + 17, y0 + H / 2 + 9   # 小彩虹：六道同心半圓
    for i, c in enumerate([(235, 87, 87), (242, 153, 74), (242, 201, 76), (111, 191, 115), (86, 156, 214), (155, 110, 200)]):
        r = 17 - i * 2.4
        d.arc((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=c, width=3)
    d.text((x0 + PAD + 44, y0 + (H - 21) / 2 - 3), MEMORIAL, font=f, fill=SOFT)

img.save(OUT, quality=88)
print(OUT, img.size)
