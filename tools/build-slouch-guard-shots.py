#!/usr/bin/env python3
"""
Build the SlouchGuard imagery and listing text the landing pages need.

Sources, all in the SlouchGuard application repository:

  * SlouchGaurdScreenshotsv2/<tag>/Screenshots - the Partner Center upload kit:
    9 localized 3840x2160 slides;
  * SlouchGaurdScreenshotsv2/_source/listing/text.json - the Store listing and
    the words on the slides, per language;
  * SlouchGuard/SlouchGuard/Strings/<tag>/Resources.resw - the app's own
    strings. The page reuses its setup steps, "How it works" text, stretch
    routines and Pro feature labels, so it says what the app says.

Writes assets/images/slouch-guard/<site locale>/<slug>.webp,
tools/slouch-guard-listing.json and the 1200x630 social card (into
assets/images/_src, compressed by build-images.py).

If the app repository is not checked out, this script says so and exits 0.

Run:  python tools/build-slouch-guard-shots.py            (slides, text, card)
      python tools/build-slouch-guard-shots.py --text-only
"""
import json
import os
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "slouch-guard")
LISTING = os.path.join(ROOT, "tools", "slouch-guard-listing.json")
SRC_IMG = os.path.join(ROOT, "assets", "images", "_src")

# The application repository. Override with SLOUCHGUARD_REPO.
APP = os.environ.get("SLOUCHGUARD_REPO", os.path.join(
    "C:\\", "Drive", "git", "SlouchGaurd", "SlouchGuard"))
KIT = os.path.join(APP, "SlouchGaurdScreenshotsv2")
TEXT = os.path.join(KIT, "_source", "listing", "text.json")
RESW = os.path.join(APP, "SlouchGuard", "SlouchGuard", "Strings")
ICON_SRC = os.path.join(KIT, "_source", "assets", "logo.png")

# The app's 19 languages; the site uses the same codes as listing/text.json.
LOCALES = ["en", "de", "fr", "es", "it", "pt", "nl", "pl", "ru", "tr", "ja",
           "ko", "zh", "th", "id", "hi", "ta", "ur", "ar"]

# slug -> store slide number. Slide 2 is eight text tiles on a plain
# background; the page sets the same tiles as real text, so it is not shipped.
# The slugs are English keyword phrases in every locale: image search reads
# the file name, and one name per picture keeps the paths predictable.
SLIDES = [("posture-reminder-app", 1), ("slouch-detection-webcam", 3),
          ("posture-alert-screen-glow", 4), ("lightweight-posture-app", 5),
          ("private-posture-corrector", 6), ("posture-calibration-setup", 7),
          ("posture-history-streaks", 8), ("desk-stretch-reminder", 9)]

# StretchLibrary.cs, in the app's order: (id, seconds, free).
STRETCHES = [("NeckTilt", 20, True), ("ShoulderRoll", 20, True), ("ChinTuck", 15, True),
             ("ChestOpener", 25, False), ("SeatedTwist", 20, False), ("WristStretch", 20, False),
             ("UpperBackReach", 25, False), ("StandAndHinge", 30, False),
             ("CalfRaises", 30, False), ("EyeReset", 20, False)]

UI = ["HowItWorksTitle", "HowItWorks", "HowWorksTitle", "HowWorksDesc",
      "OnboardTitle2", "OnboardBody2", "OnboardTitle3", "OnboardBody3",
      "OnboardPrivacy1", "OnboardPrivacy2", "OnboardPrivacy3",
      "ProfilesLabel", "ProfilesDesc", "HabitSummary", "Past30Days",
      "GlowStyle", "GlowStyleDesc", "ExportLabel", "ExportDesc",
      "ProSectionTitle", "StretchLibraryTitle"]
UI += ["HowWorksSec%d%s" % (n, s) for n in (1, 2, 3) for s in ("Title", "Desc")]
UI.remove("HowItWorksTitle")

WIDTH = 1200
QUALITY = 76


def convert(src, dst):
    im = Image.open(src).convert("RGB")
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / float(im.width))), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=QUALITY, method=6)
    return im.size, os.path.getsize(dst)


