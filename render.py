#!/usr/bin/env python3
# news-image-20261206 v2 渲染器：晚间定局版，1200x1200，PIL 矢量手绘，确定性输出。
# 事实口径见 NOTE.md；本文件只负责把已核实事实画成一页报纸。
import os
import sys
from PIL import Image, ImageDraw, ImageFont

SS = 2                      # 超采样倍数，画 2400 再缩回 1200 抗锯齿
W, H = 1200, 1200
BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")

PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (176, 42, 30)
TEAL = (15, 107, 110)
NAVY = (31, 58, 95)
AMBER = (192, 122, 18)
GREEN = (46, 125, 50)
GREY = (107, 107, 107)
CARD = (255, 255, 255)
BORDER = (216, 210, 196)
SKY1 = (214, 230, 240)
SKY2 = (250, 226, 190)
NIGHT = (24, 34, 56)
SEA = (64, 116, 150)
SAND = (232, 214, 175)

_fonts = {}


def F(name, size):
    key = (name, size)
    if key not in _fonts:
        path = os.path.join(ASSETS, name)
        _fonts[key] = ImageFont.truetype(path, int(size * SS))
    return _fonts[key]


SANS = "DejaVuSans.ttf"
BOLD = "DejaVuSans-Bold.ttf"
SERIF = "DejaVuSerif-Bold.ttf"


def s(v):
    return int(round(v * SS))


class Ctx:
    def __init__(self):
        self.img = Image.new("RGB", (W * SS, H * SS), PAPER)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rect(self, x, y, w, h, fill=None, outline=None, width=1, radius=0):
        box = [s(x), s(y), s(x + w), s(y + h)]
        if radius:
            self.d.rounded_rectangle(box, radius=s(radius), fill=fill,
                                     outline=outline, width=s(width))
        else:
            self.d.rectangle(box, fill=fill, outline=outline, width=s(width))

    def line(self, x1, y1, x2, y2, fill=INK, width=1):
        self.d.line([s(x1), s(y1), s(x2), s(y2)], fill=fill, width=s(width))

    def poly(self, pts, fill=None, outline=None, width=1):
        p = [(s(x), s(y)) for x, y in pts]
        self.d.polygon(p, fill=fill, outline=outline, width=s(width))

    def ellipse(self, x, y, w, h, fill=None, outline=None, width=1):
        self.d.ellipse([s(x), s(y), s(x + w), s(y + h)], fill=fill,
                       outline=outline, width=s(width))

    def text(self, x, y, t, font, fill=INK, anchor="la", stroke=0, stroke_fill=None):
        self.d.text((s(x), s(y)), t, font=font, fill=fill, anchor=anchor,
                    stroke_width=s(stroke) if stroke else 0, stroke_fill=stroke_fill)

    def tw(self, t, font):
        return self.d.textlength(t, font=font) / SS

    def wrap(self, t, font, maxw):
        words, lines, cur = t.split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.tw(trial, font) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def sky(ctx, x, y, w, h, top=SKY1, bottom=SKY2):
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        ctx.rect(x, y + h * i / steps, w, h / steps + 1, fill=c)


def burst(ctx, cx, cy, r, color=(240, 160, 40)):
    pts = []
    import math
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    ctx.poly(pts, fill=color, outline=RED, width=1.2)
    ctx.ellipse(cx - r * 0.3, cy - r * 0.3, r * 0.6, r * 0.6, fill=(255, 220, 130))


def drone(ctx, cx, cy, r, color=INK):
    ctx.line(cx - r, cy - r * 0.6, cx + r, cy + r * 0.6, fill=color, width=2)
    ctx.line(cx - r, cy + r * 0.6, cx + r, cy - r * 0.6, fill=color, width=2)
    for dx, dy in [(-r, -r * 0.6), (r, -r * 0.6), (-r, r * 0.6), (r, r * 0.6)]:
        ctx.ellipse(cx + dx - 2.5, cy + dy - 2.5, 5, 5, fill=color)
    ctx.rect(cx - 4, cy - 3, 8, 6, fill=color)


def tag_pill(ctx, x, y, label, color):
    f = F(BOLD, 11.5)
    w = ctx.tw(label, f) + 13
    ctx.rect(x, y, w, 18, fill=color, radius=9)
    ctx.text(x + w / 2, y + 3, label, f, fill=(255, 255, 255), anchor="ma")
    return w


TAG_COLORS = {
    "CONFIRMED": GREEN, "REPORTED": NAVY, "OFFICIAL": TEAL,
    "CLAIM": AMBER, "IN PLAY": RED, "PENDING": RED,
}


def card(ctx, x, y, w, h, num, title, body, tag, meta, art_fn, title_size=28, body_size=16):
    ctx.rect(x, y, w, h, fill=CARD, outline=BORDER, width=1.4, radius=8)
    art_h = 94 if h > 220 else 50
    ctx.rect(x + 7, y + 7, w - 14, art_h, fill=SKY1, radius=5)
    art_fn(ctx, x + 7, y + 7, w - 14, art_h)
    ctx.ellipse(x + 13, y + 13, 25, 25, fill=RED)
    ctx.text(x + 25.5, y + 16.5, str(num), F(BOLD, 14.5), fill=(255, 255, 255), anchor="ma")
    ty = y + 7 + art_h + 4
    tf = F(BOLD, title_size)
    for ln in ctx.wrap(title, tf, w - 24)[:2]:
        ctx.text(x + 12, ty, ln, tf)
        ty += title_size * 1.12
    bf = F(SANS, body_size)
    for ln in ctx.wrap(body, bf, w - 24)[:3]:
        ctx.text(x + 12, ty + 2, ln, bf, fill=(50, 50, 50))
        ty += body_size * 1.22
    fy = y + h - 26
    tag_pill(ctx, x + 12, fy, tag, TAG_COLORS.get(tag, NAVY))
    ctx.text(x + w - 12, fy + 3, meta, F(BOLD, 11), fill=GREY, anchor="ra")


