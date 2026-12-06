# -*- coding: utf-8 -*-
# news-image-20261206 v1 渲染器：把 2026-12-06（周日）全球新闻画成一张 1024x1024 头版图。
# 全部场景为代码手绘（PIL 矢量形状），不使用任何外部图片素材。字体从 assets/ 加载，保证沙盒可复现。
import os, sys, math
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

def F(name, size):
    return ImageFont.truetype(os.path.join(ASSETS, name), size)

SERIF = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANSB = "DejaVuSans-Bold.ttf"

W = H = 1024
NAVY = (13, 32, 54)
NAVY2 = (20, 48, 78)
CREAM = (250, 246, 236)
INK = (24, 24, 28)
RED = (176, 32, 40)
RED2 = (198, 44, 52)
TEAL = (16, 110, 110)
GOLD = (201, 138, 24)
GREY = (92, 96, 104)
LIGHT = (238, 232, 218)
GREEN = (28, 120, 62)
ORANGE = (214, 96, 20)
BLUE = (36, 84, 160)
SKY = (168, 205, 232)

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)

def tw(text, font):
    return d.textbbox((0, 0), text, font=font)[2]

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def para(x, y, text, font, maxw, lh, color=INK, maxlines=99):
    lines = wrap(text, font, maxw)[:maxlines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=color)
    return y + len(lines) * lh

def badge(x, y, text, bg, fg=(255, 255, 255), size=11):
    f = F(SANSB, size)
    w = tw(text, f) + 12
    d.rounded_rectangle([x, y, x + w, y + size + 7], 4, fill=bg)
    d.text((x + 6, y + 3), text, font=f, fill=fg)
    return w

def numchip(x, y, n, color=RED):
    d.ellipse([x, y, x + 24, y + 24], fill=color)
    f = F(SANSB, 14)
    s = str(n)
    d.text((x + 12 - tw(s, f) / 2, y + 4), s, font=f, fill=(255, 255, 255))

def card(x, y, w, h, fill=(255, 255, 255)):
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=fill, outline=(205, 196, 175), width=1)

# ---------------- 场景绘制（全部手绘） ----------------
def sc_gaza(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 22, 44))
    for i in range(26):  # 星点
        sx = x + 8 + (i * 37) % (w - 16); sy = y + 6 + (i * 23) % 26
        d.point((sx, sy), fill=(220, 220, 200))
    bw = w / 7.0
    heights = [0.62, 0.85, 0.5, 0.95, 0.7, 0.55, 0.8]
    for i, hh in enumerate(heights):
        bx = x + i * bw + 2; bh = h * hh
        col = (38, 44, 74) if i != 3 else (52, 40, 48)
        d.rectangle([bx, y + h - bh, bx + bw - 4, y + h], fill=col)
        for r in range(3):
            for c in range(2):
                if (i * 7 + r * 3 + c) % 3:
                    d.rectangle([bx + 5 + c * 9, y + h - bh + 8 + r * 13, bx + 10 + c * 9, y + h - bh + 14 + r * 13], fill=(246, 200, 90))
    # 爆炸光
    ex, ey = x + 3.5 * bw, y + h * 0.18
    for a in range(0, 360, 30):
        r1, r2 = 4, 20
        d.line([ex + r1 * math.cos(math.radians(a)), ey + r1 * math.sin(math.radians(a)),
                ex + r2 * math.cos(math.radians(a)), ey + r2 * math.sin(math.radians(a))], fill=(255, 176, 60), width=3)
    d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=(255, 214, 110))
    d.polygon([(x + 3 * bw + 2, y + h), (x + 3.5 * bw, y + h * 0.55), (x + 4 * bw - 2, y + h)], fill=(30, 26, 34))

def sc_marbles(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 244, 238))
    cols = [(214, 160, 32), (36, 84, 160), (178, 44, 52), (60, 140, 84)]
    labels = ["NPP", "UDP", "UNITE", "IND"]
    for i in range(4):
        cx = x + w * (0.14 + i * 0.24); cy = y + h * 0.52; r = w * 0.095
        d.ellipse([cx - r, cy - r * 0.32, cx + r, cy + r * 0.32], fill=cols[i], outline=(90, 90, 90))
        d.rectangle([cx - r, cy, cx + r, y + h - 14], fill=cols[i])
        d.ellipse([cx - r, y + h - 14 - r * 0.32, cx + r, y + h - 14 + r * 0.32], fill=cols[i])
        f = F(SANSB, 11)
        d.text((cx - tw(labels[i], f) / 2, y + h - 26), labels[i], font=f, fill=(255, 255, 255))
        d.ellipse([cx - 6, cy - r - 16, cx + 6, cy - r - 4], fill=(250, 250, 250), outline=(70, 70, 70))
    f = F(SANSB, 11)
    d.text((x + 42, y + 5), "1 MARBLE = 1 VOTE", font=f, fill=NAVY)

