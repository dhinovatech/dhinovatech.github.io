#!/usr/bin/env python3
"""
Build the Airstrike Defense: Lone Warrior imagery and listing text the landing
pages need.

The game's Microsoft Store kit lives in the game repository
(C:/Drive/git/AirstrikeDefense, github.com/dhinovatech/AirstrikeDefensePhaser),
under airstrike-defense-store/:

  * listing.md and listing-<code>.md - the whole Store listing in each of the
    game's 30 languages: localized product name, short description, the six
    description paragraphs, the 12 feature bullets, the Pro add-on's name and
    description and the seven search terms;
  * screenshots/<code>/01-menu.png ... 09-customize.png - the nine 1920x1080
    shots, taken from the final build with the game's UI in that language;
  * icons/store-logo-300x300.png - the app icon.

This script:

  * converts the nine shots to WebP at the width the page renders them at,
    under English keyword file names, into
    assets/images/airstrike-defense/<site locale>/<slug>.webp;
  * copies the listing text into tools/airstrike-defense-listing.json;
  * copies the icon to assets/images/_src/airstrike-defense-icon.png and draws
    the 1200x630 social card assets/images/_src/airstrike-defense-og.png from
    the game's key art (airstrike-defense/assets/poster.jpg); build-images.py compresses both like any other
    source image.

If the game repository is not checked out, this script says so and exits 0,
and build-airstrike-defense.py renders from what is already committed.

Run:  python tools/build-airstrike-defense-shots.py            (shots, text, icon, card)
      python tools/build-airstrike-defense-shots.py --text-only
      AIRSTRIKE_REPO=/path/to/AirstrikeDefensePhaser python tools/build-airstrike-defense-shots.py
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "airstrike-defense")
LISTING = os.path.join(ROOT, "tools", "airstrike-defense-listing.json")
SRC_IMG = os.path.join(ROOT, "assets", "images", "_src")

APP = os.environ.get("AIRSTRIKE_REPO", os.path.join("C:\\", "Drive", "git", "AirstrikeDefense"))
KIT = os.path.join(APP, "airstrike-defense-store")
ICON_SRC = os.path.join(KIT, "icons", "store-logo-300x300.png")

# The game's 30 languages use the site's own locale codes.
CODES = ["en", "de", "fr", "es", "it", "pt", "nl", "pl", "cs", "ro", "hu", "sv", "da",
         "nb", "fi", "uk", "ru", "tr", "ja", "ko", "zh", "zh-tw", "id", "ms", "fil",
         "vi", "th", "hi", "ar", "he"]

# slug -> store screenshot file. The first is the hero.
SLIDES = [("airstrike-defense-lone-warrior", "01-menu"),
          ("drone-defense-game-explosions", "02-free-explosions"),
          ("night-boss-battle-passenger-planes", "03-boss"),
          ("swarm-drones-ballistic-missile", "04-passenger-flights"),
          ("pro-campaigns-20-cities", "05-pro-campaigns"),
          ("pro-city-launch-coast", "06-pro-city"),
          ("command-airship-boss", "07-final-boss"),
          ("armory-upgrades-railgun-laser", "08-armory"),
          ("customize-blades-explosions", "09-customize")]

WIDTH = 1200
QUALITY = 74


def convert(src, dst):
    im = Image.open(src).convert("RGB")
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / float(im.width))), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=QUALITY, method=6)
    return im.size, os.path.getsize(dst)


def sections(md):
    """'## Heading' -> body text, in order."""
    out, key, buf = {}, None, []
    for line in md.splitlines():
        if line.startswith("## "):
            if key:
                out[key] = "\n".join(buf).strip()
            key, buf = line[3:].strip().lower(), []
        elif key:
            buf.append(line)
    if key:
        out[key] = "\n".join(buf).strip()
    return out


def pick(secs, prefix):
    for k, v in secs.items():
        if k.startswith(prefix):
            return v
    raise KeyError(prefix)


def read_listing(code):
    name = "listing.md" if code == "en" else "listing-%s.md" % code
    with open(os.path.join(KIT, name), encoding="utf-8") as fh:
        secs = sections(fh.read())
    pro = pick(secs, "pro add-on")
    pro_name = re.search(r"^Name:\s*(.+)$", pro, re.M).group(1).strip()
    pro_desc = re.search(r"^Description:\s*(.+)$", pro, re.M).group(1).strip()
    return {
        "title": pick(secs, "product name").strip(),
        "short": pick(secs, "short description").strip(),
        "description": [p.strip() for p in re.split(r"\n\s*\n", pick(secs, "description")) if p.strip()],
        "features": [l.lstrip("- ").strip() for l in pick(secs, "features").splitlines() if l.strip()],
        "pro_name": pro_name,
        "pro_desc": pro_desc,
        "search_terms": [t.strip() for t in re.split(r"[;；،]", pick(secs, "search terms")) if t.strip()],
    }


# ---------------------------------------------------------------- social card

CARD = (1200, 630)
INK = (255, 255, 255)
GOLD = (255, 196, 64)
MUTED = (214, 222, 240)


def font(names, size):
    for name in names:
        for candidate in (name, os.path.join("C:\\Windows\\Fonts", name),
                          os.path.join("/usr/share/fonts/truetype/dejavu", name)):
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                continue
    return ImageFont.load_default()


BOLD = ["segoeuib.ttf", "DejaVuSans-Bold.ttf"]
REG = ["segoeui.ttf", "DejaVuSans.ttf"]


def build_og():
    """The game's key art (rooftop soldier, burning sky) with the name on the right."""
    src = os.path.join(APP, "airstrike-defense", "assets", "poster.jpg")
    art = Image.open(src).convert("RGB")
    art = art.resize((CARD[0], round(art.height * CARD[0] / float(art.width))), Image.LANCZOS)
    top = (art.height - CARD[1]) // 2
    bg = art.crop((0, top, CARD[0], top + CARD[1]))
    # Darken the right side so the words read; the soldier stays on the left.
    shade = Image.new("L", CARD)
    d = ImageDraw.Draw(shade)
    for x in range(CARD[0]):
        d.line([(x, 0), (x, CARD[1])], fill=max(0, min(205, int((x - 430) * 0.62))))
    card = Image.composite(Image.new("RGB", CARD, (8, 12, 20)), bg, shade)
    draw = ImageDraw.Draw(card)
    x = 640
    side = 112
    if os.path.exists(ICON_SRC):
        icon = Image.open(ICON_SRC).convert("RGBA").resize((side, side), Image.LANCZOS)
        card.paste(icon, (x, 64), icon)
    draw.text((x, 200), "Airstrike Defense", font=font(BOLD, 50), fill=INK)
    draw.text((x, 268), "LONE WARRIOR", font=font(BOLD, 42), fill=GOLD)
    draw.text((x, 342), "Drone & missile defense game", font=font(REG, 28), fill=MUTED)
    draw.text((x, 380), "for Windows 10 & 11", font=font(REG, 28), fill=MUTED)
    draw.text((x, 440), "Slice drones, missiles & jets", font=font(REG, 24), fill=MUTED)
    draw.text((x, 474), "50 waves  ·  10 bosses  ·  No ads", font=font(REG, 24), fill=MUTED)
    draw.text((x, 550), "Free on the Microsoft Store", font=font(BOLD, 26), fill=GOLD)
    os.makedirs(SRC_IMG, exist_ok=True)
    card.save(os.path.join(SRC_IMG, "airstrike-defense-og.png"), "PNG", optimize=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isdir(KIT):
        print("  airstrike-defense: store kit not found at %s - keeping committed files" % KIT)
        return 0
    text_only = "--text-only" in sys.argv

    listing = {c: read_listing(c) for c in CODES}
    with open(LISTING, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(listing, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("  airstrike-defense: listing text for %d languages" % len(listing))
    if text_only:
        return 0

    total = 0
    for code in CODES:
        for slug, shot in SLIDES:
            src = os.path.join(KIT, "screenshots", code, shot + ".png")
            if not os.path.exists(src):
                print("!! missing %s" % src)
                continue
            _size, n = convert(src, os.path.join(OUT, code, slug + ".webp"))
            total += n
    print("  airstrike-defense: %d shots, %.1f MB" % (len(CODES) * len(SLIDES), total / 1e6))

    os.makedirs(SRC_IMG, exist_ok=True)
    Image.open(ICON_SRC).convert("RGBA").save(os.path.join(SRC_IMG, "airstrike-defense-icon.png"))
    build_og()
    print("  airstrike-defense: icon and social card written to assets/images/_src/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
