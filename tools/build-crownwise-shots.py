#!/usr/bin/env python3
"""
Build the Crownwise imagery and listing text the landing pages need.

Crownwise's Microsoft Store kit lives in the game repository
(C:/Drive/git/Blockzen/Blockzen, which holds both games), under CrownwiseScreenshotsv2/:

  * _source/strings/<store>.json - every word on the slides and the whole
    listing for that language: localized title, short description, the 10
    description paragraphs, the 14-17 feature bullets, the 10 screenshot
    captions, the search terms, the hero lines and chips, the eight overview
    tiles of slide 2 and the kicker/title/bullets of slides 3-10;
  * <store>/Screenshots/DesktopScreenshot1-10.png - the 3840x2160 slides,
    headline written in that language over the real game in that language.

This script:

  * converts the slides the page shows to WebP at the width it renders them
    at, under English keyword file names, into
    assets/images/crownwise/<site locale>/<slug>.webp;
  * copies the text the page reuses into tools/crownwise-listing.json;
  * copies the app icon to assets/images/_src/crownwise-icon.png and draws the
    1200x630 social card assets/images/_src/crownwise-og.png; build-images.py
    compresses both like any other source image.

If the app repository is not checked out, this script says so and exits 0,
and build-crownwise.py renders from what is already committed.

Run:  python tools/build-crownwise-shots.py            (slides, text, icon, card)
      python tools/build-crownwise-shots.py --text-only
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "crownwise")
LISTING = os.path.join(ROOT, "tools", "crownwise-listing.json")
SRC_IMG = os.path.join(ROOT, "assets", "images", "_src")

APP = os.environ.get("CROWNWISE_REPO", os.path.join("C:\\", "Drive", "git", "Blockzen", "Blockzen"))
KIT = os.path.join(APP, "CrownwiseScreenshotsv2")
STRINGS = os.path.join(KIT, "_source", "strings")
ICON_SRC = os.path.join(APP, "src", "Crownwise.App", "Assets", "AppIcon.png")
# The game's UI strings: the six tutorial lessons (title + intro) become the
# page's "solving techniques" section, in the game's own words.
UI_LOC = os.path.join(APP, "tools", "crownwise", "loc")
UI_FILE = {"en-us": "en-US", "pt-br": "pt-BR", "zh-hans": "zh-Hans", "zh-hant": "zh-Hant"}
LESSONS = ["rules", "last_place", "auto_x", "confined", "group", "what_if"]

# Site locale -> store folder of the kit.
LOCALES = {
    "en": "en-us", "de": "de", "fr": "fr", "es": "es", "it": "it", "pt": "pt-br",
    "nl": "nl", "pl": "pl", "cs": "cs", "ro": "ro", "sv": "sv", "uk": "uk",
    "tr": "tr", "ja": "ja", "ko": "ko", "zh": "zh-hans", "zh-tw": "zh-hant",
    "id": "id", "ms": "ms", "fil": "fil", "vi": "vi", "th": "th", "hi": "hi",
    "ar": "ar", "he": "he",
}

# slug -> store slide number. Slide 2 (eight feature tiles) is set as text.
SLIDES = [("crownwise-queens-puzzle-game", 1),
          ("queens-puzzle-how-to-play", 3),
          ("daily-queens-puzzle", 4),
          ("queens-puzzle-hints", 5),
          ("queens-puzzle-tutorial", 6),
          ("unlimited-queens-puzzles", 7),
          ("two-crowns-queens-puzzle", 8),
          ("queens-puzzle-themes", 9),
          ("queens-puzzle-stats-achievements", 10)]

WIDTH = 1200
QUALITY = 74


def convert(src, dst):
    im = Image.open(src).convert("RGB")
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / float(im.width))), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=QUALITY, method=6)
    return im.size, os.path.getsize(dst)


def read_listing(store):
    with open(os.path.join(STRINGS, store + ".json"), encoding="utf-8") as fh:
        src = json.load(fh)
    li, sl = src["listing"], src["slides"]
    return {
        "title": li["title"],
        "short": li["shortDescription"],
        "tagline": sl["hero"]["tagline"],
        "line1": sl["hero"]["line1"],
        "line2": sl["hero"]["line2"],
        "chips": sl["hero"]["chips"],
        "badge": sl["hero"]["badge"],
        "footer": sl["footer"],
        "overview": {"kicker": sl["overview"]["kicker"], "title": sl["overview"]["title"],
                     "tiles": sl["overview"]["tiles"]},
        "shots": [{"kicker": s["kicker"], "title": s["title"], "points": s["bullets"]}
                  for s in sl["shots"]],
        "description": [p.strip() for p in li["description"]],
        "features": [f for f in li["features"] if f],
        "captions": li["captions"],
        "search_terms": li["searchTerms"],
        "lessons": read_lessons(store),
    }


def read_lessons(store):
    with open(os.path.join(UI_LOC, UI_FILE.get(store, store) + ".json"), encoding="utf-8") as fh:
        ui = json.load(fh)
    return [{"t": ui["Tut_%s_Title" % k], "d": ui["Tut_%s_Intro" % k]} for k in LESSONS]


# ---------------------------------------------------------------- social card

CARD = (1200, 630)
INK = "#ffffff"
MUTED = (205, 218, 250)
GOLD = (255, 200, 61)
BG_TOP = (92, 44, 214)
BG_BOTTOM = (150, 40, 110)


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
    side = 250
    if os.path.exists(ICON_SRC):
        icon = Image.open(ICON_SRC).convert("RGBA").resize((side, side), Image.LANCZOS)
        card.paste(icon, (70, (CARD[1] - side) // 2), icon)
    x = 70 + side + 50
    draw.text((x, 132), "Crownwise", font=font("segoeuib.ttf", 84), fill=INK)
    draw.text((x, 240), "Queens puzzle · daily logic game for Windows", font=font("segoeui.ttf", 34), fill=MUTED)
    claims = "Daily Puzzle  ·  Unlimited puzzles  ·  Smart hints  ·  Offline"
    for size in range(30, 17, -1):
        f = font("segoeuib.ttf", size)
        if draw.textlength(claims, font=f) <= CARD[0] - x - 50:
            break
    draw.text((x, 300), claims, font=f, fill=GOLD)
    draw.rounded_rectangle([x, 384, x + 230, 442], radius=29, fill=GOLD)
    draw.text((x + 26, 399), "Free · No ads", font=font("segoeuib.ttf", 28), fill=(20, 20, 40))
    draw.text((x + 254, 401), "Microsoft Store", font=font("segoeui.ttf", 27), fill=MUTED)
    out = os.path.join(SRC_IMG, "crownwise-og.png")
    card.save(out, "PNG", optimize=True)
    print("  social card -> %s" % os.path.relpath(out, ROOT))


def copy_icon():
    if not os.path.exists(ICON_SRC):
        return
    out = os.path.join(SRC_IMG, "crownwise-icon.png")
    Image.open(ICON_SRC).convert("RGBA").save(out, "PNG", optimize=True)
    print("  icon -> %s" % os.path.relpath(out, ROOT))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isdir(STRINGS):
        print("  Crownwise game kit not found at:\n    %s" % os.path.abspath(KIT))
        print("  Leaving committed images and listing text as they are.")
        return 0
    text_only = "--text-only" in sys.argv
    listing, total, dims = {}, 0, None
    if not text_only:
        os.makedirs(SRC_IMG, exist_ok=True)
        copy_icon()
        build_og()
    for code, store in LOCALES.items():
        listing[code] = read_listing(store)
        if text_only:
            continue
        for slug, n in SLIDES:
            src = os.path.join(KIT, store, "Screenshots", "DesktopScreenshot%d.png" % n)
            if not os.path.exists(src):
                src = os.path.join(KIT, "en-us", "Screenshots", "DesktopScreenshot%d.png" % n)
            dims, size = convert(src, os.path.join(OUT, code, slug + ".webp"))
            total += size
    with open(LISTING, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(listing, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    if not text_only:
        print("  %d locales x %d slides -> %s (%dx%d, %.1f MB)"
              % (len(LOCALES), len(SLIDES), os.path.relpath(OUT, ROOT),
                 dims[0], dims[1], total / 1048576.0))
    print("  listing text -> %s" % os.path.relpath(LISTING, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
