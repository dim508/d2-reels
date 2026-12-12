#!/usr/bin/env python3
"""Той шақыру — видео-шаблон (1080x1920, 35 с, H.264).

    python3 render.py                      # config.json -> out/<аты>_<палитра>.mp4
    python3 render.py клиент.json -o a.mp4 # басқа конфиг
    python3 render.py --palette көк-алтын   # палитраны уақытша ауыстыру
    python3 render.py --preview            # тек раскадровка (7 кадр) + обложка

Тәуелділіктер: python3, numpy, pillow, qrcode (тек 2GIS сілтемесі болса), ffmpeg.
"""
import argparse, datetime, json, math, os, random, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 35.0
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "assets", "fonts")

# ───────────────────────────── палитралар ─────────────────────────────
GOLD = [(140, 100, 34), (214, 176, 70), (252, 236, 168), (196, 150, 58), (240, 210, 128)]
PALETTES = {
    "ақ-алтын": dict(
        bg_center=(255, 252, 245), bg_edge=(232, 218, 188), dark=False,
        gold=[(112, 78, 20), (168, 122, 40), (222, 186, 104), (150, 106, 32), (196, 156, 72)],
        glow=(226, 184, 92), glow_a=0.32, text=(78, 56, 28), shadow=(120, 90, 40), shadow_a=0.0,
        pattern_a=0.075, particle=(210, 168, 80),
        card=(255, 253, 248), card_head=(170, 124, 42), card_head_text=(255, 249, 232),
        card_num=(112, 78, 20), card_sub=(140, 110, 70), qr=(60, 42, 14)),
    "көк-алтын": dict(
        bg_center=(30, 54, 108), bg_edge=(5, 12, 32), dark=True,
        gold=GOLD, glow=(236, 196, 96), glow_a=0.55, text=(246, 238, 218), shadow=(0, 0, 0), shadow_a=0.55,
        pattern_a=0.05, particle=(255, 222, 140),
        card=(252, 247, 234), card_head=(18, 38, 86), card_head_text=(244, 216, 140),
        card_num=(18, 38, 86), card_sub=(90, 100, 130), qr=(14, 30, 70)),
    "қызыл-алтын": dict(
        bg_center=(128, 22, 42), bg_edge=(36, 4, 12), dark=True,
        gold=GOLD, glow=(240, 190, 96), glow_a=0.55, text=(250, 236, 220), shadow=(20, 0, 4), shadow_a=0.55,
        pattern_a=0.05, particle=(255, 214, 140),
        card=(253, 247, 236), card_head=(118, 18, 36), card_head_text=(246, 214, 140),
        card_num=(118, 18, 36), card_sub=(130, 90, 90), qr=(90, 12, 28)),
}

DEFAULT_TEXTS = {
    "шақыру": "Шақыру",
    "сәлем": ["Құрметті", "ағайын-туыс,", "құда-жекжат,", "дос-жарандар!"],
    "негізгі": "Сіздерді аяулы қызымыз *{аты_ілік}* *{той_түрі_кіші}* тойына арналған "
               "салтанатты ақ дастарханымыздың қадірлі қонағы болуға шақырамыз!",
    "күні_тақырып": "Той салтанаты",
    "уақыт_тақырып": "басталуы",
    "мекенжай_тақырып": "Мекенжайымыз",
    "qr_жазу": "2GIS картасын ашу үшін сканерлеңіз",
    "иелері_тақырып": "Той иелері:",
    "соңы": ["Келіңіздер,", "күтеміз!"],
}

MONTHS = ["қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым", "шілде", "тамыз",
          "қыркүйек", "қазан", "қараша", "желтоқсан"]
WEEKDAYS = ["Дүйсенбі", "Сейсенбі", "Сәрсенбі", "Бейсенбі", "Жұма", "Сенбі", "Жексенбі"]