# ---------------- 场景图 ----------------

def art_gaza(ctx, x, y, w, h):
    sky(ctx, x, y, w, h, (200, 214, 228), (246, 220, 190))
    # 公寓塔楼群
    for i, (bx, bw, bh) in enumerate([(0.06, 0.16, 0.72), (0.24, 0.2, 0.95), (0.46, 0.15, 0.6), (0.63, 0.18, 0.82), (0.83, 0.13, 0.55)]):
        bx0, bw0, bh0 = x + w * bx, w * bw, h * bh
        ctx.rect(bx0, y + h - bh0, bw0, bh0, fill=(120, 118, 112) if i != 1 else (96, 94, 90))
        for r in range(4):
            for c in range(3):
                ctx.rect(bx0 + 4 + c * (bw0 - 8) / 3, y + h - bh0 + 5 + r * (bh0 - 10) / 4, 5, 6, fill=(240, 230, 190))
    burst(ctx, x + w * 0.34, y + h * 0.3, 26)
    for i in range(4):
        ctx.ellipse(x + w * 0.3 + i * 9, y + h * 0.12 - i * 3, 22, 12, fill=(90, 90, 90, 160))
    ctx.rect(x, y + h - 6, w, 6, fill=(80, 76, 70))


def art_gambia(ctx, x, y, w, h):
    sky(ctx, x, y, w, h)
    ctx.rect(x, y + h * 0.78, w, h * 0.22, fill=SAND)
    # 玻璃珠投票鼓
    dx, dy, dw, dh = x + w * 0.12, y + h * 0.3, w * 0.3, h * 0.48
    ctx.rect(dx, dy, dw, dh, fill=(70, 90, 120), radius=6)
    ctx.rect(dx + 5, dy + 5, dw - 10, dh * 0.4, fill=(200, 220, 235))
    for i in range(14):
        mx = dx + 8 + (i % 5) * (dw - 16) / 4
        my = dy + dh - 12 - (i // 5) * 8
        ctx.ellipse(mx, my, 7, 7, fill=GREEN if i % 3 else (240, 240, 240))
    ctx.rect(dx + dw * 0.3, dy - 8, dw * 0.4, 8, fill=INK)
    # 排队选民剪影
    for i in range(4):
        px = x + w * (0.52 + i * 0.11)
        py = y + h * 0.78
        ctx.ellipse(px - 5, py - 26, 10, 10, fill=INK)
        ctx.rect(px - 5, py - 16, 10, 16, fill=INK)
    # 计票牌
    ctx.rect(x + w * 0.5, y + h * 0.06, w * 0.44, h * 0.36, fill=(255, 255, 255), outline=NAVY, width=1.6)
    ctx.text(x + w * 0.72, y + h * 0.1, "53 / 53", F(BOLD, 16), fill=NAVY, anchor="ma")
    ctx.text(x + w * 0.72, y + h * 0.1 + 19, "COUNTED", F(BOLD, 10), fill=GREY, anchor="ma")


def art_eisenkot(ctx, x, y, w, h):
    ctx.rect(x, y, w, h, fill=(240, 238, 230))
    # Knesset 半圆席位图：120 席 = Eisenkot 47 青 + Netanyahu 46 灰 + UTJ 7 琥珀 + 阿拉伯党 19 绿 + 其他 1
    import math
    cx, cy = x + w / 2, y + h * 0.8
    seats = [TEAL] * 47 + [GREEN] * 19 + [AMBER] * 7 + [(170, 170, 170)] * 46 + [(210, 210, 210)]
    rows = [(0.26, 22), (0.4, 30), (0.54, 34), (0.68, 34)]
    idx = 0
    for rf, n in rows:
        r = h * 1.02 * rf
        for i in range(n):
            ang = math.pi * (1 - i / (n - 1)) if n > 1 else math.pi / 2
            px, py = cx + r * 1.62 * math.cos(ang), cy - r * math.sin(ang)
            ctx.ellipse(px - 3.2, py - 3.2, 6.4, 6.4, fill=seats[idx])
            idx += 1
    ctx.text(cx, cy - 13, "47", F(BOLD, 22), fill=TEAL, anchor="ma")
    ctx.text(cx, y + h - 12, "47 bloc · 19 Arab parties · 7 UTJ · 46 Likud bloc", F(BOLD, 10.5), fill=(80, 80, 80), anchor="ma")


def art_hormuz(ctx, x, y, w, h):
    ctx.rect(x, y, w, h, fill=SEA)
    # 伊朗海岸（上）与阿曼半岛（下）
    ctx.poly([(x, y), (x + w, y), (x + w, y + h * 0.3), (x + w * 0.55, y + h * 0.42), (x + w * 0.2, y + h * 0.36), (x, y + h * 0.45)], fill=SAND)
    ctx.poly([(x, y + h), (x + w, y + h), (x + w, y + h * 0.62), (x + w * 0.6, y + h * 0.55), (x + w * 0.3, y + h * 0.66), (x, y + h * 0.58)], fill=SAND)
    ctx.text(x + w * 0.5, y + 3, "IRAN", F(BOLD, 11), fill=(120, 100, 60), anchor="ma")
    ctx.text(x + w * 0.5, y + h - 15, "OMAN", F(BOLD, 11), fill=(120, 100, 60), anchor="ma")
    # 油轮剪影
    for i, (tx, ty) in enumerate([(0.22, 0.52), (0.55, 0.47), (0.8, 0.55)]):
        px, py = x + w * tx, y + h * ty
        ctx.poly([(px - 16, py), (px + 16, py), (px + 11, py + 6), (px - 11, py + 6)], fill=INK)
        ctx.rect(px + 8, py - 7, 6, 7, fill=INK)
        if i == 1:
            burst(ctx, px, py - 8, 10)
    ctx.line(x + w * 0.06, y + h * 0.5, x + w * 0.94, y + h * 0.5, fill=(255, 255, 255, 140), width=1.4)


def art_riyadh(ctx, x, y, w, h):
    sky(ctx, x, y, w, h, (240, 210, 170), (250, 230, 200))
    # Al Faisaliah 塔：抛物线塔身 + 球体
    cx = x + w * 0.5
    ctx.poly([(cx - 26, y + h), (cx - 8, y + h * 0.12), (cx, y + h * 0.05), (cx + 8, y + h * 0.12), (cx + 26, y + h)], fill=(90, 100, 120))
    ctx.ellipse(cx - 9, y + h * 0.3, 18, 18, fill=(200, 170, 90), outline=(120, 95, 40), width=1.2)
    ctx.line(cx, y + h * 0.05, cx, y + h * 0.3, fill=(90, 100, 120), width=2)
    for i, bh in enumerate([0.3, 0.42, 0.25]):
        bx = x + w * (0.06 + i * 0.09) if i < 2 else x + w * 0.82
        ctx.rect(bx, y + h - h * bh, w * 0.07, h * bh, fill=(140, 140, 135))
    drone(ctx, x + w * 0.78, y + h * 0.22, 9, RED)
    ctx.line(x + w * 0.75, y + h * 0.26, cx + 12, y + h * 0.42, fill=RED, width=1.4)
    burst(ctx, cx + 14, y + h * 0.44, 11)
    for i in range(3):
        ctx.ellipse(cx + 16 + i * 6, y + h * 0.3 - i * 4, 16, 9, fill=(90, 90, 90, 150))


def art_f1(ctx, x, y, w, h):
    ctx.rect(x, y, w, h, fill=NIGHT)
    for i in range(10):
        ctx.ellipse(x + (i * 37) % int(w), y + 4 + (i * 13) % 14, 2.4, 2.4, fill=(255, 255, 255))
    # Yas Marina 夜赛赛道（环形）
    ctx.rect(x + w * 0.06, y + h * 0.18, w * 0.88, h * 0.72, fill=(62, 74, 102), radius=16)
    ctx.rect(x + w * 0.13, y + h * 0.3, w * 0.74, h * 0.48, fill=NIGHT, radius=12)
    ctx.line(x + w * 0.06, y + h * 0.54, x + w * 0.94, y + h * 0.54, fill=(255, 255, 255, 60), width=1)
    # 两辆 F1 车
    for px, py, col in [(0.34, 0.8, RED), (0.58, 0.22, (240, 140, 30))]:
        cx, cy = x + w * px, y + h * py
        ctx.poly([(cx - 15, cy + 3), (cx - 4, cy - 3), (cx + 6, cy - 3), (cx + 15, cy + 3)], fill=col)
        ctx.rect(cx - 16, cy - 6, 4, 9, fill=col)
        ctx.ellipse(cx - 10, cy + 2, 6, 6, fill=(20, 20, 20))
        ctx.ellipse(cx + 6, cy + 2, 6, 6, fill=(20, 20, 20))
    ctx.text(x + w - 8, y + 5, "LAP 57/58", F(BOLD, 11.5), fill=(255, 220, 130), anchor="ra")


def art_chess(ctx, x, y, w, h):
    ctx.rect(x, y, w, h, fill=(240, 238, 230))
    # 25...Qe6 后真实局面
    board = [
        "....rk..", "ppp..pp.", "..npq...", "........",
        "....BP..", "..P.Q...", "PP....P.", ".K.....R",
    ]
    glyphs = {"K": "♚", "Q": "♛", "R": "♜", "B": "♝", "N": "♞", "P": "♟"}
    bs = min(w * 0.4, h * 0.96)
    bx, by = x + 5, y + (h - bs) / 2
    sq = bs / 8
    for r in range(8):
        for c in range(8):
            ctx.rect(bx + c * sq, by + r * sq, sq, sq,
                     fill=(222, 200, 160) if (r + c) % 2 == 0 else (160, 120, 80))
            p = board[r][c]
            if p != ".":
                col = (250, 250, 250) if p.isupper() else (20, 20, 20)
                ctx.text(bx + c * sq + sq / 2, by + r * sq + sq * 0.08, glyphs[p.upper()],
                         F(SANS, sq * 0.92), fill=col, anchor="ma",
                         stroke=0.7 if p.isupper() else 0, stroke_fill=(60, 60, 60))
    ctx.rect(bx, by, bs, bs, outline=INK, width=1.4)
    tx = bx + bs + 10
    ctx.text(tx, by + 1, "25...Qe6", F(BOLD, 13.5), fill=INK)
    ctx.text(tx, by + 18, "Gukesh attacks", F(SANS, 11), fill=(60, 60, 60))
    ctx.text(tx, by + 31, "Sindarov holds", F(SANS, 11), fill=(60, 60, 60))


def art_ukraine(ctx, x, y, w, h):
    sky(ctx, x, y, w, h, (190, 205, 225), (240, 228, 200))
    # Kaniv 大坝弧线 + Dnipro 河
    ctx.rect(x, y + h * 0.62, w, h * 0.38, fill=SEA)
    import math
    pts = []
    for i in range(21):
        t = i / 20
        pts.append((x + w * 0.08 + w * 0.84 * t, y + h * 0.66 - math.sin(t * math.pi) * h * 0.14))
    for i in range(len(pts) - 1):
        ctx.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fill=(110, 110, 105), width=5)
    burst(ctx, x + w * 0.62, y + h * 0.5, 10)
    # 被击落的无人机
    for i, (dx, dy) in enumerate([(0.18, 0.2), (0.4, 0.12), (0.78, 0.18)]):
        px, py = x + w * dx, y + h * dy
        drone(ctx, px, py, 7, INK)
        ctx.line(px - 8, py - 8, px + 8, py + 8, fill=RED, width=2)
        ctx.line(px - 8, py + 8, px + 8, py - 8, fill=RED, width=2)
    ctx.text(x + w * 0.5, y + h - 16, "KANIV DAM · DNIPRO", F(BOLD, 10.5), fill=(255, 255, 255), anchor="ma")


