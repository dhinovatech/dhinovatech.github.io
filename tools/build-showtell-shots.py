#!/usr/bin/env python3
"""
Build the Showtell imagery and listing text the landing pages need.

Showtell (screen recorder and tutorial video maker, Microsoft Store
9P9K7JCZCQB1) lives in the Steptell application repository, next to Steptell,
and keeps a complete Store listing kit per store language in
ShowTellScreenshotsv2/<store locale>: ten 3840x2160 slides of the real app in
that language, the upload CSV, and - under _source/strings - the listing text
and the words on every slide as structured JSON. This script:

  * converts the slides the page shows to WebP at the width it renders them
    at and writes them to assets/images/showtell/<site locale>/<slug>.webp;
  * copies the text the page reuses into tools/showtell-listing.json: the
    title, short description, description paragraphs, feature bullets and
    slide captions from the upload CSV (what the Store actually shows), and
    the slide headlines, bullets and the eight "all in one app" tiles of
    slide 2 from the strings file;
  * copies the app icon to assets/images/_src/showtell-icon.png and draws the
    1200x630 social card assets/images/_src/showtell-og.png; build-images.py
    compresses both like any other source image.

Every picture is the app itself running on its built-in sample project (a
Windows Settings walkthrough drawn by the kit), so all of them are safe to show.

The source repository is not a dependency of this site: if it is not checked
out, this script says so and exits 0, and build-showtell.py renders from what
is already committed.

Run:  python tools/build-showtell-shots.py
Idempotent: every output is re-derived from source on each run.
"""
import csv
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "showtell")
LISTING = os.path.join(ROOT, "tools", "showtell-listing.json")
SRC_IMG = os.path.join(ROOT, "assets", "images", "_src")

# The application repository (shared with Steptell). Override with STEPTELL_REPO.
APP = os.environ.get("STEPTELL_REPO",
                     os.path.join("C:\\", "Drive", "git", "StepTell", "StepTell"))
STORE = os.path.join(APP, "ShowTellScreenshotsv2")
STRINGS = os.path.join(STORE, "_source", "strings")
ICON_SRC = os.path.join(APP, "launch", "showtell", "brand", "icon-1024.png")

# Site locale -> store listing locale directory. Portuguese is the Brazilian
# listing. The same 25 languages as Steptell.
LOCALES = {
    "en": "en-us", "ar": "ar-sa", "cs": "cs-cz", "da": "da-dk", "de": "de-de",
    "es": "es-es", "fi": "fi-fi", "fr": "fr-fr", "he": "he-il", "id": "id-id",
    "it": "it-it", "ja": "ja-jp", "ko": "ko-kr", "nb": "nb-no", "nl": "nl-nl",
    "pl": "pl-pl", "pt": "pt-br", "ro": "ro-ro", "sv": "sv-se", "th": "th-th",
    "tr": "tr-tr", "uk": "uk-ua", "vi": "vi-vn", "zh": "zh-cn", "zh-tw": "zh-tw",
}

# slug -> store slide number. Slide 1 is the hero, slides 3-10 the gallery.
# Slide 2 is eight text tiles on a plain background; the page sets the same
# tiles as real text, so that picture is not shipped. The slugs are the
# search phrases each picture answers, because image search reads file names.
SLIDES = [("tutorial-video-maker", 1), ("auto-zoom-screen-recording", 3),
          ("step-by-step-guide", 4), ("record-screen-voice-webcam", 5),
          ("video-editor", 6), ("ai-narration-captions", 7),
          ("blur-passwords-in-video", 8), ("export-youtube-tiktok-pdf", 9),
          ("languages", 10)]

WIDTH = 1200
QUALITY = 74


def convert(src, dst):
    im = Image.open(src).convert("RGB")
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / float(im.width))), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=QUALITY, method=6)
    return im.size, os.path.getsize(dst)


def plain(text):
    """Slide headlines mark the coloured part with {braces}; the page does not."""
    return re.sub(r"\s+", " ", text.replace("{", "").replace("}", "")).strip()


