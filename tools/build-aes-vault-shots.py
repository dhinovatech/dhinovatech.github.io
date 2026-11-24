#!/usr/bin/env python3
"""
Build the AES Vault imagery and listing text the landing pages need.

AES Vault 2's Microsoft Store release kit lives in the app repository
(C:/Drive/git/AESVault/AESVaultV2/AESVaultV2), under StoreScreenshotsV2/:

  * _source/tools/strings/<store>.json - every word on the slides and the
    whole listing for that language: localized title, short description, the
    11 description paragraphs, the 20 feature bullets, the 10 screenshot
    captions, the search terms, the hero lines and chips, the ten overview
    tiles of slide 2 and the kicker/title/points of slides 3-10;
  * <store>/Screenshots/DesktopScreenshot1-10.png - the 3840x2160 slides,
    headline already written in that language over the real app in that
    language.

This script:

  * converts the slides the page shows to WebP at the width it renders them
    at, under English keyword file names, into
    assets/images/aes-vault/<site locale>/<slug>.webp;
  * copies the text the page reuses into tools/aes-vault-listing.json;
  * copies the app icon to assets/images/_src/aes-vault-icon.png and draws the
    1200x630 social card assets/images/_src/aes-vault-og.png; build-images.py
    compresses both like any other source image.

The source repository is not a dependency of this site: if it is not checked
out, this script says so and exits 0, and build-aes-vault.py renders from what
is already committed.

Run:  python tools/build-aes-vault-shots.py            (slides, text, icon, card)
      python tools/build-aes-vault-shots.py --text-only
Idempotent: every output is re-derived from source on each run.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "aes-vault")
LISTING = os.path.join(ROOT, "tools", "aes-vault-listing.json")
SRC_IMG = os.path.join(ROOT, "assets", "images", "_src")

# The application repository. Override with AESVAULT_REPO.
APP = os.environ.get("AESVAULT_REPO",
                     os.path.join("C:\\", "Drive", "git", "AESVault", "AESVaultV2", "AESVaultV2"))
KIT = os.path.join(APP, "StoreScreenshotsV2")
STRINGS = os.path.join(KIT, "_source", "tools", "strings")
ICON_SRC = os.path.join(APP, "AESVaultV2", "AESVaultV2", "Assets", "Logo.png")

# Site locale -> store folder of the kit. Portuguese is the Brazilian
# listing; zh is Simplified, zh-tw Traditional.
LOCALES = {
    "en": "en-us", "de": "de", "fr": "fr", "es": "es", "it": "it", "pt": "pt",
    "nl": "nl", "pl": "pl", "cs": "cs", "ro": "ro", "hu": "hu", "sv": "sv",
    "ru": "ru", "uk": "uk", "tr": "tr", "ja": "ja", "ko": "ko", "zh": "zh",
    "zh-tw": "zh-tw", "id": "id", "vi": "vi", "th": "th", "hi": "hi",
    "ar": "ar", "he": "he",
}

# slug -> store slide number. Slide 2 is ten feature tiles on a plain
# background; the page sets the same tiles as real text, so it is not shipped.
# The slugs are English keyword phrases in every locale: image search reads
# the file name, and one name per picture keeps the paths predictable.
SLIDES = [("aes-vault-file-encryption-folder-lock", 1),
          ("encrypt-files-and-folders-aes-256", 3),
          ("batch-file-encryption-progress", 4),
          ("decrypt-aenc-file-password-hint", 5),
          ("hide-file-names-verify-encryption", 6),
          ("encrypt-text-messages", 7),
          ("secure-file-shredder", 8),
          ("password-generator-sha256-checksum", 9),
          ("file-encryption-app-25-languages", 10)]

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
    li = src["listing"]
    return {
        "title": li["title"],
        "kind": src["appKind"],
        "short": li["shortDescription"],
        "line1": src["heroLine1"],
        "line2": src["heroLine2"],
        "chips": [c["label"] for c in src["heroChips"]],
        "trial": src["footerTrial"],
        "trial_free": src["trialFree"],
        "trial_sub": src["trialSub"],
        "buy": src["ui"]["Nav_Buy.Content"],
        "overview": {"title": src["overviewTitle"], "sub": src["overviewSub"],
                     "tiles": [[f["icon"], f["label"], f["desc"]] for f in src["features"]]},
        "shots": [{"kicker": s["kicker"], "title": s["title"], "points": s["points"]}
                  for s in src["shots"]],
        "description": [p.strip() for p in li["description"].split("\n\n") if p.strip()],
        "features": [f for f in li["features"] if f],
        "captions": li["captions"],
        "search_terms": li["searchTerms"],
    }


# ---------------------------------------------------------------- social card

CARD = (1200, 630)
INK = "#ffffff"
MUTED = (200, 210, 245)
GOLD = (255, 200, 61)        # "Only you hold the key." and the trial badge
BG_TOP = (36, 72, 214)       # slide 1's royal blue
BG_BOTTOM = (40, 22, 92)     # fading to violet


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
    draw.text((x, 132), "AES Vault", font=font("segoeuib.ttf", 84), fill=INK)
    draw.text((x, 240), "File encryption & folder lock for Windows",
              font=font("segoeui.ttf", 31), fill=MUTED)
    claims = "AES-256  ·  Right-click to lock  ·  100% offline"
    for size in range(30, 17, -1):
        f = font("segoeuib.ttf", size)
        if draw.textlength(claims, font=f) <= CARD[0] - x - 50:
            break
    draw.text((x, 300), claims, font=f, fill=GOLD)

    draw.rounded_rectangle([x, 384, x + 300, 442], radius=29, fill=GOLD)
    draw.text((x + 26, 399), "15-day free trial", font=font("segoeuib.ttf", 28), fill=(20, 20, 40))
    draw.text((x + 324, 401), "Microsoft Store", font=font("segoeui.ttf", 27), fill=MUTED)

    out = os.path.join(SRC_IMG, "aes-vault-og.png")
    card.save(out, "PNG", optimize=True)
    print("  social card -> %s" % os.path.relpath(out, ROOT))


def copy_icon():
    if not os.path.exists(ICON_SRC):
        return
    out = os.path.join(SRC_IMG, "aes-vault-icon.png")
    Image.open(ICON_SRC).convert("RGBA").save(out, "PNG", optimize=True)
    print("  icon -> %s" % os.path.relpath(out, ROOT))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isdir(STRINGS):
        print("  AES Vault release kit not found at:\n    %s" % os.path.abspath(KIT))
        print("  Leaving committed images and listing text as they are.")
        return 0
    text_only = "--text-only" in sys.argv

    listing = {}
    total, dims = 0, None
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