def sc_knesset(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 248))
    d.ellipse([x + w - 46, y + 8, x + w - 14, y + 40], fill=(255, 255, 255), outline=(120, 120, 120))
    d.line([x + w - 30, y + 24, x + w - 30, y + 14], fill=INK, width=2)
    d.line([x + w - 30, y + 24, x + w - 22, y + 28], fill=INK, width=2)
    d.polygon([(x + 14, y + h * 0.34), (x + w * 0.52, y + h * 0.14), (x + w - 14, y + h * 0.34)], fill=(210, 196, 160))
    d.rectangle([x + 14, y + h * 0.34, x + w - 14, y + h * 0.42], fill=(190, 174, 138))
    for i in range(7):
        cx = x + 24 + i * (w - 48) / 6.0
        d.rectangle([cx - 4, y + h * 0.42, cx + 4, y + h - 24], fill=(236, 228, 204), outline=(170, 158, 126))
    d.rectangle([x + 10, y + h - 24, x + w - 10, y + h - 20], fill=(190, 174, 138))
    # 席位条 47 / 61
    bx, by, bw2 = x + 14, y + h - 18, w - 28
    d.rectangle([bx, by, bx + bw2, by + 8], fill=(255, 255, 255), outline=(140, 140, 140))
    d.rectangle([bx, by, bx + bw2 * 47 / 61.0, by + 8], fill=BLUE)
    d.line([bx + bw2, by - 3, bx + bw2, by + 11], fill=RED, width=2)
    f = F(SANSB, 10)
    d.text((x + 34, y + 6), "47 OF 61 SEATS", font=f, fill=NAVY)

def sc_f1(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 58))
    for i in range(8):  # 泛光灯
        lx = x + 14 + i * (w - 28) / 7.0
        d.ellipse([lx - 4, y + 8, lx + 4, y + 16], fill=(255, 244, 190))
        d.line([lx, y + 16, lx, y + 30], fill=(150, 150, 170), width=2)
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(44, 46, 54))
    for i in range(10):
        d.rectangle([x + 6 + i * w / 10.0, y + h - 18, x + 26 + i * w / 10.0, y + h - 14], fill=(240, 240, 240))
    # 赛车
    cx, cy = x + w * 0.42, y + h - 52
    d.polygon([(cx - 52, cy + 14), (cx - 30, cy - 2), (cx + 8, cy - 8), (cx + 44, cy + 4), (cx + 56, cy + 14)], fill=(200, 40, 50))
    d.rectangle([cx - 8, cy - 20, cx + 14, cy - 8], fill=(30, 30, 40))
    d.rectangle([cx - 58, cy - 14, cx - 44, cy + 6], fill=(30, 30, 40))
    for wx in (cx - 36, cx + 34):
        d.ellipse([wx - 11, cy + 8, wx + 11, cy + 30], fill=(16, 16, 20), outline=(200, 200, 200))
    # 方格旗
    fx, fy = x + w - 62, y + 24
    d.line([fx, fy, fx, fy + 44], fill=(220, 220, 220), width=3)
    for r in range(3):
        for c in range(4):
            col = (20, 20, 20) if (r + c) % 2 == 0 else (245, 245, 245)
            d.rectangle([fx + 2 + c * 9, fy + r * 8, fx + 11 + c * 9, fy + 8 + r * 8], fill=col)
    f = F(SANSB, 12)
    d.text((x + 34, y + h - 15), "VERSTAPPEN P1", font=f, fill=(255, 255, 255))

def sc_tankers(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 52, 86))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(22, 68, 110))
    for i in range(5):
        sx = x + 12 + i * (w - 24) / 4.6
        sy = y + h * 0.55
        d.polygon([(sx, sy + 12), (sx + 34, sy + 12), (sx + 28, sy + 20), (sx + 6, sy + 20)], fill=(30, 30, 36))
        d.rectangle([sx + 12, sy + 2, sx + 24, sy + 12], fill=(60, 60, 70))
        for k in range(3):
            fx = sx + 8 + k * 9
            d.polygon([(fx, sy + 2), (fx + 4, sy - 12 - (k % 2) * 5), (fx + 8, sy + 2)], fill=(240, 120, 40))
            d.polygon([(fx + 2, sy + 2), (fx + 4, sy - 7), (fx + 6, sy + 2)], fill=(255, 196, 80))
    f = F(SANSB, 11)
    d.text((x + 34, y + 6), "HORMUZ · IRAN CLAIM", font=f, fill=(255, 255, 255))