def art_scs(ctx, x, y, w, h):
    sky(ctx, x, y, w, h, (200, 225, 240), (240, 240, 225))
    ctx.rect(x, y + h * 0.6, w, h * 0.4, fill=SEA)
    # 海警船
    px, py = x + w * 0.18, y + h * 0.58
    ctx.poly([(px - 24, py), (px + 26, py), (px + 18, py + 9), (px - 16, py + 9)], fill=(240, 240, 240), outline=NAVY, width=1.4)
    ctx.rect(px - 8, py - 12, 18, 12, fill=(240, 240, 240), outline=NAVY, width=1.2)
    ctx.rect(px - 8, py - 16, 3, 5, fill=NAVY)
    # 水炮弧线
    import math
    for k in range(3):
        pts = []
        for i in range(13):
            t = i / 12
            pts.append((px + 12 + w * 0.42 * t, py - 10 - math.sin(t * math.pi) * (16 + k * 4) + t * 14))
        for i in range(len(pts) - 1):
            ctx.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fill=(120, 190, 230), width=2.2)
    # 渔船
    fx, fy = x + w * 0.74, y + h * 0.62
    ctx.poly([(fx - 16, fy), (fx + 18, fy), (fx + 12, fy + 8), (fx - 10, fy + 8)], fill=(150, 90, 50))
    ctx.line(fx, fy, fx, fy - 16, fill=(90, 60, 30), width=2)
    ctx.poly([(fx, fy - 16), (fx, fy - 2), (fx + 10, fy - 2)], fill=(240, 235, 220))