# ───────────────────────────── көмекшілер ─────────────────────────────
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def prog(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_io(x):
    x = clamp(x); return x * x * (3 - 2 * x)

def ease_back(x):
    x = clamp(x); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def lerp(a, b, k):
    return a + (b - a) * k

def env(t, a, b, fin=0.5, fout=0.5):
    """Сахна көрінуі: a..a+fin пайда болады, b-fout..b жоғалады."""
    return ease_io(prog(t, a, a + fin)) * (1 - ease_io(prog(t, b - fout, b)))

try:
    from PIL import features as _pf
    FEAT = ["lnum", "kern", "liga"] if _pf.check("raqm") else None
except Exception:
    FEAT = None

_font_cache = {}
def font(name, size, weight=None):
    key = (name, int(size), weight)
    if key not in _font_cache:
        f = ImageFont.truetype(os.path.join(FONT_DIR, name), int(size))
        if weight is not None:
            try:
                f.set_variation_by_axes([weight])
            except Exception:
                pass
        _font_cache[key] = f
    return _font_cache[key]

def F_serif(size, w=600):  return font("CormorantGaramond.ttf", size, w)
def F_italic(size, w=600): return font("CormorantGaramond-Italic.ttf", size, w)
def F_sans(size, w=500):   return font("Montserrat.ttf", size, w)


def kz_genitive(name):
    """Ілік септік: Аружан → Аружанның, Әсем → Әсемнің, Айгүл → Айгүлдің."""
    name = name.strip()
    if not name:
        return name
    low = name.lower()
    back = set("аоұыяю"); front = set("әөүіеэ")
    hard = True
    for ch in reversed(low):
        if ch in back: hard = True; break
        if ch in front: hard = False; break
    last = low[-1]
    vowels = set("аәоөұүыіеэиуяю")
    if last in vowels or last in "мнң":
        suf = "ның" if hard else "нің"
    elif last in "жзлрй":
        suf = "дың" if hard else "дің"
    else:
        suf = "тың" if hard else "тің"
    return name + suf


def parse_date(s):
    m = re.match(r"\s*(\d{1,2})\s+([^\s\d]+)\s+(\d{4})", s or "")
    if not m:
        return None
    word = m.group(2).lower()
    for i, mn in enumerate(MONTHS):
        if word.startswith(mn[:4]):
            try:
                return datetime.date(int(m.group(3)), i + 1, int(m.group(1)))
            except ValueError:
                return None
    return None


# ───────────────────────────── алтын бояу ─────────────────────────────
def gold_rgb(w, h, P, phase=0.0):
    y = np.linspace(0, 1, h, dtype=np.float32)
    stops = P["gold"]; pos = np.linspace(0, 1, len(stops))
    col = np.stack([np.interp(y, pos, [c[i] for c in stops]) for i in range(3)], -1).astype(np.float32)
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    sheen = 1 + 0.10 * np.sin((x * 2.2 + y[:, None] * 1.4 + phase) * math.pi)
    return np.clip(col[:, None, :] * sheen[..., None], 0, 255)

def colorize(mask, P, style="gold", glow=True, glow_r=None):
    """L-маска → RGBA (алтын/мәтін + жұмсақ жарқыл)."""
    mask = mask.convert("L")
    w, h = mask.size
    a = np.asarray(mask, np.float32) / 255.0
    if style == "gold":
        rgb = gold_rgb(w, h, P)
    else:
        rgb = np.empty((h, w, 3), np.float32); rgb[:] = P["text"] if style == "text" else style
    top = np.dstack([rgb, a * 255]).astype(np.uint8)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if style == "text" and P["shadow_a"] > 0:
        sh = mask.filter(ImageFilter.GaussianBlur(6))
        sa = np.asarray(sh, np.float32) * P["shadow_a"]
        s = np.zeros((h, w, 4), np.float32); s[..., :3] = P["shadow"]; s[..., 3] = sa
        out = Image.alpha_composite(out, Image.fromarray(s.astype(np.uint8), "RGBA"))
    if glow:
        r = glow_r or max(6, h // 18)
        g = np.asarray(mask.filter(ImageFilter.GaussianBlur(r)), np.float32)
        ga = P["glow_a"] * (1.0 if style == "gold" else 0.45)
        s = np.zeros((h, w, 4), np.float32); s[..., :3] = P["glow"]; s[..., 3] = np.clip(g * ga * 1.4, 0, 255)
        out = Image.alpha_composite(out, Image.fromarray(s.astype(np.uint8), "RGBA"))
    return Image.alpha_composite(out, Image.fromarray(top, "RGBA"))


def pad(img, p):
    out = Image.new(img.mode, (img.width + 2 * p, img.height + 2 * p), 0)
    out.paste(img, (p, p)); return out


# ───────────────────────────── мәтін ─────────────────────────────
def text_mask(text, f, tracking=0):
    asc, desc = f.getmetrics()
    widths = [f.getlength(c) for c in text]
    w = int(sum(widths) + tracking * max(0, len(text) - 1)) + 4
    hgt = asc + desc + 4
    m = Image.new("L", (max(w, 1), hgt), 0); d = ImageDraw.Draw(m)
    if tracking == 0:
        widths = None
        w = int(f.getlength(text, features=FEAT)) + 4
        m = Image.new("L", (max(w, 1), hgt), 0); d = ImageDraw.Draw(m)
        d.text((2, 2), text, font=f, fill=255, features=FEAT)
    else:
        x = 2
        for c, cw in zip(text, widths):
            d.text((x, 2), c, font=f, fill=255, features=FEAT); x += cw + tracking
    bb = m.getbbox()
    if bb:  # тек тік бағытта қиамыз (сызық биіктігі тұрақты болсын)
        m = m.crop((bb[0], 0, bb[2], hgt))
    return m

def text_el(text, f, P, style="gold", tracking=0, glow=True, max_w=None):
    if max_w:
        size = f.size
        while text_mask(text, f, tracking).width > max_w and size > 20:
            size = int(size * 0.94); f = font(os.path.basename(f.path), size, _axis(f))
    m = text_mask(text, f, tracking)
    p = max(16, m.height // 4)
    return colorize(pad(m, p), P, style, glow)

def _axis(f):
    for k, v in _font_cache.items():
        if v is f:
            return k[2]
    return None

def paragraph(text, f, P, max_w=900, line_h=None, gold_font=None):
    """*жұлдызша* ішіндегі сөздер алтынмен. Әр жолды бөлек RGBA ретінде қайтарады."""
    tokens = []
    for part in re.split(r"(\*[^*]+\*)", text):
        if not part:
            continue
        gold = part.startswith("*") and part.endswith("*")
        for wd in part.strip("*").split():
            tokens.append((wd, gold))
    gf = gold_font or f
    space = f.getlength(" ")
    lines, cur, cw = [], [], 0
    for wd, g in tokens:
        ww = (gf if g else f).getlength(wd)
        add = ww + (space if cur else 0)
        if cur and cw + add > max_w:
            lines.append(cur); cur, cw = [], 0; add = ww
        cur.append((wd, g, ww)); cw += add
    if cur:
        lines.append(cur)
    asc, desc = f.getmetrics()
    lh = line_h or int((asc + desc) * 1.12)
    out = []
    for ln in lines:
        tw = int(sum(x[2] for x in ln) + space * (len(ln) - 1)) + 8
        mg = Image.new("L", (tw, asc + desc + 10), 0); mt = mg.copy()
        dg, dt = ImageDraw.Draw(mg), ImageDraw.Draw(mt)
        x = 4
        for wd, g, ww in ln:
            if g:
                dg.text((x, 4 + asc - gf.getmetrics()[0]), wd, font=gf, fill=255)
            else:
                dt.text((x, 4), wd, font=f, fill=255)
            x += ww + space
        p = 24
        img = colorize(pad(mt, p), P, "text", True)
        img = Image.alpha_composite(img, colorize(pad(mg, p), P, "gold", True))
        out.append(img)
    return out, lh


# ───────────────────────────── ою-өрнек ─────────────────────────────
def horn_path(mirror=1, n=260):
    """Қошқар мүйіз: тік сабақ → екі жаққа иіріліп кететін мүйіз (бірлік өлшем, негізі (0,0), жоғары қарайды)."""
    pts = []
    for i in range(30):  # сабақ
        k = i / 30; pts.append((0.0, -0.42 * k, 0.055 - 0.005 * k))
    cx, cy, r0, kk = 0.22, -0.42, 0.22, 0.22
    for i in range(n):
        s = i / (n - 1) * 2.25 * math.pi
        th = math.pi - s
        r = r0 * math.exp(-kk * s)
        x = cx + r * math.cos(th); y = cy - r * math.sin(th)
        wdt = 0.05 * (1 - s / (2.25 * math.pi)) + 0.014
        pts.append((x * mirror, y, wdt))
    return pts

def stamp_motif(d, ox, oy, scale, ang, ss=1.0, extra=True):
    """Мотивті ImageDraw-ға шеңберлермен «басу». ang — радиан, 0 = жоғары."""
    ca, sa = math.cos(ang), math.sin(ang)
    def tr(x, y):
        return ox + (x * ca - y * sa) * scale, oy + (x * sa + y * ca) * scale
    for mir in (1, -1):
        for x, y, wd in horn_path(mir):
            px, py = tr(x, y); r = wd * scale * 0.5 * ss
            d.ellipse((px - r, py - r, px + r, py + r), fill=255)
    if extra:
        # жоғарыдағы ромб пен төменгі бүршік
        for (x, y, s) in ((0, -0.66, 0.05), (0, 0.07, 0.035)):
            px, py = tr(x, y); r = s * scale
            pts = [tr(x, y - s * 1.3), tr(x + s, y), tr(x, y + s * 1.3), tr(x - s, y)]
            d.polygon(pts, fill=255)

def ring(d, cx, cy, r, w):
    d.ellipse((cx - r - w / 2, cy - r - w / 2, cx + r + w / 2, cy + r + w / 2), outline=255, width=max(1, int(w)))

def dots_ring(d, cx, cy, r, n, dr, off=0.0):
    for i in range(n):
        a = 2 * math.pi * i / n + off
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.ellipse((x - dr, y - dr, x + dr, y + dr), fill=255)

def diamond(d, x, y, s, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(0, -1.4), (1, 0), (0, 1.4), (-1, 0)]
    d.polygon([(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts], fill=255)

def medallion_mask(size=1000, ss=2):
    S = size * ss; c = S / 2
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    ring(d, c, c, 0.205 * S, 0.006 * S)
    ring(d, c, c, 0.225 * S, 0.003 * S)
    for i in range(8):
        a = 2 * math.pi * i / 8
        bx, by = c + 0.235 * S * math.sin(a), c - 0.235 * S * math.cos(a)
        stamp_motif(d, bx, by, 0.24 * S, a)
        a2 = a + math.pi / 8
        diamond(d, c + 0.30 * S * math.sin(a2), c - 0.30 * S * math.cos(a2), 0.016 * S, a2)
        dots_ring(d, c, c, 0.345 * S, 1, 0.006 * S, a2 - math.pi / 2)
    ring(d, c, c, 0.425 * S, 0.004 * S)
    dots_ring(d, c, c, 0.44 * S, 64, 0.0045 * S)
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        bx, by = c + 0.452 * S * math.sin(a), c - 0.452 * S * math.cos(a)
        stamp_motif(d, bx, by, 0.075 * S, a, extra=False)
    ring(d, c, c, 0.495 * S, 0.003 * S)
    return m.resize((size, size), Image.LANCZOS)

def shanyraq_mask(size=420, ss=3):
    S = size * ss; c = S / 2
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    R_out, R_in = 0.40 * S, 0.33 * S
    # уықтар
    for i in range(36):
        a = 2 * math.pi * i / 36
        x1, y1 = c + R_out * math.cos(a), c + R_out * math.sin(a)
        x2, y2 = c + 0.49 * S * math.cos(a), c + 0.49 * S * math.sin(a)
        d.line((x1, y1, x2, y2), fill=255, width=int(0.012 * S))
        d.ellipse((x2 - 0.009 * S, y2 - 0.009 * S, x2 + 0.009 * S, y2 + 0.009 * S), fill=255)
    # шеңбер (сыртқы құрсау)
    d.ellipse((c - R_out, c - R_out, c + R_out, c + R_out), fill=255)
    d.ellipse((c - R_in, c - R_in, c + R_in, c + R_in), fill=0)
    inner = 0.355 * S
    d.ellipse((c - inner, c - inner, c + inner, c + inner), outline=0, width=int(0.006 * S))
    # күлдіреуіш: екі бағытта үш-үштен иілген тақтай
    bars = Image.new("L", (S, S), 0); db = ImageDraw.Draw(bars)
    bw = int(0.045 * S)
    for vertical in (False, True):
        for off in (-0.115, 0.0, 0.115):
            pts = []
            for k in range(81):
                u = -1 + 2 * k / 80
                along = u * R_in
                across = off * S - 0.035 * S * (1 - u * u)
                pts.append((c + across, c + along) if vertical else (c + along, c + across))
            db.line(pts, fill=255, width=bw, joint="curve")
            # ортасынан жіңішке ойық — сәндік сызық
    groove = Image.new("L", (S, S), 0); dg = ImageDraw.Draw(groove)
    for vertical in (False, True):
        for off in (-0.115, 0.0, 0.115):
            pts = []
            for k in range(81):
                u = -1 + 2 * k / 80
                along = u * R_in; across = off * S - 0.035 * S * (1 - u * u)
                pts.append((c + across, c + along) if vertical else (c + along, c + across))
            dg.line(pts, fill=255, width=int(0.012 * S), joint="curve")
    clip = Image.new("L", (S, S), 0)
    ImageDraw.Draw(clip).ellipse((c - R_in - 2, c - R_in - 2, c + R_in + 2, c + R_in + 2), fill=255)
    b = np.asarray(bars, np.float32) * (np.asarray(clip, np.float32) / 255)
    g = np.asarray(groove, np.float32) * (np.asarray(clip, np.float32) / 255)
    b = np.clip(b - g * 0.75, 0, 255)
    mm = np.maximum(np.asarray(m, np.float32), b)
    return Image.fromarray(mm.astype(np.uint8)).resize((size, size), Image.LANCZOS)

def divider_mask(w=520, h=70, ss=3):
    S = ss; m = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(m)
    cx, cy = w * S / 2, h * S / 2
    for sgn in (-1, 1):
        d.line((cx + sgn * 46 * S, cy, cx + sgn * (w / 2 - 22) * S, cy), fill=255, width=int(2.2 * S))
        diamond(d, cx + sgn * (w / 2 - 14) * S, cy, 6 * S)
        diamond(d, cx + sgn * 40 * S, cy, 4 * S)
    for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        stamp_motif(d, cx, cy, 30 * S, a, extra=False)
    return m.resize((w, h), Image.LANCZOS)

def corner_mask(s=230, ss=3):
    S = s * ss; m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    o = 0.12 * S
    stamp_motif(d, o, o, 0.62 * S, math.radians(135))
    for k in (1, 2):
        stamp_motif(d, o + k * 0.30 * S, 0.06 * S, 0.17 * S, math.radians(90), extra=False)
        stamp_motif(d, 0.06 * S, o + k * 0.30 * S, 0.17 * S, math.radians(180), extra=False)
    return m.resize((s, s), Image.LANCZOS)

def border_mask():
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for ins, wd in ((40, 3), (54, 1)):
        d.rectangle((ins, ins, W - ins, H - ins), outline=255, width=wd)
    cm = corner_mask()
    # бұрыштардағы сызықтарды тазалау, орнына өрнек
    cut = 150
    for x0, y0 in ((0, 0), (W - cut, 0), (0, H - cut), (W - cut, H - cut)):
        d.rectangle((x0, y0, x0 + cut, y0 + cut), fill=0)
    for fx, fy in ((False, False), (True, False), (False, True), (True, True)):
        c = cm
        if fx: c = c.transpose(Image.FLIP_LEFT_RIGHT)
        if fy: c = c.transpose(Image.FLIP_TOP_BOTTOM)
        x = W - c.width - 22 if fx else 22
        y = H - c.height - 22 if fy else 22
        m.paste(255, (x, y), c)
    # жиектің ортасындағы кішкене ромбтар
    for x, y in ((W / 2, 40), (W / 2, H - 40), (40, H / 2), (W - 40, H / 2)):
        diamond(d, x, y, 9)
    return m

def pin_mask(s=140, ss=3):
    S = s * ss; m = Image.new("L", (S, int(S * 1.3)), 0); d = ImageDraw.Draw(m)
    cx, cy, r = S / 2, S * 0.48, S * 0.40
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    d.polygon([(cx - r * 0.82, cy + r * 0.55), (cx + r * 0.82, cy + r * 0.55), (cx, S * 1.26)], fill=255)
    ri = r * 0.42
    d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), fill=0)
    return m.resize((s, int(s * 1.3)), Image.LANCZOS)

def clock_mask(s=80, ss=3):
    S = s * ss; m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m); c = S / 2
    d.ellipse((S * 0.06, S * 0.06, S * 0.94, S * 0.94), outline=255, width=int(S * 0.07))
    d.line((c, c, c, S * 0.24), fill=255, width=int(S * 0.07))
    d.line((c, c, S * 0.70, c + S * 0.06), fill=255, width=int(S * 0.07))
    d.ellipse((c - S * 0.05, c - S * 0.05, c + S * 0.05, c + S * 0.05), fill=255)
    return m.resize((s, s), Image.LANCZOS)


# ───────────────────────────── спрайттар ─────────────────────────────
def bokeh_sprite(r, color):
    s = int(r * 4) | 1; c = s / 2
    yy, xx = np.mgrid[0:s, 0:s]; d = np.hypot(xx - c, yy - c) / r
    a = np.clip(np.exp(-d * d * 1.6) * 255, 0, 255)
    img = np.zeros((s, s, 4), np.uint8); img[..., :3] = color; img[..., 3] = a
    return Image.fromarray(img, "RGBA")

def star_sprite(r, color):
    s = int(r * 2.4) | 1; c = s / 2
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32); dx, dy = (xx - c) / r, (yy - c) / r
    a = np.exp(-(dx * dx) * 260) * np.exp(-np.abs(dy) * 3.2) + np.exp(-(dy * dy) * 260) * np.exp(-np.abs(dx) * 3.2)
    a += np.exp(-(dx * dx + dy * dy) * 30) * 0.9
    img = np.zeros((s, s, 4), np.uint8); img[..., :3] = color
    img[..., :3] = np.clip(np.array(color) * 0.5 + 127, 0, 255)
    img[..., 3] = np.clip(a * 255, 0, 255)
    return Image.fromarray(img, "RGBA")