def sc_dam(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 216, 236))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(70, 130, 180))
    dx = x + w * 0.30
    d.rectangle([dx, y + h * 0.30, dx + w * 0.40, y + h * 0.66], fill=(150, 156, 164))
    for i in range(4):
        d.rectangle([dx + 8 + i * w * 0.10, y + h * 0.40, dx + 16 + i * w * 0.10, y + h * 0.60], fill=(96, 104, 116))
    d.rectangle([dx - 6, y + h * 0.24, dx + w * 0.40 + 6, y + h * 0.30], fill=(120, 126, 136))
    # 无人机
    ux, uy = x + w * 0.72, y + h * 0.22
    d.line([ux - 14, uy - 8, ux + 14, uy + 8], fill=INK, width=2)
    d.line([ux - 14, uy + 8, ux + 14, uy - 8], fill=INK, width=2)
    d.ellipse([ux - 5, uy - 4, ux + 5, uy + 4], fill=INK)
    d.line([ux, uy + 6, dx + w * 0.2, y + h * 0.30], fill=RED, width=1)
    f = F(SANSB, 10)
    d.text((x + 34, y + 6), "KANIV DAM", font=f, fill=NAVY)

def sc_vatican(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 226, 246))
    d.ellipse([x + 14, y + 10, x + 42, y + 38], fill=(255, 206, 80))
    bx = x + w * 0.30
    d.rectangle([bx, y + h * 0.52, x + w - 12, y + h - 12], fill=(226, 214, 190))
    d.pieslice([bx + w * 0.14, y + h * 0.08, bx + w * 0.46, y + h * 0.62], 180, 360, fill=(120, 150, 170))
    d.rectangle([bx + w * 0.28, y + h * 0.02, bx + w * 0.32, y + h * 0.14], fill=(120, 150, 170))
    for i in range(6):
        d.rectangle([bx + 10 + i * (w * 0.62) / 6.0, y + h * 0.62, bx + 18 + i * (w * 0.62) / 6.0, max(y + h * 0.62 + 2, y + h - 20)], fill=(200, 186, 158))
    f = F(SANSB, 10)
    d.text((x + 34, y + 6), "ST PETER'S", font=f, fill=NAVY)

def sc_shark(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 190, 220))
    d.rectangle([x, y + h * 0.45, x + w, y + h], fill=(40, 120, 175))
    for i in range(6):
        wy = y + h * 0.5 + i * 7
        d.arc([x + 6 + i * 18, wy, x + 40 + i * 18, wy + 10], 0, 180, fill=(200, 230, 250), width=2)
    # 冲浪板与鳍
    d.polygon([(x + w * 0.30, y + h * 0.62), (x + w * 0.62, y + h * 0.58), (x + w * 0.60, y + h * 0.66), (x + w * 0.32, y + h * 0.70)], fill=(246, 200, 70))
    d.polygon([(x + w * 0.66, y + h * 0.66), (x + w * 0.74, y + h * 0.42), (x + w * 0.82, y + h * 0.66)], fill=(70, 90, 110))
    f = F(SANSB, 10)
    d.text((x + 34, y + 6), "NAROOMA · NSW", font=f, fill=(255, 255, 255))

def sc_capitol(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 246))
    cx = x + w / 2.0
    d.pieslice([cx - 26, y + 8, cx + 26, y + 58], 180, 360, fill=(240, 242, 246), outline=(140, 150, 165))
    d.rectangle([cx - 3, y + 2, cx + 3, y + 14], fill=(140, 150, 165))
    d.rectangle([x + 16, y + h * 0.52, x + w - 16, y + h - 14], fill=(240, 242, 246), outline=(160, 168, 180))
    for i in range(7):
        px = x + 24 + i * (w - 48) / 6.0
        d.line([px, y + h * 0.56, px, y + h - 20], fill=(170, 178, 192), width=3)
    f = F(SANSB, 10)
    d.text((x + 34, y + 6), "US SENATE", font=f, fill=NAVY)