def art_mh370(ctx, x, y, w, h):
    ctx.rect(x, y, w, h, fill=(30, 60, 95))
    # 海床网格
    for i in range(6):
        ctx.line(x + w * i / 5, y + h * 0.55, x + w * (i / 5 - 0.08), y + h, fill=(70, 110, 150), width=1)
    for i in range(4):
        ctx.line(x, y + h * (0.55 + i * 0.14), x + w, y + h * (0.55 + i * 0.14), fill=(70, 110, 150), width=1)
    # 搜寻船 + 声呐扇面
    px, py = x + w * 0.3, y + h * 0.42
    ctx.poly([(px - 26, py), (px + 30, py), (px + 20, py + 8), (px - 18, py + 8)], fill=(240, 240, 240))
    ctx.rect(px - 6, py - 12, 16, 12, fill=(240, 240, 240))
    ctx.rect(px - 6, py - 12, 16, 4, fill=RED)
    import math
    for r in (22, 38, 54):
        pts = []
        for i in range(15):
            ang = math.pi * (0.15 + 0.7 * i / 14)
            pts.append((px + 6 + r * math.cos(ang), py + 8 + r * math.sin(ang) * 0.75))
        for i in range(len(pts) - 1):
            ctx.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fill=(140, 210, 240), width=1.8)
    ctx.text(x + w - 8, y + 5, "7,428 km² TO SCAN", F(BOLD, 11), fill=(200, 230, 250), anchor="ra")


def art_nyala(ctx, x, y, w, h):
    sky(ctx, x, y, w, h, (250, 200, 150), (252, 230, 200))
    ctx.rect(x, y + h * 0.74, w, h * 0.26, fill=(120, 110, 95))
    ctx.line(x, y + h * 0.8, x + w, y + h * 0.8, fill=(255, 255, 255), width=1.6)
    # Il-76 剪影（高翼四发）
    px, py = x + w * 0.44, y + h * 0.62
    ctx.poly([(px - 42, py), (px - 30, py - 9), (px + 26, py - 9), (px + 42, py - 3), (px + 42, py + 2), (px - 42, py + 4)], fill=(70, 75, 85))
    ctx.poly([(px - 42, py - 2), (px - 48, py - 18), (px - 40, py - 18), (px - 36, py - 8)], fill=(70, 75, 85))
    ctx.poly([(px - 6, py - 9), (px + 4, py - 20), (px + 14, py - 20), (px + 10, py - 9)], fill=(70, 75, 85))
    for ex in (-16, -4, 8, 20):
        ctx.ellipse(px + ex - 3, py - 4, 6, 7, fill=(50, 54, 62))
    burst(ctx, px + 6, py - 12, 13)
    drone(ctx, x + w * 0.85, y + h * 0.18, 8, INK)
    ctx.line(x + w * 0.83, y + h * 0.22, px + 14, py - 16, fill=RED, width=1.4)
    ctx.text(x + 8, y + h - 14, "02:21 · 34 MIN ON GROUND", F(BOLD, 10.5), fill=(255, 255, 255))


