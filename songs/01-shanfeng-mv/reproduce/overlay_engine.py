# -*- coding: utf-8 -*-
"""Dynamic kinetic-typography overlay engine for 《山风跑过的地方》MV."""
import os, sys, json, math, re, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots_data import LYRICS, W, H, OUT_W, OUT_H, FPS, TOTAL_FRAMES

# Paths (fonts / ASR word timestamps) come from config.py so the engine is portable.
import config as cfg
SIMKAI = cfg.SIMKAI
MSYH = cfg.MSYH
MSYHB = cfg.MSYHB
ASR_JSON = str(cfg.ASR_JSON)

W, H = OUT_W, OUT_H  # overlay canvas 1920x1080

# ---------- math helpers ----------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)

def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def ease_out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3

def ease_out_back(x, s=1.35):
    x = clamp(x)
    x1 = x - 1
    return 1 + x1 * x1 * ((s + 1) * x1 + s)

def ease_out_quint(x):
    x = clamp(x)
    return 1 - (1 - x) ** 5

# ---------- char timing alignment from ASR ----------
def load_char_times(asr_json=None):
    asr_path = asr_json or ASR_JSON
    if not os.path.exists(asr_path):
        raise FileNotFoundError(
            "ASR word-timestamp JSON not found: %s\n"
            "Run 02_check_song_asr.py first, or keep records/music/asr_s01_seed20262001.json in the repo." % asr_path)
    j = json.load(open(asr_path, encoding="utf-8"))
    segs = [s for s in j["segments"] if s["start"] >= 8 and "Zither" not in s["text"] and "Har" not in s["text"] and len(s["text"]) >= 2]
    all_times = []
    for L, s in zip(LYRICS, segs):
        times = []
        for w in s["words"]:
            ww = re.sub(r"[^\u4e00-\u9fff]", "", w["w"])
            if not ww:
                continue
            n = len(ww); dur = (w["e"] - w["s"]) / n
            for k in range(n):
                times.append((round(w["s"] + k * dur, 3), round(w["s"] + (k + 1) * dur, 3)))
        assert len(times) == len(L["main"]) + len(L["accent"]), (L["id"], len(times), len(L["main"]) + len(L["accent"]))
        all_times.append(times)
    return all_times

CHAR_TIMES = load_char_times()

# ---------- palette ----------
PALETTES = {
    "ivory": dict(top=(255, 255, 248), bottom=(255, 231, 184), glow=(255, 238, 205), glow_a=0.55, stroke=(12, 29, 21)),
    "gold":  dict(top=(255, 246, 184), bottom=(255, 168, 54), glow=(255, 196, 84), glow_a=0.90, stroke=(36, 22, 8)),
    "title": dict(top=(255, 255, 250), bottom=(255, 224, 160), glow=(255, 214, 130), glow_a=0.70, stroke=(10, 26, 19)),
}
PAD = 64
_font_cache = {}
_tile_cache = {}

def get_font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]

def render_glyph_tile(ch, size, palette="ivory", font_path=SIMKAI):
    key = (ch, size, palette, font_path)
    if key in _tile_cache:
        return _tile_cache[key]
    pal = PALETTES[palette]
    font = get_font(font_path, size)
    adv = font.getlength(ch)
    asc, desc = font.getmetrics()
    tw = int(math.ceil(adv)) + 2 * PAD
    th = asc + desc + 2 * PAD
    bx, by = PAD, PAD + asc
    # shadow
    sh = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(sh).text((bx + 2, by + 9), ch, font=font, fill=255, anchor="ls", stroke_width=max(6, int(size * 0.10)), stroke_fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(max(6, size * 0.10)))
    shadow = Image.new("RGBA", (tw, th), (3, 10, 7, 255)); shadow.putalpha(sh.point(lambda v: int(v * 0.80)))
    # glow
    gl = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(gl).text((bx, by), ch, font=font, fill=255, anchor="ls", stroke_width=max(5, int(size * 0.085)), stroke_fill=255)
    gl = gl.filter(ImageFilter.GaussianBlur(max(7, size * 0.12)))
    glow = Image.new("RGBA", (tw, th), (*pal["glow"], 255)); glow.putalpha(gl.point(lambda v: int(v * pal["glow_a"])))
    # dark outline
    outline = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    sw = max(4, int(round(size * 0.075)))
    ImageDraw.Draw(outline).text((bx, by), ch, font=font, fill=(*pal["stroke"], 252), anchor="ls", stroke_width=sw, stroke_fill=(*pal["stroke"], 252))
    # gradient fill
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).text((bx, by), ch, font=font, fill=255, anchor="ls")
    y0, y1 = by - asc * 0.80, by + desc * 0.85
    grad = np.zeros((th, tw, 4), dtype=np.uint8)
    ys = np.arange(th, dtype=np.float32)
    tt = np.clip((ys - y0) / max(1.0, (y1 - y0)), 0, 1)[:, None]
    top = np.array(pal["top"], dtype=np.float32); bottom = np.array(pal["bottom"], dtype=np.float32)
    cols = (top[None, :] * (1 - tt) + bottom[None, :] * tt).astype(np.uint8)
    grad[:, :, 0:3] = cols[:, None, :]
    grad[:, :, 3] = np.array(mask, dtype=np.uint8)
    fill = Image.fromarray(grad, "RGBA")
    tile = Image.alpha_composite(shadow, glow)
    tile = Image.alpha_composite(tile, outline)
    tile = Image.alpha_composite(tile, fill)
    meta = dict(tile=tile, adv=adv, asc=asc, desc=desc, tw=tw, th=th)
    _tile_cache[key] = meta
    return meta