def sc_chess(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(244, 238, 224))
    bx, by, s = x + 12, y + 10, min(w - 90, h - 20) / 4.0
    for r in range(4):
        for c in range(4):
            col = (238, 228, 200) if (r + c) % 2 == 0 else (150, 110, 70)
            d.rectangle([bx + c * s, by + r * s, bx + (c + 1) * s, by + (r + 1) * s], fill=col)
    # 棋子：白后与黑王（简化剪影）
    qx, qy = bx + 1.5 * s, by + 1.2 * s
    d.polygon([(qx - 7, qy + 10), (qx - 5, qy - 8), (qx - 1, qy - 2), (qx + 3, qy - 10), (qx + 7, qy + 10)], fill=(250, 250, 250), outline=(60, 60, 60))
    kx, ky = bx + 3.2 * s, by + 2.6 * s
    d.polygon([(kx - 7, ky + 10), (kx - 4, ky - 8), (kx + 4, ky - 8), (kx + 7, ky + 10)], fill=(34, 34, 40))
    d.line([kx, ky - 14, kx, ky - 8], fill=(34, 34, 40), width=3)
    f = F(SANSB, 12)
    d.text((bx + 4 * s + 10, y + 14), "5.5 – 3.5", font=f, fill=NAVY)
    f2 = F(SANS, 10)
    d.text((bx + 4 * s + 10, y + 29), "Sindarov leads", font=f2, fill=INK)
    d.text((bx + 4 * s + 10, y + 41), "G10 · Petroff 10.h4", font=f2, fill=INK)

def sc_flood(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 216, 236))
    for i in range(3):
        hx = x + 14 + i * (w - 28) / 3.0
        d.rectangle([hx, y + h * 0.30, hx + (w - 28) / 3.0 - 10, y + h * 0.62], fill=(246, 244, 238))
        d.polygon([(hx - 3, y + h * 0.30), (hx + (w - 28) / 6.0, y + h * 0.14), (hx + (w - 28) / 3.0 - 7, y + h * 0.30)], fill=(178, 64, 52))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(70, 140, 190))
    for i in range(5):
        wy = y + h * 0.66 + i * 5
        d.arc([x + 8 + i * 22, wy, x + 38 + i * 22, wy + 9], 0, 180, fill=(210, 235, 250), width=2)
    # 被冲的车
    cx, cy = x + w * 0.40, y + h * 0.60
    d.rounded_rectangle([cx, cy, cx + 44, cy + 14], 4, fill=(200, 60, 50))
    d.rectangle([cx + 10, cy - 8, cx + 32, cy], fill=(200, 60, 50))
    f = F(SANSB, 10)
    d.text((x + 34, y + 6), "SAO MIGUEL", font=f, fill=NAVY)

def sc_ecuador(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 200))
    d.polygon([(x + 8, y + h - 10), (x + w * 0.4, y + 16), (x + w * 0.62, y + h - 10)], fill=(110, 150, 100))
    d.polygon([(x + w * 0.45, y + h - 10), (x + w * 0.75, y + 26), (x + w - 8, y + h - 10)], fill=(130, 165, 110))
    d.polygon([(x + w * 0.36, y + h - 10), (x + w * 0.48, y + h * 0.45), (x + w * 0.58, y + h - 10)], fill=(150, 120, 90))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(70, 140, 190))
    f = F(SANSB, 10)
    d.text((x + 34, y + 6), "EL NINO RAINS", font=f, fill=NAVY)

def sc_heat(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 224, 170))
    d.ellipse([x + 16, y + 12, x + 58, y + 54], fill=(246, 160, 40))
    for a in range(0, 360, 45):
        d.line([x + 37 + 24 * math.cos(math.radians(a)), y + 33 + 24 * math.sin(math.radians(a)),
                x + 37 + 31 * math.cos(math.radians(a)), y + 33 + 31 * math.sin(math.radians(a))], fill=(246, 160, 40), width=3)
    tx = x + w - 44
    d.rounded_rectangle([tx, y + 16, tx + 16, y + h - 18], 7, fill=(250, 250, 250), outline=(150, 150, 150))
    d.rectangle([tx + 4, y + h * 0.38, tx + 12, y + h - 24], fill=RED2)
    d.ellipse([tx - 2, y + h - 26, tx + 18, y + h - 6], fill=RED2)
    f = F(SANSB, 15)
    d.text((x + 66, y + 22), "45°C", font=f, fill=RED)
    f2 = F(SANS, 10)
    d.text((x + 66, y + 42), "South Australia", font=f2, fill=INK)
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(196, 150, 90))