def art_pope(ctx, x, y, w, h):
    sky(ctx, x, y, w, h, (215, 232, 245), (250, 238, 210))
    # 圣彼得大教堂穹顶
    cx = x + w * 0.38
    ctx.rect(cx - 34, y + h * 0.55, 68, h * 0.45, fill=(200, 185, 160))
    import math
    pts = []
    for i in range(17):
        ang = math.pi * i / 16
        pts.append((cx - 26 * math.cos(ang), y + h * 0.55 - 26 * math.sin(ang)))
    ctx.poly(pts + [(cx + 26, y + h * 0.55), (cx - 26, y + h * 0.55)], fill=(90, 130, 130))
    ctx.line(cx, y + h * 0.55 - 26, cx, y + h * 0.55 - 34, fill=(90, 130, 130), width=2.4)
    ctx.ellipse(cx - 3, y + h * 0.55 - 38, 6, 6, fill=(200, 170, 90))
    for i in range(5):
        ctx.rect(cx - 28 + i * 13, y + h * 0.62, 5, h * 0.3, fill=(240, 235, 220))
    # 白鸽
    dx, dy = x + w * 0.72, y + h * 0.3
    ctx.ellipse(dx - 10, dy - 4, 20, 9, fill=(255, 255, 255), outline=(180, 180, 180), width=1)
    ctx.poly([(dx - 2, dy - 3), (dx + 8, dy - 14), (dx + 12, dy - 3)], fill=(255, 255, 255), outline=(180, 180, 180), width=1)
    ctx.ellipse(dx + 8, dy - 7, 6, 6, fill=(255, 255, 255), outline=(180, 180, 180), width=1)
    # 洪水水位线
    ctx.rect(x, y + h * 0.88, w, h * 0.12, fill=(90, 150, 190, 200))
    ctx.line(x, y + h * 0.88, x + w, y + h * 0.88, fill=(60, 120, 170), width=2)


def art_australia(ctx, x, y, w, h):
    sky(ctx, x, y, w, h, (215, 235, 245), (245, 240, 220))
    # 手机 + 年龄门盾牌
    px, py, pw, ph = x + w * 0.36, y + h * 0.08, w * 0.28, h * 0.84
    ctx.rect(px, py, pw, ph, fill=(30, 30, 34), radius=8)
    ctx.rect(px + 4, py + 8, pw - 8, ph - 16, fill=(235, 242, 248), radius=4)
    ctx.text(px + pw / 2, py + 14, "16+", F(BOLD, 20), fill=RED, anchor="ma")
    ctx.text(px + pw / 2, py + 40, "AGE CHECK", F(BOLD, 9), fill=GREY, anchor="ma")
    sx, sy = px + pw + 14, py + ph * 0.3
    ctx.poly([(sx, sy), (sx + 22, sy + 6), (sx + 22, sy + 24), (sx + 11, sy + 34), (sx, sy + 24), (sx, sy + 6)], fill=TEAL)
    ctx.line(sx + 5, sy + 16, sx + 10, sy + 22, fill=(255, 255, 255), width=2.4)
    ctx.line(sx + 10, sy + 22, sx + 18, sy + 9, fill=(255, 255, 255), width=2.4)
    # 被移除账号小图标
    for i in range(3):
        ix = x + w * 0.08 + i * 4
        iy = y + h * (0.2 + i * 0.24)
        ctx.ellipse(ix, iy, 12, 12, fill=(200, 200, 200))
        ctx.line(ix + 2, iy + 2, ix + 10, iy + 10, fill=RED, width=2)
        ctx.line(ix + 10, iy + 2, ix + 2, iy + 10, fill=RED, width=2)


# ---------------- 地图 ----------------

CONTINENTS = [
    # 北美
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-85, 66), (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-83, 23), (-86, 13), (-83, 9), (-79, 9), (-83, 15), (-90, 14), (-95, 16), (-100, 18), (-105, 20), (-110, 24), (-114, 30), (-117, 33), (-122, 37), (-124, 42), (-124, 47), (-130, 54), (-140, 60), (-155, 60), (-165, 60)],
    # 南美
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8), (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-65, -41), (-67, -46), (-69, -52), (-71, -54), (-74, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    # 非洲
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (30, 31), (33, 27), (35, 24), (38, 20), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (36, -20), (33, -27), (27, -33), (20, -35), (17, -32), (14, -22), (12, -15), (13, -5), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 12)],
    # 欧洲
    [(-10, 36), (-9, 43), (-2, 49), (0, 51), (5, 53), (8, 55), (8, 57), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (25, 66), (20, 70), (12, 68), (5, 62), (5, 58), (10, 57), (12, 54), (18, 50), (23, 45), (28, 41), (23, 37), (19, 40), (15, 38), (12, 44), (7, 44), (3, 43), (0, 39), (-2, 37)],
    # 亚洲
    [(28, 41), (36, 36), (36, 30), (42, 12), (45, 12), (52, 15), (55, 17), (59, 22), (57, 26), (52, 26), (50, 29), (48, 30), (54, 26), (58, 24), (61, 25), (66, 25), (70, 22), (72, 20), (76, 10), (80, 13), (80, 16), (84, 19), (88, 22), (92, 16), (94, 17), (97, 10), (100, 6), (103, 2), (104, 8), (107, 12), (109, 15), (106, 20), (110, 20), (114, 22), (118, 25), (121, 28), (122, 31), (120, 34), (122, 37), (126, 38), (127, 40), (130, 42), (132, 43), (135, 45), (138, 46), (140, 50), (142, 54), (150, 60), (158, 62), (162, 60), (170, 66), (178, 68), (170, 70), (150, 72), (130, 72), (110, 74), (90, 75), (70, 73), (55, 69), (45, 68), (40, 66), (32, 70), (30, 62), (28, 55), (28, 48)],
    # 澳洲
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32), (135, -35), (138, -36), (140, -38), (145, -38), (150, -37), (153, -30), (153, -26), (150, -22), (146, -19), (142, -11), (142, -14), (141, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17), (117, -20)],
]