def resw(code):
    tag = {"zh": "zh-Hans"}.get(code, code)
    root = ET.parse(os.path.join(RESW, tag, "Resources.resw")).getroot()
    return {d.get("name"): (d.findtext("value") or "").replace("\r\n", "\n")
            for d in root.findall("data")}


def read_listing(code, d):
    ui = resw(code)
    hold = ui["StretchDurationLabel"]
    free = "%s – %s" % (d["free"], d["cap"])
    colon = {"ja": "：", "zh": "：", "fr": " : "}.get(code, ": ")
    return {
        "title": d["title"], "tagline": d["tagline"], "h1": d["h1"], "h2": d["h2"],
        "short": d["short"], "intro": d["intro"], "light": d["light"],
        "free": d["free"], "cap": d["cap"], "free_word": d["fw"],
        "chips": d["chips"], "overview_kicker": d["ok"], "overview_title": d["ot"],
        "tiles": d["tiles"], "extra": d["extra"], "note": d["note"],
        "pro_h": d["proH"], "pro_p": d["proP"], "free_p": d["freeP"],
        "shots": [{"kicker": s[0], "title": s[1], "points": s[2:]} for s in d["shots"]],
        "captions": ["%s %s %s" % (d["h1"], d["h2"], free)]
                    + ["%s – %s" % (s[1], s[2]) for s in d["shots"]],
        "features": [free] + ["%s%s%s" % (a, colon, b) for a, b in d["tiles"]] + d["extra"],
        "ui": {k: ui[k] for k in UI},
        "stretches": [{"name": ui["StretchName_" + i], "step": ui["StretchStep_" + i],
                       "hold": hold.replace("{0}", str(s)), "free": f}
                      for i, s, f in STRETCHES],
    }


# ---------------------------------------------------------------- social card

CARD = (1200, 630)
GOLD = (255, 209, 102)
INK = (7, 32, 63)
BG_TOP = (20, 88, 216)
BG_BOTTOM = (7, 26, 58)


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
    icon = Image.open(ICON_SRC).convert("RGB").resize((side, side), Image.LANCZOS)
    mask = Image.new("L", (side * 4, side * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, side * 4 - 1, side * 4 - 1], radius=56 * 4, fill=255)
    card.paste(icon, (80, (CARD[1] - side) // 2), mask.resize((side, side), Image.LANCZOS))
    x = 80 + side + 60
    draw.text((x, 150), "SlouchGuard", font=font("segoeuib.ttf", 84), fill="#ffffff")
    draw.text((x, 256), "Posture reminder & posture corrector for Windows",
              font=font("segoeui.ttf", 32), fill="#cfe3ff")
    draw.text((x, 314), "Webcam posture check  ·  No video saved or sent",
              font=font("segoeuib.ttf", 29), fill="#67e8f9")
    label = "Free, no time limit"
    f = font("segoeuib.ttf", 28)
    w = draw.textlength(label, font=f)
    draw.rounded_rectangle([x, 392, x + w + 56, 450], radius=29, fill=GOLD)
    draw.text((x + 28, 402), label, font=f, fill=INK)
    draw.text((x + w + 80, 404), "Microsoft Store", font=font("segoeui.ttf", 27), fill="#cfe3ff")
    out = os.path.join(SRC_IMG, "slouch-guard-og.png")
    card.save(out, "PNG", optimize=True)
    print("  social card -> %s" % os.path.relpath(out, ROOT))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.exists(TEXT):
        print("  SlouchGuard listing kit not found at:\n    %s" % KIT)
        print("  Leaving committed images and listing text as they are.")
        return 0
    text_only = "--text-only" in sys.argv
    with open(TEXT, encoding="utf-8") as fh:
        text = json.load(fh)

    listing, total, dims = {}, 0, None
    if not text_only:
        build_og()
    for code in LOCALES:
        listing[code] = read_listing(code, text[code])
        if text_only:
            continue
        tag = {"en": "en-us", "zh": "zh-hans"}.get(code, code)
        for slug, n in SLIDES:
            src = os.path.join(KIT, tag, "Screenshots", "DesktopScreenshot%d.png" % n)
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