# 世界地图（简化多边形，自绘）
def world_map(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 246))
    def P(pts, col=(196, 216, 170)):
        d.polygon([(x + px * w, y + py * h) for px, py in pts], fill=col, outline=(140, 160, 130))
    P([(0.03,0.30),(0.10,0.14),(0.22,0.10),(0.30,0.16),(0.28,0.30),(0.22,0.38),(0.16,0.44),(0.10,0.42),(0.05,0.38)])  # 北美
    P([(0.20,0.52),(0.27,0.50),(0.30,0.62),(0.26,0.82),(0.22,0.88),(0.19,0.66)])  # 南美
    P([(0.44,0.16),(0.52,0.12),(0.55,0.22),(0.52,0.30),(0.46,0.30),(0.43,0.24)])  # 欧洲
    P([(0.45,0.36),(0.55,0.34),(0.60,0.48),(0.56,0.70),(0.50,0.74),(0.45,0.55)])  # 非洲
    P([(0.56,0.14),(0.78,0.10),(0.90,0.18),(0.88,0.34),(0.78,0.44),(0.68,0.40),(0.62,0.50),(0.58,0.36),(0.55,0.24)])  # 亚洲
    P([(0.80,0.62),(0.90,0.60),(0.92,0.72),(0.84,0.78),(0.79,0.70)])  # 澳洲
    pins = {1:(0.592,0.345),2:(0.452,0.47),3:(0.578,0.305),4:(0.628,0.39),5:(0.618,0.335),6:(0.562,0.215),7:(0.492,0.265),8:(0.888,0.755),9:(0.25,0.26),10:(0.502,0.235),11:(0.40,0.285),12:(0.235,0.58),13:(0.855,0.695)}
    f = F(SANSB, 9)
    for n, (px, py) in pins.items():
        cx, cy = x + px * w, y + py * h
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255))
        s = str(n)
        d.text((cx - tw(s, f) / 2, cy - 5), s, font=f, fill=(255, 255, 255))

# ---------------- 版面 ----------------
M = 18  # 边距
# 顶部横幅
d.rectangle([0, 0, W, 118], fill=NAVY)
f = F(SANSB, 13)
d.text((M, 10), "THE WORLD IN ONE DAY · EVERY STORY DATED 6 DEC 2026 · FINAL EDITION", font=f, fill=(255, 214, 120))
d.text((M, 30), "Sunday 6 December 2026", font=F(SERIF, 52), fill=(255, 255, 255))
d.text((M, 92), "Hamas chief killed in Gaza · Verstappen wins Abu Dhabi finale · Gambia count narrows · Eisenkot names a government", font=F(SANS, 13.5 if False else 13), fill=(214, 226, 242))
bx = W - 178
d.rounded_rectangle([bx, 12, W - M, 106], 8, fill=RED2)
d.text((bx + 14, 20), "DATED STORIES", font=F(SANSB, 12), fill=(255, 255, 255))
d.text((bx + 14, 36), "37", font=F(SANSB, 34), fill=(255, 255, 255))
d.text((bx + 14, 78), "11 REGIONS · 13 SCENES", font=F(SANSB, 10), fill=(255, 230, 220))

# 数字栏
ny = 126
d.rectangle([0, ny, W, ny + 52], fill=(255, 255, 255))
d.line([0, ny + 52, W, ny + 52], fill=(205, 196, 175), width=1)
numbers = [
    ("6", "dead in Gaza strike\n(2 children)"),
    ("25,450", "Barrow lead, 46/53\ncounted, no declaration"),
    ("47 / 61", "Eisenkot seats vs\nmajority needed"),
    ("+1.672s", "Verstappen over Piastri\npenultimate-lap pass"),
    ("5", "tankers ablaze\nIran claim, Hormuz"),
    ("12", "dead in Russian strikes\nKaniv dam targeted"),
    ("5.5–3.5", "Sindarov leads Gukesh\nGame 10 in Geneva"),
    ("1.5m", "teen accounts removed\nAustralia under-16 ban"),
]
cw = (W - 2 * M) / len(numbers)
for i, (big, small) in enumerate(numbers):
    x = M + i * cw
    if i: d.line([x - 6, ny + 8, x - 6, ny + 50], fill=(225, 218, 200), width=1)
    d.text((x, ny + 6), big, font=F(SANSB, 21), fill=RED)
    for j, ln in enumerate(small.split("\n")):
        d.text((x, ny + 32 + j * 12), ln, font=F(SANS, 9.5 if False else 9), fill=GREY)

