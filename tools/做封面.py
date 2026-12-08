# 從 lumao/tools/做封面.py 複製改字（胖毛飛彈）
# 官網「小遊戲」頁的封面（800×800），版型跟《貓貓保衛戰》《南極大冒險》一樣：
# 上面大標題＋「日日暖暖中途貓窩」＋一句介紹＋關卡數／免安裝＋網址，下面是插圖。
#
# 用法（在 fatmao 資料夾裡跑）：python tools/做封面.py
# 插圖：art/封面插圖_原圖.png（Gemini 生的，上面 35% 留白放字）
# 產出：img/cover.jpg（遊戲分享預覽也用這張）
from PIL import Image, ImageDraw, ImageFont

ART = 'art/封面插圖_原圖.jpg'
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
d = ImageDraw.Draw(img)
center(d, 20, TITLE, font(60, 900), ORANGE, stroke_width=6, stroke_fill=OUTLINE)   # 橘字＋深咖啡粗描邊，跟另外兩張一樣
center(d, 104, SUB, font(24, 700), SOFT)
for i, line in enumerate(DESC):
    center(d, 144 + i * 30, line, font(22, 500), SOFT)
center(d, 210, INFO, font(19, 700), INK)
center(d, 236, URL, font(19, 600), (228, 137, 45))
img.save(OUT, quality=88)
print(OUT, img.size)
