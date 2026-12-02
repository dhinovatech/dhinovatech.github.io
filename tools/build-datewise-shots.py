#!/usr/bin/env python3
"""
Build the Datewise imagery and listing text the landing pages need.

Sources, all in the Datewise/Stow/Datewise application repository:

  * DatewiseScreenshotsV2/<tag>/ - the Partner Center upload kit: 9 localized
    3840x2160 slides and the listing CSV (title, description, captions...);
  * DatewiseStore/listing/<tag>.json - the same listing plus the words on the
    slides (hero, the eight overview tiles, kicker/title/bullets of slides 3-9);
  * Datewise/Localization/<lang>.json - the app's own translated strings. The
    page reuses its Home cards, Review tools and Help answers, so the FAQ says
    what the app's Help says, in the app's words.

Writes assets/images/datewise/<site locale>/<slug>.webp,
tools/datewise-listing.json, the icon and the 1200x630 social card (both into
assets/images/_src, compressed by build-images.py).

If the app repository is not checked out, this script says so and exits 0.

Run:  python tools/build-datewise-shots.py            (slides, text, icon, card)
      python tools/build-datewise-shots.py --text-only
"""
import csv
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "datewise")
LISTING = os.path.join(ROOT, "tools", "datewise-listing.json")
SRC_IMG = os.path.join(ROOT, "assets", "images", "_src")

# The application repository. Override with DATEWISE_REPO.
APP = os.environ.get("DATEWISE_REPO", os.path.join(
    "C:\\", "Drive", "git", "offlineAIFolderOrganizer", "offlineAIFolderOrganizer",
    "offlineAIFolderOrganizer"))
KIT = os.path.join(APP, "DatewiseStore")
UPLOAD = os.path.join(os.path.dirname(APP), "DatewiseScreenshotsV2")
SLIDE_TEXT = os.path.join(KIT, "listing")
LOC = os.path.join(APP, "Datewise", "Localization")
ICON_SRC = os.path.join(APP, "DwPkg", "Images", "Square44x44Logo.altform-unplated_targetsize-256.png")

# Site locale -> store tag (the kit's folder and column names).
LOCALES = {
    "en": "en-us", "de": "de", "fr": "fr", "es": "es", "it": "it", "pt": "pt",
    "nl": "nl", "sv": "sv", "da": "da", "nb": "nb", "fi": "fi", "hu": "hu",
    "pl": "pl", "cs": "cs", "ru": "ru", "uk": "uk", "tr": "tr", "ja": "ja",
    "ko": "ko", "zh": "zh-hans", "th": "th", "ar": "ar", "he": "he",
}

# slug -> store slide number. Slide 2 is eight text tiles on a plain
# background; the page sets the same tiles as real text, so it is not shipped.
# The slugs are English keyword phrases in every locale: image search reads
# the file name, and one name per picture keeps the paths predictable.
SLIDES = [("photo-date-changer", 1), ("fix-photo-dates", 3),
          ("change-date-taken-preview", 4), ("exif-date-taken-evidence", 5),
          ("fix-camera-clock-wrong-date", 6), ("rename-photos-by-date", 7),
          ("exif-date-fixer-verified", 8), ("undo-photo-date-changes", 9)]

# Keys reused from the app's own strings.
UI = ["CardPhoneOrMessaging", "CardCloudExport", "CardScannedPhotos", "CardCameraClock", "CardFileDates"]
UI = [k + s for k in UI for s in ("", "Body", "Example")]
UI += ["Tool" + k + s for k in ("Accept", "Shift", "SetDate", "Zone", "Location", "Align", "Skip")
       for s in ("", "Tip")]
UI += ["HelpQSources", "HelpASources", "OfferForeverTitle", "OfferForeverDetail", "OfferPromise"]
FAQ = ["HowItWorks", "WhatDates", "Safe", "Undo", "Privacy", "Free", "Formats", "Explorer",
       "Sure", "Classes", "Copies", "LeftOut", "Wrong", "WhichCard"]
FREE_FILES = "500"      # Pro.FreeFilesPerMonth

WIDTH = 1200
QUALITY = 74


def convert(src, dst):
    im = Image.open(src).convert("RGB")
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / float(im.width))), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=QUALITY, method=6)
    return im.size, os.path.getsize(dst)