# 时间线
ty = ny + 58
d.rectangle([M, ty, W - M, ty + 22], fill=NAVY2)
d.text((M + 8, ty + 5), "THE DAY IN UTC   ~03:00 Gaza strike · 07:40 surfer, NSW · 12:00 Pope's Angelus · 13:00 F1 lights out · 14:00 Chess Game 10 · 16:30 Gambia 46/53 · 21:59 Eisenkot deadline", font=F(SANSB, 10.5 if False else 10), fill=(255, 255, 255))

# 头条三卡
hy = ty + 30
hw = (W - 2 * M - 16) / 3.0
HH = 252
leads = [
    dict(n=1, scene=sc_gaza, tag="BEFORE DAWN · GAZA CITY", region="GAZA · ISRAELI STRIKE",
         head="Israel kills Hamas's military chief in Gaza",
         body="Nafez Sabih, 52 — fifth Hamas military chief killed in the war — died in a ~5 a.m. strike on a Gaza City tower. Six killed, incl. children aged 6 and 17; nine wounded. Hamas confirmed his death.",
         why="Tests the ceasefire and Hamas's rebuilding drive.",
         src="6 Dec · Reuters · AP · Times of Israel", status=("CONFIRMED", GREEN)),
    dict(n=2, scene=sc_marbles, tag="COUNT UNDER WAY", region="THE GAMBIA · ELECTION COUNT",
         head="Barrow's marble lead narrows as count rolls on",
         body="46 of 53 constituencies counted by 16:30 GMT: Barrow 269,956 votes, Darboe 244,506 — lead cut to 25,450, no winner declared. Voters drop a marble in a drum; 1,146,474 registered.",
         why="A third term hangs on the last seven seats.",
         src="6 Dec · IEC returns via Fatu Network · Afrikeye", status=("COUNTING", ORANGE)),
    dict(n=3, scene=sc_knesset, tag="MIDNIGHT DEADLINE", region="ISRAEL · GOVERNMENT TALKS",
         head="Eisenkot tells Herzog: a government is formed",
         body="Eisenkot beat the midnight deadline, telling President Herzog he has formed a government. His bloc holds 47 of 120 seats, needs Ra'am and Joint List votes; confidence vote within seven days.",
         why="Could end Netanyahu's long rule — if the Knesset agrees.",
         src="6 Dec · AP · Times of Israel", status=("REPORTED", BLUE)),
]
for i, L in enumerate(leads):
    x = M + i * (hw + 8)
    card(x, hy, hw, HH)
    L["scene"](x + 6, hy + 6, hw - 12, 84)
    numchip(x + 10, hy + 10, L["n"])
    badge(x + hw - tw(L["tag"], F(SANSB, 10)) - 24, hy + 10, L["tag"], RED, size=10)
    yy = hy + 96
    d.text((x + 10, yy), L["region"], font=F(SANSB, 11), fill=RED)
    yy = para(x + 10, yy + 16, L["head"], F(SERIF, 19), hw - 20, 22, maxlines=2)
    yy = para(x + 10, yy + 2, L["body"], F(SANS, 10), hw - 20, 13, color=(50, 52, 58), maxlines=3)
    wy = hy + HH - 42
    d.line([x + 10, wy, x + 10, wy + 22], fill=RED, width=3)
    para(x + 16, wy, "WHY IT MATTERS  " + L["why"], F(SANS, 9), hw - 26, 12, color=(70, 72, 80), maxlines=2)
    d.text((x + 10, hy + HH - 20), L["src"], font=F(SANS, 8.5 if False else 8), fill=GREY)
    badge(x + hw - tw(L["status"][0], F(SANSB, 10)) - 24, hy + HH - 24, L["status"][0], L["status"][1], size=10)