def alpha_paste(layer, tile, x, y, opacity=1.0):
    """Composite RGBA tile onto layer with clipping; opacity multiplies alpha."""
    x = int(round(x)); y = int(round(y))
    if opacity <= 0.002:
        return
    if opacity < 0.999:
        tile = tile.copy()
        a = tile.getchannel("A").point(lambda v: int(v * opacity))
        tile.putalpha(a)
    lw, lh = layer.size
    sx0 = max(0, -x); sy0 = max(0, -y)
    sx1 = min(tile.width, lw - x); sy1 = min(tile.height, lh - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    if (sx0, sy0, sx1, sy1) != (0, 0, tile.width, tile.height):
        tile = tile.crop((sx0, sy0, sx1, sy1))
        x += sx0; y += sy0
    layer.alpha_composite(tile, (x, y))

# ---------- simple labels (sans/serif small texts) ----------
def render_label(text, size, color=(252, 249, 240), font_path=MSYH, spacing=2, alpha=255, stroke=2, stroke_fill=(6, 18, 12, 210), shadow=True):
    font = get_font(font_path, size)
    asc, desc = font.getmetrics()
    widths = [font.getlength(c) for c in text]
    tw = int(sum(widths) + spacing * max(0, len(text) - 1)) + 24
    th = asc + desc + 24
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 12
    if shadow:
        sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        xx = 12
        for c, w in zip(text, widths):
            ds.text((xx + 1, 12 + asc + 3), c, font=font, fill=(0, 0, 0, 170), anchor="ls", stroke_width=max(2, stroke + 1), stroke_fill=(0, 0, 0, 170))
            xx += w + spacing
        sh = sh.filter(ImageFilter.GaussianBlur(3))
        img = Image.alpha_composite(img, sh); d = ImageDraw.Draw(img)
        x = 12
    for c, w in zip(text, widths):
        if stroke > 0:
            d.text((x, 12 + asc), c, font=font, fill=(*color, alpha), anchor="ls", stroke_width=stroke, stroke_fill=stroke_fill)
        else:
            d.text((x, 12 + asc), c, font=font, fill=(*color, alpha), anchor="ls")
        x += w + spacing
    return img

# ---------- icons (hand-drawn line art with glow) ----------
_icon_cache = {}

def _stroke_poly(draw, pts, width, fill):
    draw.line(pts, fill=fill, width=width, joint="curve")
    r = width / 2
    for (x, y) in pts[:: max(1, len(pts) // 12)]:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)

def make_icon(kind, size=92, color=(255, 226, 150), alpha=235):
    key = (kind, size, color, alpha)
    if key in _icon_cache:
        return _icon_cache[key]
    S = 4
    n = size * S
    layer = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    col = (*color, 255)
    lw = max(3, int(size * 0.042)) * S

    def P(x, y):
        return (x * n, y * n)

    def line(pts, width=lw, fill=col):
        _stroke_poly(d, [P(x, y) for x, y in pts], width, fill)

    def arc(bbox, start, end, width=lw, fill=col):
        d.arc([bbox[0] * n, bbox[1] * n, bbox[2] * n, bbox[3] * n], start, end, fill=fill, width=width)

    def ell(cx, cy, rx, ry, width=lw, fill=col):
        d.ellipse([(cx - rx) * n, (cy - ry) * n, (cx + rx) * n, (cy + ry) * n], outline=fill, width=width)

    if kind == "mountain":
        line([(0.05, 0.78), (0.30, 0.38), (0.44, 0.58), (0.62, 0.26), (0.95, 0.78)])
        line([(0.36, 0.76), (0.50, 0.60), (0.64, 0.76)])
        line([(0.08, 0.84), (0.92, 0.84)], width=int(lw * 0.65))
        ell(0.76, 0.25, 0.095, 0.095)
        line([(0.68, 0.25), (0.84, 0.25)]); line([(0.76, 0.17), (0.76, 0.33)])
    elif kind == "dew":
        for (cx, cy, r) in [(0.34, 0.45, 0.13), (0.62, 0.36, 0.09), (0.58, 0.66, 0.07)]:
            # teardrop: circle + pointed top
            d.ellipse([(cx - r) * n, (cy - r * 0.9) * n, (cx + r) * n, (cy + r * 0.9) * n], outline=col, width=lw)
            line([(cx, cy - r * 2.05), (cx - r * 0.72, cy - r * 0.55)])
            line([(cx, cy - r * 2.05), (cx + r * 0.72, cy - r * 0.55)])
        for (cx, cy, s) in [(0.80, 0.56, 0.05), (0.20, 0.68, 0.04)]:
            line([(cx - s, cy), (cx + s, cy)], width=int(lw * 0.7)); line([(cx, cy - s), (cx, cy + s)], width=int(lw * 0.7))
    elif kind == "moon":
        ell(0.45, 0.48, 0.28, 0.28)
        d.ellipse([0.43 * n, 0.24 * n, 0.83 * n, 0.64 * n], fill=(0, 0, 0, 0))
        line([(0.60, 0.24), (0.64, 0.34), (0.74, 0.38), (0.64, 0.42), (0.60, 0.52), (0.56, 0.42), (0.46, 0.38), (0.56, 0.34), (0.60, 0.24)])
        for (cx, cy, s) in [(0.80, 0.68, 0.035), (0.26, 0.22, 0.03), (0.84, 0.26, 0.025)]:
            line([(cx - s, cy), (cx + s, cy)], width=int(lw * 0.65)); line([(cx, cy - s), (cx, cy + s)], width=int(lw * 0.65))
    elif kind == "stream":
        for k, yy in enumerate([0.30, 0.50, 0.70]):
            pts = [(0.06 + i * 0.88 / 36, yy + 0.055 * math.sin(i * 0.62 + k * 1.4)) for i in range(37)]
            line(pts, width=int(lw * (0.9 if k == 1 else 0.7)))
        # small music notes
        for (cx, cy) in [(0.74, 0.18), (0.86, 0.10)]:
            ell(cx, cy + 0.05, 0.055, 0.045, width=int(lw * 0.75))
            line([(cx + 0.05, cy + 0.05), (cx + 0.05, cy - 0.12)], width=int(lw * 0.7))
    elif kind == "flower":
        for (cx, cy, r, stem) in [(0.30, 0.42, 0.105, 0.78), (0.58, 0.30, 0.085, 0.78), (0.76, 0.55, 0.075, 0.82)]:
            line([(cx, cy + r * 0.8), (cx + 0.03, stem)], width=int(lw * 0.72))
            for k in range(5):
                ang = -math.pi / 2 + k * 2 * math.pi / 5
                px, py = cx + math.cos(ang) * r * 0.95, cy + math.sin(ang) * r * 0.95
                ell(px, py, r * 0.62, r * 0.62, width=int(lw * 0.72))
            d.ellipse([(cx - r * 0.28) * n, (cy - r * 0.28) * n, (cx + r * 0.28) * n, (cy + r * 0.28) * n], fill=col)
    elif kind == "cloud":
        for (cx, cy, r) in [(0.36, 0.50, 0.17), (0.52, 0.40, 0.21), (0.68, 0.52, 0.15)]:
            ell(cx, cy, r, r, width=int(lw * 0.9))
        line([(0.18, 0.68), (0.80, 0.68)], width=int(lw * 0.85))
        for k, yy in enumerate([0.32, 0.44]):
            pts = [(0.70 + i * 0.24 / 12, yy + 0.04 * math.sin(i * 0.8)) for i in range(13)]
            line(pts, width=int(lw * 0.62))
    elif kind == "wind":
        for k, yy in enumerate([0.32, 0.52, 0.72]):
            pts = []
            for i in range(31):
                x = 0.05 + i * 0.80 / 30
                y = yy + 0.06 * math.sin(i * 0.35 + k * 1.1)
                pts.append((x, y))
            line(pts, width=int(lw * (0.95 if k == 1 else 0.7)))
            # curl at right end
            cx, cy, r = 0.86, yy - 0.04, 0.075
            arc((cx - r, cy - r, cx + r, cy + r), -80, 170, width=int(lw * 0.7))
    elif kind == "bird":
        for (cx, cy, s) in [(0.38, 0.38, 0.16), (0.66, 0.30, 0.12)]:
            line([(cx - s, cy + s * 0.3), (cx - s * 0.35, cy - s * 0.15), (cx, cy + s * 0.12), (cx + s * 0.35, cy - s * 0.15), (cx + s, cy + s * 0.3)], width=int(lw * 0.85))
        for k, yy in enumerate([0.68, 0.80]):
            pts = [(0.12 + i * 0.68 / 20, yy + 0.045 * math.sin(i * 0.55 + k)) for i in range(21)]
            line(pts, width=int(lw * 0.62))
    elif kind == "wheat":
        line([(0.48, 0.86), (0.52, 0.20)], width=int(lw * 0.78))
        for k in range(4):
            y = 0.30 + k * 0.12
            ell(0.41, y, 0.065, 0.035, width=int(lw * 0.7)); ell(0.60, y + 0.03, 0.065, 0.035, width=int(lw * 0.7))
        ell(0.52, 0.15, 0.05, 0.075, width=int(lw * 0.72))
        ell(0.80, 0.28, 0.085, 0.085)
        for a in range(8):
            ang = a * math.pi / 4
            line([(0.80 + math.cos(ang) * 0.115, 0.28 + math.sin(ang) * 0.115), (0.80 + math.cos(ang) * 0.155, 0.28 + math.sin(ang) * 0.155)], width=int(lw * 0.55))
    elif kind == "leaf":
        # leaf outline via two arcs/curves
        pts_top = [(0.50 + 0.30 * math.sin(math.pi * t), 0.80 - 0.60 * t) for t in [i / 24 for i in range(25)]]
        pts_bot = [(0.50 - 0.30 * math.sin(math.pi * t), 0.80 - 0.60 * t) for t in [i / 24 for i in range(25)]]
        line(pts_top); line(pts_bot)
        line([(0.50, 0.82), (0.50, 0.18)], width=int(lw * 0.7))
        for t in [0.28, 0.44, 0.60]:
            yy = 0.80 - 0.60 * t
            line([(0.50, yy), (0.50 + 0.22 * math.sin(math.pi * t), yy - 0.11)], width=int(lw * 0.55))
            line([(0.50, yy), (0.50 - 0.22 * math.sin(math.pi * t), yy - 0.11)], width=int(lw * 0.55))
        for k, yy in enumerate([0.34, 0.48]):
            pts = [(0.08 + i * 0.18 / 10, yy + 0.035 * math.sin(i * 0.8)) for i in range(11)]
            line(pts, width=int(lw * 0.55))
    elif kind == "butterfly":
        # body & antennae
        line([(0.50, 0.26), (0.50, 0.74)], width=int(lw * 0.8))
        line([(0.50, 0.27), (0.42, 0.12)]); line([(0.50, 0.27), (0.58, 0.12)])
        for sgn in (-1, 1):
            ell(0.50 + sgn * 0.20, 0.38, 0.17, 0.13, width=int(lw * 0.8))
            ell(0.50 + sgn * 0.15, 0.62, 0.12, 0.10, width=int(lw * 0.72))
            ell(0.50 + sgn * 0.22, 0.36, 0.06, 0.05, width=int(lw * 0.55))
    elif kind == "sunset":
        arc((0.25, 0.28, 0.75, 0.78), 180, 360, width=int(lw * 0.95))
        line([(0.12, 0.55), (0.88, 0.55)], width=int(lw * 0.8))
        for k, yy in enumerate([0.68, 0.80]):
            pts = [(0.24 + i * 0.52 * (1.0 if k == 0 else 0.72) / 20, yy + 0.035 * math.sin(i * 0.7 + k)) for i in range(21)]
            line(pts, width=int(lw * 0.62))
    elif kind == "bell":
        # dome
        arc((0.30, 0.24, 0.70, 0.72), 180, 360, width=int(lw * 0.95))
        line([(0.30, 0.48), (0.24, 0.68), (0.76, 0.68), (0.70, 0.48)], width=int(lw * 0.9))
        line([(0.20, 0.72), (0.80, 0.72)], width=int(lw * 0.9))
        d.ellipse([(0.455) * n, (0.78) * n, (0.545) * n, (0.87) * n], fill=col)
        arc((0.82, 0.34, 0.96, 0.58), -50, 50, width=int(lw * 0.65))
        arc((0.90, 0.30, 1.04, 0.62), -50, 50, width=int(lw * 0.55))
    # downsample
    img = layer.resize((size, size), Image.LANCZOS)
    # glow halo
    a = img.getchannel("A")
    glow = Image.new("RGBA", (size, size), (*color, 255))
    glow.putalpha(a.filter(ImageFilter.GaussianBlur(size * 0.075)).point(lambda v: int(v * 0.55)))
    # subtle shadow
    sh = Image.new("RGBA", (size + 8, size + 8), (0, 0, 0, 0))
    sh_a = Image.new("L", (size + 8, size + 8), 0); sh_a.paste(a.point(lambda v: int(v * 0.7)), (4, 6))
    sh_a = sh_a.filter(ImageFilter.GaussianBlur(3)); sh.putalpha(sh_a)
    # apply global alpha
    if alpha < 255:
        aa = img.getchannel("A").point(lambda v: int(v * alpha / 255)); img.putalpha(aa)
        ga = glow.getchannel("A").point(lambda v: int(v * alpha / 255)); glow.putalpha(ga)
    out = Image.new("RGBA", (size + 8, size + 8), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 0))
    out.alpha_composite(glow, (4, 2))  # centered-ish on 8px larger canvas
    out.alpha_composite(img, (4, 4))
    _icon_cache[key] = out
    return out

ICON_PLAN = {
    "L01": ("mountain", "left"), "L02": ("dew", "right"), "L03": ("moon", "right"), "L04": ("stream", "left"),
    "L05": ("flower", "left"), "L06": ("cloud", "left"), "L07": ("wind", "right"), "L08": ("bird", "left"),
    "L09": ("wheat", "right"), "L10": ("bird", "left"), "L11": ("leaf", "right"), "L12": ("butterfly", "left"),
    "L13": ("flower", "right"), "L14": ("cloud", "right"), "L15": ("wind", "left"), "L16": ("bird", "right"),
    "L17": ("sunset", "left"), "L18": ("bell", "right"),
}

# ---------- layout of lyric lines ----------
TWO_ROW = {"L05", "L06", "L07", "L08", "L13", "L14", "L15", "L16", "L17", "L18"}
CHORUS = {"L05", "L06", "L07", "L08", "L13", "L14", "L15", "L16"}

def build_layouts():
    layouts = []
    for li, L in enumerate(LYRICS):
        times = CHAR_TIMES[li]
        is_chorus = L["id"] in CHORUS
        is_two = L["id"] in TWO_ROW
        items = []
        rows_info = []
        full_text = L["main"] + L["accent"]
        gidx = 0
        phase = li * 1.37

        def make_row(text, palette, size, baseline_y, start_gidx, tracking, row_phase, accent_from=None):
            nonlocal items
            font = get_font(SIMKAI, size)
            advs = [font.getlength(c) for c in text]
            widths = []
            # gap between main and accent if same row
            gap = 14 if accent_from is not None and 0 < accent_from < len(text) else 0
            total = sum(advs) + tracking * max(0, len(text) - 1) + gap
            x = (W - total) / 2.0
            char_pos = []
            for k, c in enumerate(text):
                if accent_from is not None and k == accent_from:
                    x += gap
                pal = palette
                if palette == "mixed":
                    pal = "ivory" if (accent_from is None or k < accent_from) else "gold"
                meta = render_glyph_tile(c, size, pal, SIMKAI)
                gi = start_gidx + k
                t_sung = times[gi][0]
                t_enter = max(L["start"] + 0.02, t_sung - 0.20)
                x_center = x + meta["adv"] / 2.0
                items.append(dict(ch=c, meta=meta, size=size, pal=pal, x=x, adv=meta["adv"], x_center=x_center,
                                  baseline_y=baseline_y, t_enter=t_enter, gi=gi, row_phase=row_phase,
                                  delay=k * 0.0))
                char_pos.append((x, x + meta["adv"]))
                x += meta["adv"] + tracking
            rows_info.append(dict(text=text, palette=palette, size=size, baseline_y=baseline_y, left=char_pos[0][0],
                                  right=char_pos[-1][1], char_pos=char_pos, accent_from=accent_from))
            return x

        if is_two:
            ms = 96 if is_chorus else 88
            asz = 86 if is_chorus else 80
            y1 = 834 if is_chorus else 828
            y2 = 954 if is_chorus else 940
            make_row(L["main"], "ivory", ms, y1, 0, 6, phase)
            make_row(L["accent"], "gold", asz, y2, len(L["main"]), 5, phase + 0.7)
            block_left = min(r["left"] for r in rows_info); block_right = max(r["right"] for r in rows_info)
            # underline under accent row (row 2)
            acc_row = rows_info[1]
            acc_start_gidx = len(L["main"])
            t_acc_first = times[acc_start_gidx][0]
        else:
            ssz = 90
            make_row(full_text, "mixed", ssz, 932, 0, 6, phase, accent_from=len(L["main"]))
            block_left = rows_info[0]["left"]; block_right = rows_info[0]["right"]
            # accent slice of row 0
            acc_row = rows_info[0]
            acc_start_gidx = len(L["main"])
            t_acc_first = times[acc_start_gidx][0]
        # underline region
        if len(acc_row["char_pos"]) > len(L["main"]) or is_two:
            if is_two:
                ul_x0, ul_x1 = acc_row["char_pos"][0][0], acc_row["char_pos"][-1][1]
                ul_y = acc_row["baseline_y"] + 12
            else:
                ul_x0, ul_x1 = acc_row["char_pos"][len(L["main"])][0], acc_row["char_pos"][-1][1]
                ul_y = acc_row["baseline_y"] + 12
        else:
            ul_x0, ul_x1, ul_y = block_left, block_right, 930 + 12
        underline = make_underline(int(ul_x1 - ul_x0), ul_y, phase)
        okind, oside = ICON_PLAN.get(L["id"], ("wind", "right"))
        icon = make_icon(okind, 92, (255, 226, 150) if okind not in ("cloud", "moon") else (255, 244, 220))
        if oside == "left":
            ix = block_left - 92 - 46
        else:
            ix = block_right + 46
        iy = (rows_info[0]["baseline_y"] - rows_info[0]["meta"] if False else 0)
        center_y = (rows_info[0]["baseline_y"] + rows_info[-1]["baseline_y"]) / 2.0 - (42 if is_two else 30)
        layouts.append(dict(line=L, items=items, rows=rows_info, block_left=block_left, block_right=block_right,
                            underline=underline, ul_x0=ul_x0, ul_width=ul_x1 - ul_x0, ul_y=ul_y,
                            t_ul=t_acc_first - 0.02, icon=icon, icon_kind=okind, icon_side=oside,
                            icon_x=ix - 4, icon_y=center_y - 46, phase=phase, exit_dur=0.34))
    return layouts

def make_underline(width, baseline_y, phase):
    """Hand-drawn wavy gold brush stroke; returns tile with padding."""
    wpad = 24; hpad = 18; S = 3
    w = max(40, int(width + 2 * wpad)); h = 40
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    rng = random.Random(1234 + int(phase * 10))
    pts = []
    for i in range(81):
        t = i / 80
        x = (wpad + t * width) * S
        env = math.sin(math.pi * t) ** 0.55
        y = (h * 0.5 + env * (2.6 * math.sin(t * math.pi * 2.4 + phase) + 1.2 * math.sin(t * math.pi * 5.0 + phase * 2))) * S
        pts.append((x, y))
    # tapered stroke: draw segments with varying width
    for i in range(len(pts) - 1):
        t = i / (len(pts) - 1)
        thick = (0.55 + 0.75 * math.sin(math.pi * t) ** 0.6) * 4.4 * S
        d.line([pts[i], pts[i + 1]], fill=(255, 210, 96, 235), width=int(max(2, thick)))
        r = thick / 2
        d.ellipse((pts[i][0] - r, pts[i][1] - r, pts[i][0] + r, pts[i][1] + r), fill=(255, 210, 96, 235))
    img = img.resize((w, h), Image.LANCZOS)
    # glow
    a = img.getchannel("A")
    glow = Image.new("RGBA", (w, h), (255, 190, 70, 255)); glow.putalpha(a.filter(ImageFilter.GaussianBlur(3.2)).point(lambda v: int(v * 0.55)))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(img)
    return out

LAYOUTS = build_layouts()

# after all layouts built: trim display end so an exiting line never collides with the next entering line
for i, lay in enumerate(LAYOUTS):
    lay["enter_first"] = min(it["t_enter"] for it in lay["items"])
    lay["last_sung_end"] = max(CHAR_TIMES[i][-1][1], CHAR_TIMES[i][-2][1])
for i, lay in enumerate(LAYOUTS):
    if i + 1 < len(LAYOUTS):
        ne = LAYOUTS[i + 1]["enter_first"]
        lay["eff_end"] = min(lay["line"]["end"], ne - 0.03)
    else:
        lay["eff_end"] = min(lay["line"]["end"], 109.80)
    lay["exit_dur"] = 0.26

LAYOUTS_FINAL = LAYOUTS

# ---------- ambient particles & wind ribbons ----------
def _radial_sprite(size, color, power=2.2):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) / 2.0
    r = np.sqrt((x - c) ** 2 + (y - c) ** 2) / c
    a = np.clip(1 - r, 0, 1) ** power
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[:, :, 0] = color[0]; arr[:, :, 1] = color[1]; arr[:, :, 2] = color[2]
    arr[:, :, 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")

GLOW_GOLD = _radial_sprite(96, (255, 224, 150), 2.2)
GLOW_WHITE = _radial_sprite(96, (255, 250, 230), 2.4)

def _petal_sprite(color):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.ellipse([18, 8, 46, 56], fill=(*color, 165))
    img = img.filter(ImageFilter.GaussianBlur(2.0))
    return img

PETAL_PINK = _petal_sprite((255, 214, 226))
PETAL_CREAM = _petal_sprite((255, 243, 214))

# deterministic particle seeds
_rng = random.Random(20261217)
DOTS = [dict(x0=_rng.uniform(0, W), y0=_rng.uniform(0, H), vx=_rng.uniform(8, 26), vy=_rng.uniform(-18, -4),
             amp=_rng.uniform(14, 44), ph=_rng.uniform(0, 6.28), size=_rng.uniform(0.20, 0.52), sp=_rng.uniform(0.7, 1.6)) for _ in range(30)]
PETALS = [dict(x0=_rng.uniform(0, W), y0=_rng.uniform(0, H), vx=_rng.uniform(28, 70), vy=_rng.uniform(8, 28),
               amp=_rng.uniform(18, 46), ph=_rng.uniform(0, 6.28), size=_rng.uniform(0.35, 0.62),
               rot=_rng.uniform(25, 80), rph=_rng.uniform(0, 360), kind=_rng.choice([0, 1])) for _ in range(11)]

DOT_SPRITES = [(GLOW_GOLD if i % 3 else GLOW_WHITE).resize((max(8, int(96 * p["size"])), max(8, int(96 * p["size"]))), Image.BILINEAR) for i, p in enumerate(DOTS)]
PETAL_SPRITES = [(PETAL_PINK if p["kind"] == 0 else PETAL_CREAM).resize((max(8, int(64 * p["size"])), max(8, int(64 * p["size"]))), Image.BILINEAR) for p in PETALS]

def draw_ambient(layer, t):
    # glowing motes drifting gently upward-right
    for i, p in enumerate(DOTS):
        x = (p["x0"] + p["vx"] * t + p["amp"] * math.sin(t * 0.45 * p["sp"] + p["ph"])) % (W + 120) - 60
        y = (p["y0"] + p["vy"] * t + p["amp"] * 0.6 * math.sin(t * 0.55 * p["sp"] + p["ph"] * 1.3)) % (H + 120) - 60
        tw = 0.55 + 0.45 * math.sin(t * 1.25 * p["sp"] + p["ph"])
        op = (0.22 + 0.34 * tw) * (0.65 + 0.35 * p["size"])
        spr2 = DOT_SPRITES[i]; s = spr2.width
        alpha_paste(layer, spr2, x - s / 2, y - s / 2, op)
    # petals drifting on the breeze
    for i, p in enumerate(PETALS):
        x = (p["x0"] + p["vx"] * t + p["amp"] * math.sin(t * 0.5 + p["ph"])) % (W + 160) - 80
        y = (p["y0"] + p["vy"] * t + 0.55 * p["amp"] * math.sin(t * 0.7 + p["ph"] * 1.7)) % (H + 140) - 70
        ang = p["rph"] + p["rot"] * t
        tile = PETAL_SPRITES[i].rotate(ang, resample=Image.BICUBIC, expand=True)
        op = (0.34 + 0.16 * math.sin(t * 1.1 + p["ph"])) * (0.85 if i % 3 else 0.65)
        alpha_paste(layer, tile, x - tile.width / 2, y - tile.height / 2, op)

def _swoosh_tile(seed, length=760, h=120, color=(255, 244, 220)):
    rng = random.Random(seed)
    img = Image.new("RGBA", (length, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for k in range(3):
        y0 = h * (0.34 + k * 0.16)
        pts = []
        for i in range(60):
            t = i / 59
            pts.append((10 + t * (length - 20), y0 + 12 * math.sin(t * math.pi * 1.6 + k * 1.2 + seed)))
        for i in range(len(pts) - 1):
            t = i / (len(pts) - 1)
            op = int(150 * (math.sin(math.pi * t) ** 1.3) * (1 - k * 0.18))
            w = int(1 + 2.6 * math.sin(math.pi * t))
            d.line([pts[i], pts[i + 1]], fill=(*color, op), width=w)
    img = img.filter(ImageFilter.GaussianBlur(1.4))
    return img

SWOOSH_A = _swoosh_tile(1); SWOOSH_B = _swoosh_tile(2)

def wind_level(t):
    # stronger during chorus lines & interlude / bridge; gentle otherwise
    lv = 0.0
    for L in LYRICS:
        if L["id"] in ("L05", "L06", "L07", "L08", "L13", "L14", "L15", "L16"):
            lv = max(lv, smooth((t - L["start"] + 0.3) / 0.8) * smooth((L["end"] - t + 0.3) / 0.8))
    for a, b, v in [(45.0, 55.1, 0.6), (91.0, 101.3, 0.45), (68.9, 72.9, 0.5)]:
        if a <= t <= b:
            lv = max(lv, v * smooth((t - a + 0.4) / 0.8) * smooth((b - t + 0.4) / 0.8))
    return clamp(lv)

def draw_wind(layer, t):
    lv = wind_level(t)
    if lv < 0.03:
        return
    span = W + 900
    for k, (spr, speed, ybase, ph, sc) in enumerate([(SWOOSH_A, 520, 300, 0.0, 0.9), (SWOOSH_B, 380, 560, 1400.0, 1.05)]):
        x = ((t * speed + ph) % span) - 850
        y = ybase + 26 * math.sin(t * 0.6 + k * 2.0)
        tile = spr if sc == 1.0 else spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.BILINEAR)
        alpha_paste(layer, tile, x, y, 0.30 * lv)

# ---------- title & end cards ----------
TITLE_TEXT = "山风跑过的地方"
TITLE_START, TITLE_END = 0.70, 8.55
TITLE_OUT_START = 7.75
_title_tiles = None
_title_sub = None
_title_label = None
_title_credit = None
_title_ul = None
_title_title_w = 0

def _init_title():
    global _title_tiles, _title_sub, _title_label, _title_credit, _title_ul, _title_title_w
    if _title_tiles is not None:
        return
    size = 164; tracking = 12
    _title_tiles = []
    for c in TITLE_TEXT:
        meta = render_glyph_tile(c, size, "title", SIMKAI)
        _title_tiles.append(meta)
    total = sum(m["adv"] for m in _title_tiles) + tracking * (len(_title_tiles) - 1)
    x = (W - total) / 2.0
    for i, m in enumerate(_title_tiles):
        _title_tiles[i] = dict(m, x=x, enter=TITLE_START + 0.20 + i * 0.105)
        x += m["adv"] + tracking
    _title_title_w = total
    _title_ul = make_underline(int(total * 0.72), 0, 2.2)
    _title_sub = render_label("清晨 · 溪水 · 松林 · 野花 · 草坡 · 晚霞", 36, color=(255, 250, 236), font_path=SIMKAI, spacing=5, stroke=2, stroke_fill=(8, 22, 15, 230))
    _title_label = render_label("山 野 民 谣  ·  风 景 M V", 31, color=(255, 236, 186), font_path=MSYH, spacing=2, stroke=1, stroke_fill=(8, 22, 15, 220))
    _title_credit = render_label("词曲 · 本地 YuE2-3B    ｜    画面 · 本地 Qwen-Image 2.1 / LTX-2.5    ｜    全流程本地模型生成", 25, color=(250, 247, 236), font_path=MSYH, spacing=1, stroke=1, stroke_fill=(8, 20, 14, 220))

def draw_title(layer, t):
    global _title_ul, _title_title_w
    if t < TITLE_START - 0.1 or t > TITLE_END:
        return
    _init_title()
    fade = 1.0 - smooth((t - TITLE_OUT_START) / (TITLE_END - TITLE_OUT_START))
    if fade <= 0:
        return
    # label top
    la = fade * smooth((t - (TITLE_START + 0.05)) / 0.5)
    if la > 0:
        x = (W - _title_label.width) / 2.0
        alpha_paste(layer, _title_label, x, 236 - 8 * (1 - la), la)
        # side lines
        d = ImageDraw.Draw(layer)
        yl = 236 + 12 + 16
        lw = int(110 * la)
        if lw > 2:
            for xx0, xx1 in [(x - 30 - lw, x - 30), (x + _title_label.width + 30, x + _title_label.width + 30 + lw)]:
                d.line([(xx0, yl), (xx1, yl)], fill=(255, 232, 176, int(170 * la)), width=2)
    # big title chars
    base_y = 448
    float_dy = 3.0 * math.sin(t * 0.9)
    for m in _title_tiles:
        e = (t - m["enter"]) / 0.42
        if e <= 0:
            continue
        ee = clamp(e)
        if ee < 0.999:
            scale = 0.68 + 0.32 * ease_out_back(ee, 1.25)
            op = fade * smooth(ee)
            dy = (1 - ease_out_cubic(ee)) * 34
        else:
            scale = 1.0; op = fade; dy = 0
        tile = m["tile"]
        if scale != 1.0:
            nw = max(1, int(tile.width * scale)); nh = max(1, int(tile.height * scale))
            tile = tile.resize((nw, nh), Image.BICUBIC)
            px = m["x"] + m["adv"] / 2 - nw / 2 + PAD * 0  # tile includes PAD; center aligned to glyph adv
            # tile geometry: glyph left at PAD scaled; so tile left = glyph_center - (PAD+adv/2)*scale
            px = m["x"] + m["adv"] / 2 - (PAD + m["adv"] / 2) * scale
            py = base_y - m["asc"] - PAD - (PAD + 0) * (scale - 1) * 0 + dy + float_dy
            # y: glyph baseline at base_y; tile top should be base_y - (PAD+asc), scaled relative to glyph baseline?
            # scale around glyph center; approximate: keep baseline mapping:
            gy_center = base_y - (m["asc"] - m["desc"]) / 2.0
            py = gy_center - nh / 2.0 + dy + float_dy
        else:
            px = m["x"] - PAD
            py = base_y - m["asc"] - PAD + dy + float_dy
        alpha_paste(layer, tile, px, py, op)
    # underline sweep
    p = ease_out_cubic((t - (TITLE_START + 2.0)) / 0.9)
    ul_a = fade * smooth((t - (TITLE_START + 1.95)) / 0.25)
    if p > 0.01 and ul_a > 0:
        tile = _title_ul
        cut = max(1, int(tile.width * p))
        part = tile.crop((0, 0, cut, tile.height))
        ux = (W - _title_title_w * 0.72) / 2.0 - 24
        alpha_paste(layer, part, ux, 500, ul_a)
    # subtitle
    sa = fade * smooth((t - (TITLE_START + 2.15)) / 0.6)
    if sa > 0:
        sx = (W - _title_sub.width) / 2.0
        alpha_paste(layer, _title_sub, sx, 548 + 8 * (1 - sa), sa)
    # credit bottom
    ca = fade * smooth((t - (TITLE_START + 2.8)) / 0.6) * 0.92
    if ca > 0:
        cx = (W - _title_credit.width) / 2.0
        alpha_paste(layer, _title_credit, cx, 1012, ca)

END_TEXT = "山风跑过的地方"
END_START = 109.82
_end_tiles = None
_end_sub = None
_end_small = None

def _init_end():
    global _end_tiles, _end_sub, _end_small
    if _end_tiles is not None:
        return
    size = 100; tracking = 8
    tiles = [render_glyph_tile(c, size, "title", SIMKAI) for c in END_TEXT]
    total = sum(m["adv"] for m in tiles) + tracking * (len(tiles) - 1)
    x = (W - total) / 2.0
    _end_tiles = []
    for i, m in enumerate(tiles):
        _end_tiles.append(dict(m, x=x, enter=END_START + 0.08 + i * 0.035))
        x += m["adv"] + tracking
    _end_sub = render_label("——  完  ——", 40, color=(255, 234, 180), font_path=SIMKAI, spacing=3, stroke=2, stroke_fill=(8, 20, 14, 230))
    _end_small = render_label("山野民谣 · 全流程本地模型生成 · AI 生成内容", 27, color=(248, 244, 232), font_path=MSYH, spacing=2, stroke=1, stroke_fill=(8, 20, 14, 220))

def draw_end(layer, t):
    global _end_sub, _end_small
    if t < END_START:
        return
    _init_end()
    dt = t - END_START
    # soft dark veil for readability
    veil = 0.40 * smooth(dt / 0.45)
    if veil > 0:
        ov = Image.new("RGBA", (W, H), (4, 10, 8, int(255 * veil)))
        layer.alpha_composite(ov)
    base_y = 492
    for m in _end_tiles:
        e = (t - m["enter"]) / 0.30
        if e <= 0:
            continue
        ee = clamp(e)
        if ee < 0.999:
            scale = 0.72 + 0.28 * ease_out_back(ee, 1.2); op = smooth(ee); dy = 22 * (1 - ease_out_cubic(ee))
            tile = m["tile"]; nw = int(tile.width * scale); nh = int(tile.height * scale); tile = tile.resize((nw, nh), Image.BICUBIC)
            gy_center = base_y - (m["asc"] - m["desc"]) / 2.0
            px = m["x"] + m["adv"] / 2.0 - nw / 2.0
            py = gy_center - nh / 2.0 + dy
        else:
            tile = m["tile"]; px = m["x"] - PAD; py = base_y - m["asc"] - PAD; op = 1.0
        alpha_paste(layer, tile, px, py, op)
    sa = smooth((dt - 0.35) / 0.40)
    if sa > 0:
        alpha_paste(layer, _end_sub, (W - _end_sub.width) / 2.0, 585, sa)
        alpha_paste(layer, _end_small, (W - _end_small.width) / 2.0, 668, sa * 0.95)

# ---------- lyric renderer ----------
def draw_line(layer, lay, t):
    L = lay["line"]
    t_end = lay["eff_end"]
    if t < L["start"] or t > t_end:
        return
    exit_p = clamp((t_end - t) / lay["exit_dur"])
    exit_a = smooth(exit_p)
    exit_dy = -16.0 * (1 - exit_p) ** 2
    phase = lay["phase"]
    # underline first (behind chars)
    p = ease_out_cubic((t - lay["t_ul"]) / 0.55)
    if p > 0.005:
        tile = lay["underline"]
        cut = max(1, int(tile.width * p))
        part = tile.crop((0, 0, cut, tile.height))
        alpha_paste(layer, part, lay["ul_x0"] - 24, lay["ul_y"] - 20 + exit_dy, exit_a * 0.95)
    # icon
    icon_e = clamp((t - (L["start"] + 0.18)) / 0.45)
    if icon_e > 0:
        ia = smooth(icon_e) * exit_a * 0.92
        iy = lay["icon_y"] + 5 * math.sin(t * 1.1 + phase) + exit_dy
        isc = 0.82 + 0.18 * ease_out_back(icon_e, 1.2)
        tile = lay["icon"]
        if isc < 0.995:
            nw = max(1, int(tile.width * isc)); nh = max(1, int(tile.height * isc)); tile = tile.resize((nw, nh), Image.BICUBIC)
        alpha_paste(layer, tile, lay["icon_x"] + (92 - tile.width) / 2, iy, ia)
    # characters
    for it in lay["items"]:
        dt = t - it["t_enter"]
        if dt <= 0:
            continue
        m = it["meta"]; tile = m["tile"]
        gy_center = it["baseline_y"] - (m["asc"] - m["desc"]) / 2.0
        row_bob = 1.8 * math.sin(2 * math.pi * 0.45 * t + it["row_phase"])
        if dt < 0.26:
            e = dt / 0.26
            scale = 0.68 + 0.32 * ease_out_back(e, 1.65)
            op = exit_a * smooth(e)
            dy = (1 - ease_out_cubic(e)) * 26 + exit_dy + row_bob
            nw = max(1, int(tile.width * scale)); nh = max(1, int(tile.height * scale))
            tile2 = tile.resize((nw, nh), Image.BICUBIC)
            px = it["x"] + m["adv"] / 2.0 - (PAD + m["adv"] / 2.0) * scale
            # center-based scaling around glyph center for better visual
            px = it["x"] + m["adv"] / 2.0 - nw / 2.0
            py = gy_center - nh / 2.0 + dy
            alpha_paste(layer, tile2, px, py, op)
        else:
            # settled: optional tiny glow pulse for gold accents
            px = it["x"] - PAD
            py = it["baseline_y"] - m["asc"] - PAD + row_bob + exit_dy
            alpha_paste(layer, tile, px, py, exit_a)

def render_overlay(t, base_img=None, with_ambient=True):
    """Return RGBA overlay layer (or composited RGB if base_img provided)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if with_ambient:
        draw_ambient(layer, t)
        draw_wind(layer, t)
    # title/end card
    draw_title(layer, t)
    draw_end(layer, t)
    # lyrics: only one active, but loop all for safety
    for lay in LAYOUTS:
        L = lay["line"]
        if L["start"] <= t <= lay["eff_end"]:
            line_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            draw_line(line_layer, lay, t)
            layer.alpha_composite(line_layer)
    if base_img is None:
        return layer
    out = Image.alpha_composite(base_img.convert("RGBA"), layer).convert("RGB")
    return out