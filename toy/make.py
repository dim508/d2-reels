#!/usr/bin/env python3
"""Жаңа клиенттің сайт-шақыруын жасау / жаңарту.

    python3 toy/make.py toy/template/config.json        # жаңа папка: toy/<аты>-<ААКК>/
    python3 toy/make.py toy/aruzhan-0315/config.json    # бар папканы жаңарту (index.html, og.jpg)
    python3 toy/make.py config.json --slug aruzhan-asel-0315

Не істейді: папка жасайды, config.json көшіреді, index.html-ге WhatsApp/Telegram
превьюі үшін тақырып пен суретті жазады, og.jpg (1200×630) салады,
"музыка": "домбыра" болса — авторлық құқықсыз домбыра music.mp3 жасайды,
үлкен фотоларды 1600 px-ке дейін кішірейтеді.
"""
import argparse, html, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_URL = "https://dim508.github.io/d2-reels/toy/"
sys.path.insert(0, os.path.join(HERE, "..", "toy-shaqyru"))

TR = {"а": "a", "ә": "a", "б": "b", "в": "v", "г": "g", "ғ": "g", "д": "d", "е": "e", "ё": "yo", "ж": "zh",
      "з": "z", "и": "i", "й": "y", "к": "k", "қ": "q", "л": "l", "м": "m", "н": "n", "ң": "ng", "о": "o",
      "ө": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ұ": "u", "ү": "u", "ф": "f", "х": "h",
      "һ": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "", "ы": "y", "і": "i", "ь": "", "э": "e",
      "ю": "yu", "я": "ya"}
THEME = {"ақ-алтын": "#fbf8f1", "көк-алтын": "#091530", "қызыл-алтын": "#3a0812"}


def translit(s):
    out = "".join(TR.get(ch, ch) for ch in s.lower())
    return re.sub(r"[^a-z0-9]+", "-", out).strip("-")


def slug_for(cfg):
    import render  # toy-shaqyru/render.py
    name = re.split(r"[&,–—-]| және | и ", cfg.get("есімдер", ""))[0].strip() or "toy"
    d = render.parse_date(cfg.get("күні", ""))
    if d is None:
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})", cfg.get("күні", ""))
        tail = f"{m.group(2)}{m.group(3)}" if m else "toy"
    else:
        tail = f"{d.month:02d}{d.day:02d}"
    return f"{translit(name)}-{tail}"


def og_image(cfg, path):
    import render
    from PIL import Image
    P = render.PALETTES.get(cfg.get("түс_палитрасы"), render.PALETTES["көк-алтын"])
    import numpy as np
    W, H = 1200, 630
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.3, 0, 1)
    rgb = np.array(P["bg_center"], np.float32) * (1 - d[..., None]) + np.array(P["bg_edge"], np.float32) * d[..., None]
    img = Image.fromarray(np.dstack([rgb, np.full((H, W), 255.0)]).astype(np.uint8), "RGBA")
    med = render.colorize(render.medallion_mask(900), P, "gold", glow=False)
    img.alpha_composite(render.mul_alpha(med, 0.16), ((W - 900) // 2, (H - 900) // 2))
    sh = render.colorize(render.pad(render.shanyraq_mask(110), 20), P, "gold", glow_r=6)
    img.alpha_composite(sh, ((W - sh.width) // 2, 40))
    def center(el, y):
        img.alpha_composite(el, ((W - el.width) // 2, int(y - el.height / 2)))
    center(render.text_el(cfg.get("той_түрі", "").upper(), render.F_sans(30, 600), P, tracking=8, max_w=1000), 230)
    center(render.text_el(cfg.get("есімдер", ""), render.F_italic(150, 700), P, max_w=1060), 340)
    dt = cfg.get("күні", "") + ("  ·  " + cfg["уақыты"] if cfg.get("уақыты") else "")
    center(render.text_el(dt, render.F_serif(48, 600), P, "text", max_w=1000), 470)
    center(render.colorize(render.pad(render.divider_mask(), 10), P, "gold", glow=False), 540)
    img.convert("RGB").save(path, quality=88)


def shrink_photos(cfg, folder):
    from PIL import Image, ImageOps
    for p in cfg.get("фото") or []:
        fp = os.path.join(folder, p)
        if not os.path.isfile(fp) or os.path.getsize(fp) < 450_000:
            continue
        im = ImageOps.exif_transpose(Image.open(fp)).convert("RGB")
        im.thumbnail((1600, 1600))
        im.save(fp, "JPEG", quality=82, optimize=True)
        print("  фото кішірейтілді:", p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--slug")
    a = ap.parse_args()
    src = os.path.abspath(a.config)
    with open(src, encoding="utf-8") as f:
        cfg = json.load(f)
    src_dir = os.path.dirname(src)
    in_place = os.path.dirname(src_dir) == HERE and os.path.basename(src_dir) not in ("template", "assets")
    slug = a.slug or (os.path.basename(src_dir) if in_place else slug_for(cfg))
    out = os.path.join(HERE, slug)
    os.makedirs(out, exist_ok=True)

    # медиа файлдарды көшіру (config жанында жатса)
    for p in (cfg.get("фото") or []) + ([cfg["музыка"]] if cfg.get("музыка") not in (None, "", "домбыра") else []):
        s, t = os.path.join(src_dir, p), os.path.join(out, p)
        if os.path.isfile(s) and os.path.abspath(s) != os.path.abspath(t):
            os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copy2(s, t)
    if cfg.get("музыка") == "домбыра" or (cfg.get("музыка") == "music.mp3" and not os.path.exists(os.path.join(out, "music.mp3"))):
        import render
        wav = os.path.join(out, ".dombra.wav")
        render.generate_dombra(wav)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libmp3lame", "-b:a", "128k",
                        os.path.join(out, "music.mp3")], check=True)
        os.remove(wav)
        cfg["музыка"] = "music.mp3"
        print("  домбыра әуені: music.mp3")
    shrink_photos(cfg, out)

    with open(os.path.join(out, "config.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2); f.write("\n")

    title = f'{cfg.get("есімдер", "")} — {cfg.get("той_түрі", "Шақыру")}'
    desc = f'Сізді тойға шақырамыз! {cfg.get("күні", "")}, {cfg.get("уақыты", "")}. {cfg.get("мекенжай", "")}'
    with open(os.path.join(HERE, "template", "index.html"), encoding="utf-8") as f:
        page = f.read()
    pal = cfg.get("түс_палитрасы", "көк-алтын")
    for k, v in {"TITLE": title, "DESC": desc, "URL": BASE_URL + slug + "/", "PALETTE": pal,
                 "THEME": THEME.get(pal, "#091530")}.items():
        page = page.replace("{{" + k + "}}", html.escape(v, quote=True))
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    og_image(cfg, os.path.join(out, "og.jpg"))
    print(f"Дайын: toy/{slug}/\nСілтеме: {BASE_URL}{slug}/")


if __name__ == "__main__":
    main()