# 中段小卡 5 + 5
sy = hy + HH + 8
sw = (W - 2 * M - 32) / 5.0
SH = 152
small = [
    dict(n=4, scene=sc_f1, region="UAE · FORMULA 1", head="Verstappen wins the Abu Dhabi finale",
         body="Passed Piastri on lap 57/58: 5th win of 2026, record 6th at Yas Marina. Antonelli 3rd; Norris 4th under investigation.",
         src="Reuters · F1.com", status=("CONFIRMED", GREEN)),
    dict(n=5, scene=sc_tankers, region="GULF · HORMUZ", head="Iran: five tankers ablaze in Hormuz",
         body="IRGC: five tankers burned during crude transfers. Indian tanker, 33 crew, hit off Fujairah; all safe. Unverified.",
         src="IRGC via Al Jazeera", status=("CLAIM", RED)),
    dict(n=6, scene=sc_dam, region="UKRAINE · WAR", head="Strikes kill 12; Kaniv dam targeted",
         body="Drones and missiles hit Kyiv and the Kaniv hydro plant. UN: 38 dead, 217 injured in early December.",
         src="Reuters · UN", status=("CONFIRMED", GREEN)),
    dict(n=7, scene=sc_vatican, region="VATICAN · POPE LEO XIV", head="Pope condemns attacks on civilians",
         body="At the Angelus he demanded an end to the Ukraine war and aid for flooded Gaza: 226,000 affected (OCHA).",
         src="Vatican News · Reuters", status=("CONFIRMED", GREEN)),
    dict(n=8, scene=sc_shark, region="AUSTRALIA · NSW", head="Surfer killed by shark at Narooma",
         body="A man in his 20s was mauled at Handkerchief Beach on Sunday morning; remains found in the search.",
         src="AFP · NSW Police", status=("CONFIRMED", GREEN)),
    dict(n=9, scene=sc_capitol, region="UNITED STATES · SENATE", head="Schumer to retire in 2028",
         body="Chuck Schumer, 76, will not seek re-election, ending nearly 50 years in Congress: 'It's time to pass the torch.'",
         src="NYT · Reuters · AP", status=("CONFIRMED", GREEN)),
    dict(n=10, scene=sc_chess, region="SWITZERLAND · CHESS", head="Game 10: Gukesh attacks the Petroff",
         body="Gukesh (White) played 10.h4 vs Sindarov's Petroff, refusing queen swaps. Sindarov needs 2 points for the title.",
         src="FIDE · Sportstar", status=("IN PLAY", ORANGE)),
    dict(n=11, scene=sc_flood, region="PORTUGAL · AZORES", head="Floods sweep cars through Azores streets",
         body="Torrential rain swamped Sao Miguel: five hurt, dozens displaced, cars swept down streets.",
         src="Al Jazeera", status=("REPORTED", BLUE)),
    dict(n=12, scene=sc_ecuador, region="ECUADOR · EL NINO", head="Floods and landslides batter Ecuador",
         body="Torrential rains caused flooding and landslides: at least one dead, three missing, as El Nino intensifies.",
         src="Al Jazeera", status=("REPORTED", BLUE)),
    dict(n=13, scene=sc_heat, region="AUSTRALIA · HEATWAVE", head="Inland bakes above 40°C",
         body="45°C across South Australia, fire at Tungkillo; severe fire danger.",
         src="ABC · BoM", status=("OFFICIAL", TEAL)),
]
for i, S in enumerate(small):
    x = M + (i % 5) * (sw + 8)
    y = sy + (i // 5) * (SH + 8)
    card(x, y, sw, SH)
    S["scene"](x + 5, y + 5, sw - 10, 52)
    numchip(x + 8, y + 8, S["n"])
    yy = y + 60
    d.text((x + 8, yy), S["region"], font=F(SANSB, 8.5 if False else 8), fill=RED)
    yy = para(x + 8, yy + 12, S["head"], F(SERIF, 12.5 if False else 12), sw - 16, 14, maxlines=2)
    yy = para(x + 8, yy + 1, S["body"], F(SANS, 8.5 if False else 8), sw - 16, 10.5 if False else 10, color=(50, 52, 58), maxlines=3)
    d.text((x + 8, y + SH - 15), S["src"], font=F(SANS, 7.5 if False else 7), fill=GREY)
    badge(x + sw - tw(S["status"][0], F(SANSB, 8)) - 20, y + SH - 19, S["status"][0], S["status"][1], size=8)

# 地图 + 也在周日
my = sy + 2 * (SH + 8)
MH = 142
mapw = 330
card(M, my, mapw, MH)
d.text((M + 10, my + 8), "WHERE SUNDAY HAPPENED · PINS = STORY NOS.", font=F(SANSB, 10), fill=NAVY)
world_map(M + 8, my + 26, mapw - 16, MH - 46)
d.text((M + 10, my + MH - 15), "Own outline drawing. Pins match stories 1–13.", font=F(SANS, 8), fill=GREY)

ax = M + mapw + 8
aw = W - M - ax
d.rounded_rectangle([ax, my, ax + aw, my + MH], 8, fill=NAVY)
d.text((ax + 10, my + 8), "ALSO ON SUNDAY 6 DECEMBER", font=F(SANSB, 11), fill=(255, 214, 120))
d.text((ax + aw - 150, my + 8), "24 MORE · ALL DATED", font=F(SANSB, 9), fill=(170, 190, 220))
also = [
    (14, "US · NBA Cup", "Celtics 117–103 Pistons, into semis"),
    (15, "US · College football", "Georgia 34–17 Texas, 3rd SEC title"),
    (16, "US · Courts", "Mangione: 'not a hero' apology letter"),
    (17, "PAKISTAN · Mining", "Barrick halts Reko Diq; India rejects blame"),
    (18, "SENEGAL · Migration", "Faye meets Bargny families; ~200 dead"),
    (19, "INDONESIA · Papua", "Violence toll rises to 62 this week"),
    (20, "CHANNEL · Migration", "Three migrants dead in two days"),
    (21, "FRANCE · Visas", "Paris halves Russian tourist visas"),
    (22, "LEBANON · Politics", "Hezbollah vows to defend its existence"),
    (23, "YEMEN · Gulf", "Houthis threaten Riyadh; 3 drones downed"),
    (24, "VENEZUELA · Opposition", "Machado convoy stoned; nobody hurt"),
    (25, "DR CONGO · War", "Fighting nears Uvira; families flee"),
    (26, "INDIA · Ladakh", "Congress leads council count, 71.85%"),
    (27, "CYPRUS · Vote", "227,642 voters, first joint poll"),
    (28, "FINLAND · National day", "Independence Day: 109 years since 1917"),
    (29, "SPAIN · National day", "Constitution Day marks the 1978 referendum"),
    (30, "SRI LANKA · Crime", "120 held in online-scam raids"),
    (31, "S. CHINA SEA", "China water-cannons Philippine vessel"),
    (32, "IRAN · Society", "Women get motorcycle licences, a first"),
    (33, "QATAR · Diplomacy", "Doha Forum closes: 6,750, 126 nations"),
    (34, "CONGO · Health", "WHO: 2 relief workers killed"),
    (35, "JAPAN · Quake", "M4.6 quake near Amami islands, 05:28 JST (USGS)"),
    (36, "TECH · AI security", "AI models found encryption flaws"),
    (37, "MARKETS · Friday close", "Nasdaq −2.37% · Brent $91.63 · BTC $43,793"),
]
colw = (aw - 20) / 2.0
for i, (n, reg, txt) in enumerate(also):
    cx = ax + 10 + (i // 12) * colw
    cy = my + 28 + (i % 12) * 9.6
    d.text((cx, cy), str(n), font=F(SANSB, 8), fill=RED2)
    d.text((cx + 16, cy), reg + " — ", font=F(SANSB, 7.5 if False else 7), fill=(255, 214, 120))
    rw = tw(reg + " — ", F(SANSB, 7))
    d.text((cx + 16 + rw, cy), txt, font=F(SANS, 7.5 if False else 7), fill=(235, 240, 248))

# 日期核查条
dy = my + MH + 8
d.rounded_rectangle([M, dy, W - M, dy + 30], 6, fill=(255, 255, 255), outline=RED, width=1)
para(M + 10, dy + 4, "DATE CHECK — left out as other days' news: Fort Hood firing-squad execution (Sat) · Reko Diq mine attack itself (Sat; Sunday = suspension & India row) · Hadjar's F1 pole (Sat) · Gambia's voting day (Sat; Sunday is the count).",
     F(SANS, 9), W - 2 * M - 20, 11, color=(90, 40, 40), maxlines=2)

fy = dy + 36
para(M, fy, "Every story above happened, was first reported, or was scheduled on Sunday 6 December 2026 (any time zone). Tags: CONFIRMED = several outlets · REPORTED = one named outlet · COUNTING / IN PLAY = still unfolding at press time · CLAIM = one side, unverified · OFFICIAL = authority or data. All drawings are original vector art made in code, not photographs. Final edition, compiled 6 Dec (UTC).",
     F(SANS, 8.5 if False else 8), W - 2 * M, 10, color=GREY, maxlines=3)

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "entry.png")
img.save(out, "PNG", optimize=False)
print("wrote", out, os.path.getsize(out))