def read_listing(store_loc):
    path = os.path.join(STORE, store_loc, "store-listings-export.csv")
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    col = rows[0].index(store_loc)
    val = dict((r[0], r[col].replace("\r\n", "\n")) for r in rows[1:] if len(r) > col)
    with open(os.path.join(STRINGS, store_loc + ".json"), encoding="utf-8") as fh:
        src = json.load(fh)["slides"]
    s1, s2 = src["s1"], src["s2"]
    return {
        "title": val["Title"],
        "kind": src["brandTagline"],
        "short": val["ShortDescription"],
        "headline": plain(s1["headline"]),
        "chips": s1["bullets"],
        "free": s1["badge"],
        "free_sub": s1["badgeSub"],
        "download": src["footerFree"],
        "overview": {"eyebrow": s2["eyebrow"], "title": plain(s2["headline"]),
                     "tiles": [list(x) for x in s2["tiles"]]},
        "shots": [{"kicker": src["s%d" % n]["eyebrow"], "title": plain(src["s%d" % n]["headline"]),
                   "points": src["s%d" % n]["bullets"]} for n in range(3, 11)],
        "description": [p.strip() for p in val["Description"].split("\n\n") if p.strip()],
        "features": [val["Feature%d" % i] for i in range(1, 21) if val.get("Feature%d" % i)],
        "captions": [val["DesktopScreenshotCaption%d" % i] for i in range(1, 11)],
    }


# ---------------------------------------------------------------- social card

CARD = (1200, 630)
INK = "#ffffff"
MUTED = "#d9d4ee"
YELLOW = (255, 209, 92)     # "100% FREE" on slide 1
PINK = (255, 77, 141)
BG_TOP = (58, 13, 85)       # the slides' plum
BG_BOTTOM = (27, 11, 63)


def font(name, size):
    for candidate in (name, os.path.join("C:\\Windows\\Fonts", name)):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def build_og():
    card = Image.new("RGB", CARD, BG_TOP)
    draw = ImageDraw.Draw(card)
    for y in range(CARD[1]):
        t = y / float(CARD[1] - 1)
        draw.line([(0, y), (CARD[0], y)],
                  fill=tuple(round(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOTTOM)))

    if os.path.exists(ICON_SRC):
        side = 250
        icon = Image.open(ICON_SRC).convert("RGBA").resize((side, side), Image.LANCZOS)
        card.paste(icon, (80, (CARD[1] - side) // 2), icon)

    x = 80 + 250 + 60
    draw.text((x, 150), "Showtell", font=font("segoeuib.ttf", 84), fill=INK)
    draw.text((x, 256), "Screen recorder & tutorial video maker for Windows",
              font=font("segoeui.ttf", 30), fill=MUTED)
    claims = "Auto zoom  ·  Step-by-step guide  ·  Offline AI"
    for size in range(30, 17, -1):
        f = font("segoeuib.ttf", size)
        if draw.textlength(claims, font=f) <= CARD[0] - x - 60:
            break
    draw.text((x, 314), claims, font=f, fill=PINK)

    draw.rounded_rectangle([x, 392, x + 300, 450], radius=29, fill=YELLOW)
    draw.text((x + 28, 407), "Free download", font=font("segoeuib.ttf", 28), fill=(27, 11, 63))
    draw.text((x + 324, 409), "Microsoft Store", font=font("segoeui.ttf", 27), fill=MUTED)

    out = os.path.join(SRC_IMG, "showtell-og.png")
    card.save(out, "PNG", optimize=True)
    print("  social card -> %s" % os.path.relpath(out, ROOT))


def copy_icon():
    if not os.path.exists(ICON_SRC):
        return
    out = os.path.join(SRC_IMG, "showtell-icon.png")
    Image.open(ICON_SRC).convert("RGBA").resize((512, 512), Image.LANCZOS).save(out, "PNG", optimize=True)
    print("  icon -> %s" % os.path.relpath(out, ROOT))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isdir(STORE):
        print("  Showtell listing kit not found at:\n    %s" % os.path.abspath(STORE))
        print("  Leaving committed images and listing text as they are.")
        return 0

    text_only = "--text-only" in sys.argv
    os.makedirs(SRC_IMG, exist_ok=True)
    if not text_only:
        copy_icon()
        build_og()

    listing = {}
    total = 0
    dims = None
    for code, store_loc in LOCALES.items():
        listing[code] = read_listing(store_loc)
        if text_only:
            continue
        for slug, n in SLIDES:
            src = os.path.join(STORE, store_loc, "Screenshots", "DesktopScreenshot%d.png" % n)
            if not os.path.exists(src):
                src = os.path.join(STORE, "en-us", "Screenshots", "DesktopScreenshot%d.png" % n)
            dims, size = convert(src, os.path.join(OUT, code, slug + ".webp"))
            total += size

    with open(LISTING, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(listing, fh, ensure_ascii=False, indent=1)
        fh.write("\n")

    if dims:
        print("  %d locales x %d slides -> %s (%dx%d, %.1f MB)"
              % (len(LOCALES), len(SLIDES), os.path.relpath(OUT, ROOT),
                 dims[0], dims[1], total / 1048576.0))
    print("  listing text -> %s" % os.path.relpath(LISTING, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