def read_listing(tag):
    csv.field_size_limit(10 ** 8)
    path = os.path.join(UPLOAD, tag, "store-listings-export.csv")
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    col = rows[0].index(tag)
    val = dict((r[0], r[col].replace("\r\n", "\n")) for r in rows[1:] if len(r) > col)
    with open(os.path.join(SLIDE_TEXT, tag + ".json"), encoding="utf-8") as fh:
        src = json.load(fh)
    slides = src["slides"]
    name = {"en-us": "en-US", "zh-hans": "zh-Hans"}.get(tag, tag)
    with open(os.path.join(LOC, name + ".json"), encoding="utf-8") as fh:
        ui = json.load(fh)
    # "All features free · 500 file changes a month"
    footer = [x.strip() for x in slides["footer"].split("·")]
    return {
        "title": val["Title"],
        "kind": src["tagline"],
        "short": val["ShortDescription"],
        "headline": slides["hero"]["headline"],
        "subline": slides["hero"]["subline"],
        "chips": slides["hero"]["chips"],
        "free": footer[0],
        "changes": footer[1],
        "overview": slides["overview"],
        "shots": [{"kicker": s["kicker"], "title": s["title"], "points": s["bullets"]}
                  for s in slides["shots"]],
        "description": [x.strip() for x in val["Description"].split("\n\n") if x.strip()],
        "features": [val["Feature%d" % i] for i in range(1, 21) if val.get("Feature%d" % i)],
        "captions": [val["DesktopScreenshotCaption%d" % i] for i in range(1, 10)],
        "ui": {k: ui[k] for k in UI},
        "faqs": [{"q": ui["HelpQ" + k].replace("{0}", FREE_FILES),
                  "a": ui["HelpA" + k].replace("{0}", FREE_FILES)} for k in FAQ],
    }


# ---------------------------------------------------------------- social card

CARD = (1200, 630)
INK = "#ffffff"
MUTED = "#c9cbff"
AMBER = (255, 209, 100)     # "ALL FEATURES FREE" on slide 1
BG_TOP = (68, 64, 208)      # the slides' indigo
BG_BOTTOM = (12, 12, 58)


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
        # The unplated icon already has its own rounded corners.
        icon = Image.open(ICON_SRC).convert("RGBA").resize((side, side), Image.LANCZOS)
        card.paste(icon, (80, (CARD[1] - side) // 2), icon)

    x = 80 + 250 + 60
    draw.text((x, 150), "Datewise", font=font("segoeuib.ttf", 84), fill=INK)
    draw.text((x, 256), "Photo date changer & EXIF date fixer for Windows",
              font=font("segoeui.ttf", 32), fill=MUTED)
    claims = "Google Takeout  ·  WhatsApp  ·  Scans  ·  Camera clock"
    for size in range(30, 17, -1):
        f = font("segoeuib.ttf", size)
        if draw.textlength(claims, font=f) <= CARD[0] - x - 60:
            break
    draw.text((x, 314), claims, font=f, fill=AMBER)

    draw.rounded_rectangle([x, 392, x + 330, 450], radius=29, fill=AMBER)
    draw.text((x + 28, 407), "All features free", font=font("segoeuib.ttf", 28), fill=(12, 12, 58))
    draw.text((x + 354, 409), "Microsoft Store", font=font("segoeui.ttf", 27), fill=MUTED)

    out = os.path.join(SRC_IMG, "datewise-og.png")
    card.save(out, "PNG", optimize=True)
    print("  social card -> %s" % os.path.relpath(out, ROOT))


def copy_icon():
    if not os.path.exists(ICON_SRC):
        return
    out = os.path.join(SRC_IMG, "datewise-icon.png")
    Image.open(ICON_SRC).convert("RGBA").save(out, "PNG", optimize=True)
    print("  icon -> %s" % os.path.relpath(out, ROOT))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isdir(UPLOAD):
        print("  Datewise release kit not found at:\n    %s" % os.path.abspath(KIT))
        print("  Leaving committed images and listing text as they are.")
        return 0
    text_only = "--text-only" in sys.argv

    listing = {}
    total, dims = 0, None
    if not text_only:
        os.makedirs(SRC_IMG, exist_ok=True)
        copy_icon()
        build_og()
    for code, tag in LOCALES.items():
        listing[code] = read_listing(tag)
        if text_only:
            continue
        for slug, n in SLIDES:
            src = os.path.join(UPLOAD, tag, "Screenshots", "DesktopScreenshot%d.png" % n)
            if not os.path.exists(src):
                src = os.path.join(UPLOAD, "en-us", "Screenshots", "DesktopScreenshot%d.png" % n)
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