# ───────────────────────────── композиция ─────────────────────────────
def mul_alpha(img, k):
    if k >= 0.999:
        return img
    a = img.getchannel("A").point(lambda v: int(v * k))
    img = img.copy(); img.putalpha(a); return img

def put(canvas, img, cx, cy, alpha=1.0, scale=1.0, rot=0.0, anchor="c"):
    if alpha <= 0.004 or img is None:
        return
    if abs(scale - 1) > 1e-3:
        img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.01:
        img = img.rotate(rot, Image.BICUBIC, expand=True)
    img = mul_alpha(img, alpha)
    x0 = round(cx - img.width / 2) if anchor == "c" else round(cx)
    y0 = round(cy - img.height / 2) if anchor == "c" else round(cy)
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = min(img.width, W - x0), min(img.height, H - y0)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    if (sx0, sy0, sx1, sy1) != (0, 0, img.width, img.height):
        img = img.crop((sx0, sy0, sx1, sy1))
    canvas.alpha_composite(img, (x0 + sx0, y0 + sy0))


class Invitation:
    def __init__(self, cfg, palette=None):
        self.cfg = cfg
        name = palette or cfg.get("түс_палитрасы", "көк-алтын")
        if name not in PALETTES:
            sys.exit(f"Белгісіз палитра: {name}. Бар: {', '.join(PALETTES)}")
        self.pal_name = name
        self.P = P = PALETTES[name]
        T = dict(DEFAULT_TEXTS); T.update(cfg.get("мәтіндер") or {})
        аты = cfg.get("аты", "").strip()
        тт = cfg.get("той_түрі", "").strip()
        subs = {"аты": аты, "аты_ілік": kz_genitive(аты), "той_түрі": тт,
                "той_түрі_кіші": тт[:1].lower() + тт[1:], "той_иелері": cfg.get("той_иелері", "")}
        def fmt(s):
            for k, v in subs.items():
                s = s.replace("{" + k + "}", v)
            return s
        self.T = {k: ([fmt(x) for x in v] if isinstance(v, list) else fmt(v)) for k, v in T.items()}
        self.subs = subs
        self.date = parse_date(cfg.get("күні", ""))
        self._build()

    # ─── статикалық элементтер ───
    def _build(self):
        P, T, cfg = self.P, self.T, self.cfg
        self.bg = self._background()
        self.medal = colorize(pad(medallion_mask(1000), 40), P, "gold", glow_r=14)
        md = np.hypot(*np.mgrid[-540:540, -540:540]).astype(np.float32) / 540.0
        self.medal_dist = md
        self.shan = colorize(pad(shanyraq_mask(420), 40), P, "gold", glow_r=16)
        self.border = colorize(border_mask(), P, "gold", glow_r=8)
        self.divider = colorize(pad(divider_mask(), 20), P, "gold", glow_r=8)
        self.bokeh = [bokeh_sprite(r, P["particle"]) for r in (3, 5, 7, 10, 14)]
        self.stars = [star_sprite(r, P["particle"]) for r in (16, 24, 34)]
        rnd = random.Random(7)
        self.parts = [dict(x=rnd.uniform(60, W - 60), y=rnd.uniform(0, H), v=rnd.uniform(12, 40),
                           s=rnd.randrange(5), ph=rnd.uniform(0, 6.28), f=rnd.uniform(0.5, 1.4),
                           sw=rnd.uniform(10, 40)) for _ in range(46)]
        # 1-сахна
        self.t_shaqyru = text_el(T["шақыру"], F_italic(190, 600), P, tracking=2, max_w=880)
        # 2-сахна
        L = T["сәлем"]
        self.s2 = [text_el(L[0], F_italic(150, 600), P, max_w=900)] + \
                  [text_el(x, F_serif(88, 600), P, "text", max_w=920) for x in L[1:]]
        # 3-сахна
        self.s3, self.s3_lh = paragraph(T["негізгі"], F_serif(76, 600), P, max_w=910,
                                        gold_font=F_italic(84, 700))
        # 4-сахна
        self.s4_label = text_el(self.subs["той_түрі"].upper(), F_sans(46, 600), P, tracking=9, max_w=900)
        self.s4_name = text_el(self.subs["аты"], F_italic(280, 700), P, max_w=920, glow=True)
        self.s4_name_core = None
        self.sparks = [dict(a=rnd.uniform(0, 6.28), r=rnd.uniform(150, 470), y=rnd.uniform(-180, 180),
                            t0=rnd.uniform(0.2, 4.2), life=rnd.uniform(0.7, 1.4), s=rnd.randrange(3))
                       for _ in range(34)]
        # 5-сахна
        self._calendar()
        self.s5_label = text_el(T["күні_тақырып"], F_italic(84, 600), P, max_w=900)
        self.s5_time = text_el(cfg.get("уақыты", ""), F_serif(150, 700), P)
        self.s5_tlabel = text_el(T["уақыт_тақырып"].upper(), F_sans(34, 500), P, "text", tracking=7)
        self.clock = colorize(pad(clock_mask(84), 20), P, "gold", glow_r=8)
        # 6-сахна
        self.pin = colorize(pad(pin_mask(130), 24), P, "gold", glow_r=10)
        self.s6_label = text_el(T["мекенжай_тақырып"], F_italic(84, 600), P, max_w=900)
        link = (cfg.get("2gis_сілтеме") or "").strip()
        self.qr = self._qr(link) if link else None
        size = 66 if self.qr else 78
        self.s6_addr, self.s6_lh = paragraph(cfg.get("мекенжай", ""), F_serif(size, 600), P, max_w=880)
        self.s6_cap = text_el(T["qr_жазу"], F_sans(30, 500), P, "text", max_w=900, glow=False) if self.qr else None
        # 7-сахна
        self.s7_label = text_el(T["иелері_тақырып"], F_italic(96, 600), P, max_w=900)
        self.s7_names, self.s7_lh = paragraph(self.subs["той_иелері"], F_serif(92, 600), P, max_w=900)
        self.s7_end = [text_el(x, F_italic(150, 700), P, max_w=920) for x in T["соңы"]]
        # су белгісі
        wm = cfg.get("су_белгісі", "@d2imsh")
        self.wm = None
        if cfg.get("су_белгісі_қосулы", True) and wm:
            self.wm = colorize(pad(text_mask(wm, F_sans(28, 600), 1), 8), P, "text", glow=False)

    def _background(self):
        P = self.P
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.clip(np.hypot((xx - W / 2) / W, (yy - H * 0.45) / (H * 0.75)) * 1.25, 0, 1) ** 1.3
        c0, c1 = np.array(P["bg_center"], np.float32), np.array(P["bg_edge"], np.float32)
        rgb = c0 * (1 - d[..., None]) + c1 * d[..., None]
        # ою-өрнек фактурасы
        tile = Image.new("L", (360, 360), 0); dt = ImageDraw.Draw(tile)
        for (cx, cy) in ((0, 0), (360, 0), (0, 360), (360, 360), (180, 180)):
            for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
                stamp_motif(dt, cx, cy, 70, a, extra=False)
            diamond(dt, cx, cy, 6)
        for (cx, cy) in ((180, 0), (0, 180), (360, 180), (180, 360)):
            diamond(dt, cx, cy, 8)
        tile = tile.filter(ImageFilter.GaussianBlur(0.6))
        tl = np.tile(np.asarray(tile, np.float32) / 255, (H // 360 + 1, W // 360 + 2))[:H, 60:60 + W]
        gold = np.array(P["gold"][2] if P["dark"] else P["gold"][1], np.float32)
        k = (tl * P["pattern_a"] * (0.55 + 0.45 * (1 - d)))[..., None]
        rgb = rgb * (1 - k) + gold * k
        # шу (бандинг болмас үшін)
        rgb += np.random.default_rng(1).normal(0, 1.2, rgb.shape).astype(np.float32)
        a = np.full((H, W, 1), 255, np.float32)
        return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a], -1).astype(np.uint8), "RGBA")

    def _qr(self, link):
        try:
            import qrcode
        except ImportError:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "qrcode"], check=False)
            import qrcode
        q = qrcode.QRCode(border=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10)
        q.add_data(link); q.make(fit=True)
        mat = np.array(q.get_matrix(), bool)
        n = mat.shape[0]; S = 300; cell = S / n
        img = Image.new("RGBA", (S, S), (255, 255, 255, 255)); d = ImageDraw.Draw(img)
        for i in range(n):
            for j in range(n):
                if mat[i, j]:
                    d.rectangle((j * cell, i * cell, (j + 1) * cell - 0.01, (i + 1) * cell - 0.01), fill=self.P["qr"])
        card = Image.new("RGBA", (380, 380), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
        dc.rounded_rectangle((0, 0, 379, 379), 34, fill=(255, 255, 255, 255))
        card.alpha_composite(img, (40, 40))
        frame = Image.new("L", (380, 380), 0)
        ImageDraw.Draw(frame).rounded_rectangle((3, 3, 376, 376), 32, outline=255, width=6)
        card.alpha_composite(colorize(frame, self.P, "gold", glow=False))
        out = Image.new("RGBA", (460, 460), (0, 0, 0, 0))
        sh = Image.new("L", (460, 460), 0); ImageDraw.Draw(sh).rounded_rectangle((40, 50, 420, 430), 34, fill=150)
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        shadow = Image.new("RGBA", (460, 460), (0, 0, 0, 0)); shadow.putalpha(sh)
        out.alpha_composite(shadow); out.alpha_composite(card, (40, 40))
        return out

    def _calendar(self):
        P = self.P; cw, ch = 600, 640
        dt = self.date
        def page(day_txt, month_txt, sub_txt):
            img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
            d.rounded_rectangle((0, 0, cw - 1, ch - 1), 36, fill=P["card"] + (255,))
            d.rounded_rectangle((0, 0, cw - 1, 170), 36, fill=P["card_head"] + (255,))
            d.rectangle((0, 120, cw - 1, 170), fill=P["card_head"] + (255,))
            mt = text_mask(month_txt, F_sans(60, 700), 10)
            img.paste(P["card_head_text"], ((cw - mt.width) // 2, 92 - mt.height // 2 + 6), mt)
            f = F_serif(330, 700); dm = text_mask(day_txt, f)
            while dm.width > cw - 60:
                f = font("CormorantGaramond.ttf", int(f.size * 0.9), 700); dm = text_mask(day_txt, f)
            bb = dm.getbbox() or (0, 0, dm.width, dm.height)
            dm = dm.crop((0, bb[1], dm.width, bb[3]))
            img.paste(P["card_num"], ((cw - dm.width) // 2, 170 + (380 - dm.height) // 2), dm)
            if sub_txt:
                sm = text_mask(sub_txt, F_sans(36, 600), 5)
                img.paste(P["card_sub"], ((cw - sm.width) // 2, 560 - sm.height // 2), sm)
            # ішкі алтын жиек
            fr = Image.new("L", (cw, ch), 0)
            ImageDraw.Draw(fr).rounded_rectangle((14, 184, cw - 15, ch - 15), 24, outline=255, width=3)
            img.alpha_composite(colorize(fr, P, "gold", glow=False))
            return img
        if dt:
            sub = f"{dt.year} · {WEEKDAYS[dt.weekday()].upper()}"
            front = page(str(dt.day), MONTHS[dt.month - 1].upper(), sub)
            pv = dt - datetime.timedelta(days=1)
            back = page(str(pv.day), MONTHS[pv.month - 1].upper(), f"{pv.year} · {WEEKDAYS[pv.weekday()].upper()}")
        else:
            front = page(self.cfg.get("күні", ""), "", "")
            back = None
        sh = Image.new("L", (cw + 100, ch + 100), 0)
        ImageDraw.Draw(sh).rounded_rectangle((50, 66, cw + 50, ch + 62), 36, fill=170 if P["dark"] else 90)
        sh = sh.filter(ImageFilter.GaussianBlur(22))
        shadow = Image.new("RGBA", sh.size, (0, 0, 0, 0)); shadow.putalpha(sh)
        self.cal_shadow, self.cal_front, self.cal_back = shadow, front, back
        rm = Image.new("L", (cw, 90), 0); dr = ImageDraw.Draw(rm)
        for x in (150, cw - 150):
            dr.rounded_rectangle((x - 14, 4, x + 14, 80), 14, outline=255, width=8)
        self.cal_rings = colorize(pad(rm, 12), P, "gold", glow_r=6)
        self.cal_size = (cw, ch)

    # ─── бір кадр ───
    def frame(self, t):
        P = self.P
        cv = self.bg.copy()
        self._particles(cv, t)

        # медальон: 1-сахнада ашылады, кейін фон ретінде баяу айналады
        reveal = ease_out(prog(t, 0.0, 1.9))
        a_med = lerp(1.0, 0.13, ease_io(prog(t, 2.5, 3.5)))
        a_med += (0.22 if P["dark"] else 0.12) * env(t, 15.0, 20.1, 0.7, 0.6) + 0.17 * prog(t, 31.0, 32.5)
        rot = -50 * (1 - ease_out(prog(t, 0, 2.4))) + 2.2 * max(0, t - 2.4)
        sc = lerp(0.70, 0.92, ease_out(prog(t, 0, 2.4))) + 0.1 * ease_io(prog(t, 2.5, 3.6))
        med = self.medal
        if reveal < 0.999:
            R = reveal * 1.08
            k = np.clip((R - self.medal_dist) / 0.07, 0, 1)
            arr = np.asarray(med).copy()
            arr[..., 3] = (arr[..., 3] * k).astype(np.uint8)
            med = Image.fromarray(arr, "RGBA")
        put(cv, med, W / 2, 900, a_med, sc, rot)

        # жиектеме
        put(cv, self.border, W / 2, H / 2, ease_io(prog(t, 0.4, 1.6)))

        # шаңырақ: ортада пайда болып, жоғарыға эмблема болып көтеріледі
        k_up = ease_io(prog(t, 2.6, 3.5))
        a_sh = ease_out(prog(t, 0.6, 1.6))
        s_sh = lerp(0.6, 1.0, ease_back(prog(t, 0.6, 1.7)))
        s_sh = lerp(s_sh, 0.40, k_up)
        y_sh = lerp(900, 300, k_up)
        put(cv, self.shan, W / 2, y_sh, a_sh, s_sh, -20 * (1 - ease_out(prog(t, 0.6, 2.0))))
        put(cv, self.divider, W / 2, 432, ease_io(prog(t, 3.2, 3.9)) * 0.9)

        # 1) Шақыру
        a1 = ease_out(prog(t, 1.5, 2.4)) * (1 - ease_io(prog(t, 2.6, 3.1)))
        put(cv, self.t_shaqyru, W / 2, 1480 - 40 * (1 - ease_out(prog(t, 1.5, 2.4))), a1,
            lerp(1.08, 1.0, ease_out(prog(t, 1.5, 2.6))))

        # 2) Құрметті ...
        e = env(t, 3.1, 8.1, 0.4, 0.5)
        if e > 0:
            ys = [720, 900, 1012, 1124]
            for i, el in enumerate(self.s2):
                k = ease_out(prog(t, 3.3 + i * 0.4, 4.1 + i * 0.4))
                put(cv, el, W / 2, ys[min(i, 3)] + (i - 3) * 112 * (i > 3) + 30 * (1 - k), e * k)
            put(cv, self.divider, W / 2, 1270, e * ease_out(prog(t, 5.0, 5.8)), lerp(0.6, 1, ease_out(prog(t, 5.0, 5.8))))

        # 3) негізгі мәтін
        e = env(t, 8.0, 15.1, 0.3, 0.5)
        if e > 0:
            n = len(self.s3); lh = self.s3_lh
            y0 = 960 - (n - 1) * lh / 2
            for i, el in enumerate(self.s3):
                k = ease_out(prog(t, 8.3 + i * 0.32, 9.1 + i * 0.32))
                put(cv, el, W / 2, y0 + i * lh + 24 * (1 - k), e * k)

        # 4) есім
        e = env(t, 15.0, 20.1, 0.3, 0.5)
        if e > 0:
            lt = t - 15.0
            put(cv, self.s4_label, W / 2, 700, e * ease_out(prog(lt, 0.2, 1.0)))
            k = ease_out(prog(lt, 0.3, 1.5))
            name = self._shine(self.s4_name, lt)
            pulse = 1 + 0.012 * math.sin(lt * 2.2)
            put(cv, name, W / 2, 930, e * k, lerp(0.82, 1.0, k) * pulse)
            put(cv, self.divider, W / 2, 1150, e * ease_out(prog(lt, 1.2, 2.0)), lerp(0.5, 1, ease_out(prog(lt, 1.2, 2.0))))
            for sp in self.sparks:
                u = (lt - sp["t0"]) / sp["life"]
                if 0 < u < 1:
                    a = math.sin(u * math.pi)
                    x = W / 2 + math.cos(sp["a"]) * sp["r"]
                    y = 930 + sp["y"] - 30 * u
                    put(cv, self.stars[sp["s"]], x, y, e * a, 0.6 + 0.6 * a, 45 * u)

        # 5) күн мен уақыт
        e = env(t, 20.0, 26.1, 0.3, 0.5)
        if e > 0:
            lt = t - 20.0
            put(cv, self.s5_label, W / 2, 520, e * ease_out(prog(lt, 0.1, 0.8)))
            k = ease_back(prog(lt, 0.2, 1.0)); ka = ease_out(prog(lt, 0.2, 0.7))
            cy = 930 + 60 * (1 - ka)
            put(cv, self.cal_shadow, W / 2, cy + 10, e * ka, lerp(0.85, 1, k))
            put(cv, self.cal_front, W / 2, cy, e * ka, lerp(0.85, 1, k))
            if self.cal_back is not None:
                f = ease_io(prog(lt, 1.15, 1.9))
                if f < 1:
                    cw, ch = self.cal_size
                    hh = max(1, int(ch * (1 - f)))
                    leaf = self.cal_back.resize((cw, hh), Image.BILINEAR)
                    if f > 0:
                        dark = Image.new("RGBA", leaf.size, (0, 0, 0, int(110 * f)))
                        leaf = Image.alpha_composite(leaf, Image.composite(dark, Image.new("RGBA", leaf.size, 0), leaf.getchannel("A")))
                    sc5 = lerp(0.85, 1, k)
                    put(cv, leaf, W / 2 - cw * sc5 / 2, cy - ch * sc5 / 2, e * ka, sc5, anchor="tl")
            put(cv, self.cal_rings, W / 2, cy - self.cal_size[1] / 2 + 6, e * ka)
            kt = ease_out(prog(lt, 2.2, 3.0))
            put(cv, self.s5_tlabel, W / 2, 1325, e * kt)
            tw = self.s5_time.width; cwid = self.clock.width
            total = tw + cwid - 30
            put(cv, self.clock, W / 2 - total / 2 + cwid / 2, 1440 + 20 * (1 - kt), e * kt, 1, -90 * (1 - kt))
            put(cv, self.s5_time, W / 2 + total / 2 - tw / 2, 1440 + 20 * (1 - kt), e * kt)

        # 6) мекенжай
        e = env(t, 26.0, 31.1, 0.3, 0.5)
        if e > 0:
            lt = t - 26.0
            has_qr = self.qr is not None
            py = 560 if has_qr else 650
            drop = ease_back(prog(lt, 0.1, 0.8))
            put(cv, self.pin, W / 2, py - 90 * (1 - drop), e * ease_out(prog(lt, 0.1, 0.5)))
            put(cv, self.s6_label, W / 2, py + 130, e * ease_out(prog(lt, 0.4, 1.1)))
            n = len(self.s6_addr); lh = self.s6_lh
            ay = (py + 250) if has_qr else 1000 - (n - 1) * lh / 2
            for i, el in enumerate(self.s6_addr):
                k = ease_out(prog(lt, 0.7 + i * 0.25, 1.4 + i * 0.25))
                put(cv, el, W / 2, ay + i * lh + 20 * (1 - k), e * k)
            if has_qr:
                kq = ease_back(prog(lt, 1.5, 2.3))
                qy = ay + (n - 1) * lh + 300
                put(cv, self.qr, W / 2, qy, e * ease_out(prog(lt, 1.5, 2.0)), lerp(0.7, 1, kq))
                put(cv, self.s6_cap, W / 2, qy + 250, e * ease_out(prog(lt, 2.2, 2.9)))
            else:
                put(cv, self.divider, W / 2, ay + (n - 1) * lh + 150, e * ease_out(prog(lt, 1.4, 2.2)))

        # 7) той иелері
        e = env(t, 31.0, 40.0, 0.3, 0.5)
        if e > 0:
            lt = t - 31.0
            put(cv, self.s7_label, W / 2, 620, e * ease_out(prog(lt, 0.2, 0.9)))
            n = len(self.s7_names); lh = self.s7_lh
            for i, el in enumerate(self.s7_names):
                k = ease_out(prog(lt, 0.5 + 0.2 * i, 1.2 + 0.2 * i))
                put(cv, el, W / 2, 750 + i * lh + 20 * (1 - k), e * k)
            yd = 750 + (n - 1) * lh + 150
            put(cv, self.divider, W / 2, yd, e * ease_out(prog(lt, 1.0, 1.7)))
            for i, el in enumerate(self.s7_end):
                k = ease_out(prog(lt, 1.4 + 0.4 * i, 2.3 + 0.4 * i))
                put(cv, el, W / 2, yd + 170 + i * 150 + 26 * (1 - k), e * k, lerp(1.06, 1, k))

        if self.wm is not None:
            put(cv, self.wm, W - 262 - self.wm.width / 2, H - 84, 0.65)
        return cv

    def _particles(self, cv, t):
        for p in self.parts:
            y = (p["y"] - p["v"] * t) % (H + 80) - 40
            x = p["x"] + math.sin(t * 0.5 + p["ph"]) * p["sw"]
            a = 0.35 + 0.35 * math.sin(t * p["f"] * 2 + p["ph"])
            a *= ease_io(prog(t, 0.3, 1.5))
            put(cv, self.bokeh[p["s"]], x, y, max(0, a) * (0.8 if self.P["dark"] else 0.6))

    def _shine(self, img, lt):
        """Есімнің үстінен өтетін жарқыл сызығы."""
        best = None
        for a, b in ((1.1, 2.1), (3.2, 4.0)):
            if a <= lt <= b:
                best = (lt - a) / (b - a)
        if best is None:
            return img
        arr = np.asarray(img).astype(np.float32)
        h, w = arr.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        pos = lerp(-0.3, 1.3, best) * (w + h * 0.5)
        band = np.exp(-((xx + yy * 0.5 - pos) / 55.0) ** 2)
        a = arr[..., 3:4] / 255.0
        arr[..., :3] += band[..., None] * (255 - arr[..., :3]) * 0.85 * a
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    def cover(self):
        """Обложка: шаңырақ + Шақыру + есім + күні."""
        P = self.P
        cv = self.bg.copy()
        put(cv, self.medal, W / 2, 1000, 0.22, 1.02)
        put(cv, self.border, W / 2, H / 2)
        put(cv, self.shan, W / 2, 420, 1, 0.75)
        put(cv, self.t_shaqyru, W / 2, 720, 1, 0.8)
        put(cv, self.s4_label, W / 2, 900)
        put(cv, self.s4_name, W / 2, 1060)
        put(cv, self.divider, W / 2, 1250)
        d = self.cfg.get("күні", "") + "  ·  " + self.cfg.get("уақыты", "")
        put(cv, text_el(d, F_serif(70, 600), P, "text", max_w=900), W / 2, 1360)
        if self.wm is not None:
            put(cv, self.wm, W - 262 - self.wm.width / 2, H - 84, 0.65)
        return cv.convert("RGB")


# ───────────────────────────── музыка: жұмсақ домбыра ─────────────────────────────
SR = 44100

def _pluck(freq, dur, bright=0.5, seed=0):
    """Karplus–Strong ішек (блоктармен векторланған)."""
    n = int(SR * dur); N = max(2, int(round(SR / freq)))
    rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, N)
    # шертудің жұмсақтығы
    for _ in range(int(3 - bright * 2)):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.zeros(n + N + 1); out[:N] = buf
    decay = 0.996
    pos = N
    while pos < n + 1:
        end = min(pos + N, n + 1)
        seg = out[pos - N:end - N]; seg1 = out[pos - N - 1:end - N - 1] if pos - N - 1 >= 0 else np.concatenate([[0], out[0:end - N - 1]])
        out[pos:end] = decay * 0.5 * (seg + seg1)
        pos = end
    y = out[:n]
    y *= np.exp(-np.arange(n) / (SR * dur * 0.55))
    att = int(0.004 * SR); y[:att] *= np.linspace(0, 1, att)
    return y

def _reverb(x, seconds=2.2, mix=0.28, seed=3):
    rng = np.random.default_rng(seed)
    n = int(SR * seconds)
    ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / (SR * seconds / 6.5))
    ir[:int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n - 1; nfft = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return x * (1 - mix) + wet * mix * 2.2

def generate_dombra(path, dur=DUR, seed=11):
    """Авторлық құқықсыз, кодпен жасалған жұмсақ домбыра + пад (D дорий)."""
    bpm = 78; beat = 60 / bpm; eighth = beat / 2
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    D3, A3 = 50, 57
    # әуен (8-лік ноталар, None = үзіліс); дорий ладында
    phrase_a = [69, None, 67, 69, 72, 71, 69, None, 67, None, 65, 67, 69, 67, 65, 64,
                62, None, 64, 65, 67, 65, 64, 62, 64, None, 62, None, 62, None, None, None]
    phrase_b = [74, None, 72, 74, 76, 74, 72, 71, 69, None, 71, 72, 74, 72, 71, 69,
                67, None, 69, 71, 72, 71, 69, 67, 69, None, 67, 65, 64, 62, None, None]
    melody = phrase_a + phrase_b + phrase_a + phrase_b
    n = int(SR * (dur + 3)); mix = np.zeros(n)
    cache = {}
    def note(m, d, v, s):
        key = (m, round(d, 2), s % 4)
        if key not in cache:
            cache[key] = _pluck(hz(m), d, 0.4, seed + m * 7 + s % 4)
        return cache[key] * v
    rnd = random.Random(seed)
    t0 = 0.6
    for i, m in enumerate(melody):
        t = t0 + i * eighth
        if t > dur - 1.5:
            break
        st = int(t * SR)
        # бас ішек (бурдон) — әр соққыда жұмсақ
        if i % 2 == 0:
            acc = 0.32 if i % 8 == 0 else 0.2
            y = note(D3 if (i // 16) % 2 == 0 else 48, 1.6, acc, i)
            mix[st:st + len(y)] += y[:n - st]
            y2 = note(A3, 1.3, acc * 0.6, i + 1)
            s2 = st + int(0.012 * SR); mix[s2:s2 + len(y2)] += y2[:n - s2]
        if m is not None:
            v = 0.42 + 0.08 * rnd.random()
            y = note(m, 1.4, v, i)
            s3 = st + int(0.018 * SR)
            mix[s3:s3 + len(y)] += y[:n - s3]
    # жұмсақ пад
    tt = np.arange(n) / SR
    pad_ = np.zeros(n)
    for m, a in ((50, 0.05), (57, 0.04), (62, 0.035), (69, 0.02)):
        f = hz(m)
        pad_ += a * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt + 1))
    pad_ *= 0.6 + 0.4 * np.sin(2 * np.pi * tt / 9.0) ** 2
    mix = mix + pad_ * np.clip(tt / 4, 0, 1)
    mix = _reverb(mix)
    mix = mix[:int(SR * dur)]
    fade_in, fade_out = int(0.8 * SR), int(2.5 * SR)
    mix[:fade_in] *= np.linspace(0, 1, fade_in)
    mix[-fade_out:] *= np.linspace(1, 0, fade_out) ** 1.5
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.7
    st = np.stack([mix, np.roll(mix, int(0.011 * SR)) * 0.96], -1)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(st, -1, 1) * 32767).astype("<i2").tobytes())
    return path


# ───────────────────────────── рендер ─────────────────────────────
def audio_args(cfg, workdir):
    m = cfg.get("музыка", "домбыра")
    if m in (None, "", "жоқ", "none", False):
        return [], []
    if m in ("домбыра", "auto", "default"):
        p = os.path.join(workdir, "dombra.wav")
        if not os.path.exists(p):
            generate_dombra(p)
        return ["-i", p], ["-af", "volume=0.9"]
    path = m if os.path.isabs(m) else os.path.join(HERE, m)
    if not os.path.exists(path):
        sys.exit(f"Музыка файлы табылмады: {path}")
    start = float(cfg.get("музыка_басталуы", 0) or 0)
    vol = float(cfg.get("музыка_қаттылығы", 0.9) or 0.9)
    return ["-ss", str(start), "-i", path], [
        "-af", f"volume={vol},afade=t=in:st=0:d=1,afade=t=out:st={DUR - 2.5}:d=2.5"]

def render(cfg, out, palette=None, max_mb=90):
    inv = Invitation(cfg, palette)
    work = os.path.join(HERE, ".cache"); os.makedirs(work, exist_ok=True)
    ain, aflt = audio_args(cfg, work)
    nfr = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-"] + ain
    cmd += ["-map", "0:v"] + (["-map", "1:a"] + aflt + ["-c:a", "aac", "-b:a", "192k"] if ain else [])
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
            "-tune", "animation", "-t", str(DUR), "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(nfr):
        proc.stdin.write(inv.frame(i / FPS).convert("RGB").tobytes())
        if i % 60 == 0:
            print(f"  {inv.pal_name}: {i}/{nfr}", flush=True)
    proc.stdin.close(); proc.wait()
    if proc.returncode:
        sys.exit("ffmpeg қатесі")
    mb = os.path.getsize(out) / 1e6
    print(f"Дайын: {out} ({mb:.1f} МБ)")
    if mb > max_mb:
        print(f"Ескерту: {max_mb} МБ-тан үлкен")
    inv.cover().save(os.path.splitext(out)[0] + "_cover.jpg", quality=92)
    return out

STORY_T = [2.6, 6.6, 12.8, 18.2, 23.6, 29.6, 34.5]
STORY_L = ["1 · Шақыру", "2 · Құрметті…", "3 · Шақыру мәтіні", "4 · Есім", "5 · Күні/уақыты", "6 · Мекенжай", "7 · Той иелері"]

def storyboard(cfg, out, palettes):
    tw, th = 360, 640
    rows = []
    for pn in palettes:
        inv = Invitation(cfg, pn)
        row = Image.new("RGB", (tw * 7 + 16 * 8, th + 90), (24, 24, 28))
        d = ImageDraw.Draw(row)
        for i, t in enumerate(STORY_T):
            fr = inv.frame(t).convert("RGB").resize((tw, th), Image.LANCZOS)
            row.paste(fr, (16 + i * (tw + 16), 70))
            d.text((16 + i * (tw + 16), 22), f"{STORY_L[i]}  ({t:.1f}с)", font=F_sans(24, 600), fill=(230, 230, 230))
        d.text((tw * 7, 22), "", font=F_sans(24))
        rows.append((pn, row))
    sheet = Image.new("RGB", (rows[0][1].width, sum(r.height + 60 for _, r in rows)), (24, 24, 28))
    y = 0; d = ImageDraw.Draw(sheet)
    for pn, r in rows:
        d.text((16, y + 14), f"Палитра: {pn}", font=F_sans(34, 700), fill=(240, 210, 130))
        sheet.paste(r, (0, y + 50)); y += r.height + 60
    sheet.save(out, quality=90)
    return out

def main():
    ap = argparse.ArgumentParser(description="Той шақыру видео-шаблоны")
    ap.add_argument("config", nargs="?", default=os.path.join(HERE, "config.json"))
    ap.add_argument("-o", "--out")
    ap.add_argument("--palette", help="ақ-алтын | көк-алтын | қызыл-алтын")
    ap.add_argument("--preview", action="store_true", help="тек раскадровка + обложка")
    ap.add_argument("--all-palettes", action="store_true", help="раскадровкада үш палитра")
    ap.add_argument("--max-mb", type=float, default=90)
    a = ap.parse_args()
    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)
    outdir = os.path.join(HERE, "out"); os.makedirs(outdir, exist_ok=True)
    pal = a.palette or cfg.get("түс_палитрасы", "көк-алтын")
    if a.preview:
        pals = list(PALETTES) if a.all_palettes else [pal]
        p = a.out or os.path.join(outdir, "storyboard.jpg")
        storyboard(cfg, p, pals); print("Раскадровка:", p)
        return
    out = a.out or os.path.join(outdir, f"shaqyru_{PAL_SLUG.get(pal, 'video')}.mp4")
    render(cfg, out, pal, a.max_mb)

PAL_SLUG = {"ақ-алтын": "ak-altyn", "көк-алтын": "kok-altyn", "қызыл-алтын": "qyzyl-altyn"}

if __name__ == "__main__":
    main()