PINS = [  # (编号, 经度, 纬度, 标签偏移 dx, dy)
    (1, 34.4, 31.5, 0, 0), (2, -15.6, 13.4, 0, 0), (3, 35.2, 31.8, 13, -11),
    (7, 6.1, 46.2, -4, -3), (8, 31.5, 49.7, 6, -6), (9, 114, 12, 0, 0),
    (10, 90, -28, 0, 0), (11, 24.9, 12.1, 0, 0), (12, 12.5, 41.9, 8, 9),
    (13, 134, -25, 0, 0),
]


def _pin(ctx, px, py, num, dx=0, dy=0):
    if dx or dy:
        ctx.line(px, py, px + dx, py + dy, fill=RED, width=1.2)
        px, py = px + dx, py + dy
    ctx.ellipse(px - 6.5, py - 6.5, 13, 13, fill=RED, outline=(255, 255, 255), width=1.2)
    ctx.text(px, py - 5, str(num), F(BOLD, 9.5), fill=(255, 255, 255), anchor="ma")


def draw_map(ctx, x, y, w, h):
    ctx.rect(x, y, w, h, fill=(196, 222, 238), outline=BORDER, width=1.2, radius=6)
    ctx.text(x + 10, y + 5, "WHERE IT HAPPENED", F(BOLD, 13), fill=NAVY)

    def proj(lon, lat, mx, my, mw, mh, lon0=-175, lon1=195, lat1=78, lat0=-58):
        px = mx + (lon - lon0) / (lon1 - lon0) * mw
        py = my + (lat1 - lat) / (lat1 - lat0) * mh
        return px, py

    mx, my, mw, mh = x + 6, y + 24, w - 12, h - 30
    for poly in CONTINENTS:
        pts = [proj(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        ctx.poly(pts, fill=(228, 218, 188), outline=(150, 140, 110), width=1)
    for num, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat, mx, my, mw, mh)
        _pin(ctx, px, py, num, dx, dy)
    # 海湾放大框
    ix, iy, iw, ih = x + w - 168, y + h - 104, 158, 94
    ctx.rect(ix, iy, iw, ih, fill=(196, 222, 238), outline=NAVY, width=1.4, radius=5)
    ctx.text(ix + 6, iy + 3, "GULF DETAIL", F(BOLD, 10), fill=NAVY)
    arabia = [(34, 29), (40, 31), (48, 30), (50, 26), (55, 24), (59, 22), (55, 17), (52, 15), (45, 12), (43, 12), (39, 20), (35, 28)]
    pts = [proj(lon, lat, ix + 4, iy + 16, iw - 8, ih - 20, 30, 65, 33, 10) for lon, lat in arabia]
    ctx.poly(pts, fill=(228, 218, 188), outline=(150, 140, 110), width=1)
    iran = [(44, 33), (48, 30), (54, 26), (57, 27), (61, 25), (61, 33), (44, 33)]
    pts = [proj(lon, lat, ix + 4, iy + 16, iw - 8, ih - 20, 30, 65, 33, 10) for lon, lat in iran]
    ctx.poly(pts, fill=(222, 210, 175), outline=(150, 140, 110), width=1)
    for num, lon, lat, dx, dy in [(4, 56.3, 26.5, 8, -9), (5, 46.7, 24.7, -4, 2), (6, 54.4, 24.4, -2, 13)]:
        px, py = proj(lon, lat, ix + 4, iy + 16, iw - 8, ih - 20, 30, 65, 33, 10)
        _pin(ctx, px, py, num, dx, dy)
    # 区域编码图例（两行，避开海湾放大框）
    ctx.text(x + 10, y + h - 27, "1,3 MIDEAST · 2 W.AFRICA · 4–6 GULF", F(SANS, 9.5), fill=(70, 70, 70))
    ctx.text(x + 10, y + h - 15, "7,8,12 EU · 9,10 SE.ASIA · 11 E.AFRICA · 13 OCEANIA", F(SANS, 9.5), fill=(70, 70, 70))


# ---------------- 版面 ----------------

NUMBERS = [
    ("309,674", "Barrow votes · 39.31%\nGambia count complete"),
    ("47 / 120", "Eisenkot bloc seats\n61 for a majority"),
    ("6 dead", "Gaza strike kills\nHamas chief Sbeih"),
    ("+1.672s", "Verstappen's margin\npenultimate-lap pass"),
    ("117 / 127", "drones downed over\nUkraine overnight"),
    ("1,536,000", "under-16 accounts\nremoved in Australia"),
]

TIMELINE = [
    (0.35, "Nyala strike"), (3.0, "Gaza strike"), (5.5, "117/127 report"),
    (6.0, "Cyprus polls"), (11.0, "Pope Angelus"), (13.0, "F1 start"),
    (14.0, "Chess G10"), (14.87, "Verstappen wins"), (17.13, "Gambia count"),
    (18.4, "Tower hit"), (21.98, "Eisenkot deadline"),
]

ALSO = [
    ("Doha Forum closes; Iran opens Gulf talks", "CONFIRMED"),
    ("N. Cyprus votes; results due by midnight", "REPORTED"),
    ("Odisha hooch toll rises to 41", "REPORTED"),
    ("Plateau survivors recount; toll 62", "REPORTED"),
    ("Iran issues women's motorcycle licences", "CONFIRMED"),
    ("Celtics 117–103 Pistons, NBA Cup semi", "CONFIRMED"),
    ("Georgia 34–17 Texas, 3rd straight SEC", "CONFIRMED"),
    ("Schumer, 76, won't run again in 2028", "CONFIRMED"),
    ("Shark kills surfer at Narooma, NSW", "CONFIRMED"),
    ("S. Australia 45°C heatwave, Tungkillo fire", "CONFIRMED"),
    ("Azores floods: 5 hurt, dozens displaced", "REPORTED"),
    ("Ecuador floods: 1 dead, 3 missing", "REPORTED"),
    ("Fukuoka marathon cancelled, torrential rain", "CONFIRMED"),
    ("Maebashi bear shot after mauling two", "CONFIRMED"),
    ("IDF releases Hamas bodycam footage", "CONFIRMED"),
    ("Mangione letter: “not a hero”", "REPORTED"),
    ("Machado convoy attacked Sat, reported Sun", "REPORTED"),
]


def build(ctx):
    M = 26
    CW = W - 2 * M
    # 报头
    ctx.text(M, 16, "THE DAY IN ONE PAGE · EVENING RESULTS EDITION", F(BOLD, 14.5), fill=RED)
    ctx.text(M, 34, "Sunday 6 December 2026", F(SERIF, 55))
    ctx.text(M, 98, "Gaza chief killed · Barrow wins count · Eisenkot declares government · Verstappen steals finale",
             F(BOLD, 15.5), fill=(60, 60, 60))
    bx = W - M - 250
    ctx.rect(bx, 18, 250, 98, fill=NAVY, radius=8)
    ctx.text(bx + 125, 26, "30 DATED STORIES", F(BOLD, 21), fill=(255, 255, 255), anchor="ma")
    ctx.text(bx + 125, 54, "11 REGIONS · 13 SCENES", F(BOLD, 15.5), fill=(200, 220, 245), anchor="ma")
    ctx.text(bx + 125, 78, "compiled 7 Dec · all times UTC", F(SANS, 12), fill=(170, 195, 225), anchor="ma")
    ctx.line(M, 124, W - M, 124, fill=INK, width=2.2)
    # 数字栏
    ny, nh = 132, 74
    cw = CW / 6
    for i, (num, label) in enumerate(NUMBERS):
        x = M + i * cw
        ctx.rect(x + 3, ny, cw - 6, nh, fill=(255, 255, 255), outline=BORDER, width=1.2, radius=6)
        ctx.text(x + cw / 2, ny + 5, num, F(BOLD, 28), fill=RED if i in (0, 2) else NAVY, anchor="ma")
        for j, ln in enumerate(label.split("\n")):
            ctx.text(x + cw / 2, ny + 38 + j * 14.5, ln, F(SANS, 12), fill=(70, 70, 70), anchor="ma")
    # UTC 时间轴（三行：标题/上方标签/轴/下方标签）
    ty0 = 214
    ctx.text(M, ty0, "SUNDAY IN UTC", F(BOLD, 13), fill=NAVY)
    ctx.text(W - M, ty0 + 1, "23:59 — Norris verdict · Cyprus seats · chess result: unconfirmed at compilation",
             F(SANS, 11.5), fill=GREY, anchor="ra")
    ax_y = ty0 + 38
    ax_x0, ax_x1 = M + 8, W - M - 8
    ctx.line(ax_x0, ax_y, ax_x1, ax_y, fill=INK, width=2)
    for hh in range(0, 25, 2):
        px = ax_x0 + (ax_x1 - ax_x0) * hh / 24
        ctx.line(px, ax_y - 3.5, px, ax_y + 3.5, fill=INK, width=1.3)
        ctx.text(px, ax_y + 5, f"{hh:02d}", F(SANS, 9.5), fill=GREY, anchor="ma")
    for i, (t, label) in enumerate(TIMELINE):
        px = ax_x0 + (ax_x1 - ax_x0) * t / 24
        ctx.ellipse(px - 4, ax_y - 4, 8, 8, fill=RED, outline=(255, 255, 255), width=1.2)
        above = i % 2 == 0
        anchor = "la" if i == 0 else ("ra" if i == len(TIMELINE) - 1 else "ma")
        if above:
            ctx.line(px, ax_y - 4, px, ax_y - 8, fill=GREY, width=1)
            ctx.text(px, ax_y - 21, label, F(BOLD, 11.5), fill=(40, 40, 40), anchor=anchor)
        else:
            ctx.line(px, ax_y + 4, px, ax_y + 16, fill=GREY, width=1)
            ctx.text(px, ax_y + 17, label, F(BOLD, 11.5), fill=(40, 40, 40), anchor=anchor)
    # 第一排：三大头条
    r1y, r1h = 286, 258
    c1w = (CW - 24) / 3
    card(ctx, M, r1y, c1w, r1h, 1, "Gaza strike kills Hamas chief",
         "Dawn strike on al-Quds Tower kills Qassam chief Nafez Sbeih, 53. Six dead incl. two children; 12 injured (health ministry).",
         "CONFIRMED", "~03:00 UTC · MIDEAST", art_gaza)
    card(ctx, M + c1w + 12, r1y, c1w, r1h, 2, "Barrow wins Gambia count",
         "Count complete 53/53 at 17:08 GMT: Barrow 309,674 (39.31%) beats Darboe by 37,852. IEC declaration pending.",
         "REPORTED", "17:08 GMT · W.AFRICA", art_gambia)
    card(ctx, M + 2 * (c1w + 12), r1y, c1w, r1h, 3, "Eisenkot declares government",
         "Tells Herzog he has formed a government on his 47-seat bloc. Arab parties' 19 votes can carry confidence; UTJ undecided.",
         "REPORTED", "deadline 21:59 UTC · MIDEAST", art_eisenkot)
    # 第二排
    r2y, r2h = 552, 204
    c2w = (CW - 40) / 5
    row2 = [
        (4, "Iran claims 5 tankers hit", "IRGC claims 5 tankers hit (Sat). UKMTO verifies 3 Fujairah attacks.", "CLAIM", "Sat claim", art_hormuz),
        (5, "Faisaliah Tower hit", "Houthi drone hits the 267m tower, 21:24 local. No injuries reported.", "CONFIRMED", "18:24 UTC", art_riyadh),
        (6, "Verstappen steals finale", "Penultimate-lap pass wins by 1.672s. McLaren 486–485 prov.", "CONFIRMED", "14:52 UTC", art_f1),
        (7, "Gukesh attacks", "Must-win Game 10. Gukesh storms the kingside; trails 5.5–3.5.", "IN PLAY", "14:00 UTC", art_chess),
        (8, "117/127 drones down", "Overnight barrage: 117 of 127 downed. Kaniv dam hit Saturday.", "REPORTED", "05:30 UTC", art_ukraine),
    ]
    for i, (num, t, b, tag, meta, fn) in enumerate(row2):
        card(ctx, M + i * (c2w + 10), r2y, c2w, r2h, num, t, b, tag, meta, fn, title_size=26, body_size=15)
    # 第三排
    r3y = 764
    row3 = [
        (9, "Water-cannon protest", "Manila protests Saturday's water-cannon attack on its vessels.", "REPORTED", "Sunday", art_scs),
        (10, "MH370 hunt resumes", "Seabed search restarts 12 years on: 7,428 km² to scan for the 239 lost.", "CONFIRMED", "Sunday", art_mh370),
        (11, "Cargo plane hit at Nyala", "Army: RSF Il-76 destroyed at dawn; crew fate unclear.", "CLAIM", "00:21 UTC", art_nyala),
        (12, "Pope's peace plea", "“No reason can justify any violence.” Gaza flood appeal: 226,000 affected.", "CONFIRMED", "11:00 UTC", art_pope),
        (13, "1.54m accounts cut", "Meta removes 1,536,000 under-16 accounts — accounts, not teens.", "OFFICIAL", "Sunday", art_australia),
    ]
    for i, (num, t, b, tag, meta, fn) in enumerate(row3):
        card(ctx, M + i * (c2w + 10), r3y, c2w, r2h, num, t, b, tag, meta, fn, title_size=26, body_size=15)
    # 底部：地图 + Also
    by, bh = 976, 168
    draw_map(ctx, M, by, 432, bh)
    ax = M + 446
    aw = W - M - ax
    ctx.rect(ax, by, aw, bh, fill=(255, 255, 255), outline=BORDER, width=1.2, radius=6)
    ctx.text(ax + 12, by + 6, "ALSO ON SUNDAY", F(BOLD, 15.5), fill=NAVY)
    lx = ax + aw - 12
    for word, col in [("reported", NAVY), ("confirmed", GREEN)]:
        wdt = ctx.tw(word, F(SANS, 10.5))
        lx -= wdt
        ctx.text(lx, by + 9, word, F(SANS, 10.5), fill=GREY)
        ctx.ellipse(lx - 10, by + 13, 6, 6, fill=col)
        lx -= 22
    ctx.text(lx, by + 9, "17 more ·", F(SANS, 10.5), fill=GREY, anchor="ra")
    colw = (aw - 24) / 2
    af = F(SANS, 13.5)
    for i, (txt, tag) in enumerate(ALSO):
        col, row = (0, i) if i < 9 else (1, i - 9)
        lx = ax + 12 + col * colw
        ly = by + 30 + row * 15.2
        ctx.ellipse(lx, ly + 3.5, 6, 6, fill=TAG_COLORS.get(tag, NAVY))
        lines = ctx.wrap(txt, af, colw - 16)
        ctx.text(lx + 11, ly, lines[0] if lines else txt, af, fill=(40, 40, 40))
    # DATE CHECK 条
    dy = by + bh + 6
    ctx.rect(M, dy, CW, 22, fill=(240, 234, 220), radius=5)
    ctx.text(M + 10, dy + 4.5, "DATE CHECK — not Sunday: Fort Hood execution · Hadjar pole · Gambia voting day · Kaniv's 12-death wave (all Saturday)",
             F(BOLD, 12.5), fill=(110, 85, 40))
    # 页脚
    fy = dy + 28
    ctx.text(M, fy, "Original drawings. CONFIRMED = two independent sources · REPORTED = single/official claim · CLAIM = unverified · IN PLAY = live at last report.",
             F(SANS, 11.5), fill=GREY)
    ctx.text(W - M, fy, "Sources: Reuters · AP · AFP · F1 · UKMTO", F(SANS, 11.5), fill=GREY, anchor="ra")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "entry.png")
    ctx = Ctx()
    build(ctx)
    img = ctx.img.resize((W, H), Image.LANCZOS)
    img = img.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.NONE)
    img.save(out, "PNG", optimize=False, compress_level=5)
    print(f"wrote {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
