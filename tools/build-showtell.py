#!/usr/bin/env python3
"""
Generate /showtell/ - "Showtell: Tutorial Video Maker & Screen Recorder", the
Microsoft Store (WinUI 3) app that records the screen once and makes a
polished, captioned how-to video and a step-by-step guide from it, in the
app's 25 languages.

Built on the same template as /steptell/, /KeepOne/ and /smart-photos/: its
own navigation tree whose language switcher lists only the Showtell locales,
every CTA pointing at the Microsoft Store listing, the real store slides in
the hero and the gallery, and the install bar / back-to-top chrome wrapped in
tools/build-ux.py's BEGIN/END markers so that builder replaces it rather than
appending a copy. build-nav-apps.py later swaps the navigation's app menu for
the Apps link and the footer for the localized studio footer.

The folder is /showtell/ in lower case, like /steptell/: the privacy policy
given to Partner Center is /showtell/privacy.html. This builder writes
index.html files only; privacy.html is hand-written.

The copy comes from two files:

  * tools/showtell-listing.json - the store listing's own translated text
    (localized title, short description, description, feature bullets, slide
    captions) and the words on the store slides, refreshed from the app
    repository by tools/build-showtell-shots.py.
  * tools/showtell-strings.json - what is written for this page: the
    at-a-glance facts, pricing, the three steps, the comparison, the optional
    on-device AI downloads, who it is for, privacy details and the FAQ. Every
    claim was checked on 2026-12-15 against the app repository's
    docs/showtell (README, DECISIONS, PROGRESS, STORE_IDS), the package
    manifest and the Store listing the owner wrote.

Facts the page keeps to:
  * every feature is free with no time limit; free exports carry a small
    "Made with Showtell from Dhinovatech.com" corner label and an end card;
    Showtell Pro, one durable add-on (9N7ZV3HB5HV4), removes both and changes
    nothing else (DECISIONS S-007, S-015). No price is printed; the JSON-LD
    Offer is the app's own price, 0;
  * nothing a user records is sent anywhere. The only network access is three
    optional downloads, each made once after the user agrees, from fixed
    Hugging Face addresses, accepted only on a pinned checksum: the AI writer
    (Gemma 4 E2B with its vision file, about 3.8 GB, S-012/S-038), natural
    voices (Kokoro, 312 MB, 12 voices in American and British English,
    Spanish, Italian and Brazilian Portuguese, S-019..S-021) and accurate
    captions (Whisper large-v3-turbo, 574 MB, S-026). The models run on the
    processor; no graphics card is needed;
  * Windows 10 version 22H2 (build 19045, the manifest's MinVersion) or
    Windows 11, x64 and ARM64; 8 GB RAM, 16 GB recommended for the AI tools
    (requirements);
  * the comparison names no product: it sets Showtell against "a basic screen
    recorder" and "a recorder plus a separate video editor". Only the FAQ
    names Windows' own Snipping Tool, and only to say what it leaves to you.

Store links are ordinary https://apps.microsoft.com/detail/... URLs so they
work everywhere and stay crawlable; assets/js/ux.js upgrades them to
ms-windows-store:// in place when the visitor is on Windows.

Run:  python tools/build-showtell.py   (or, better, tools/build-all.py)
Idempotent: every page is rewritten from the two JSON files on each run.
"""
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")


def _load(name):
    with open(os.path.join(TOOLS, name), encoding="utf-8") as fh:
        return json.load(fh)


S = _load("showtell-strings.json")
LISTING = _load("showtell-listing.json")
CONSENT_L = _load("consent-strings.json")

SECTION = "showtell"
SITE = "https://www.dhinovatech.com"
STORE_ID = "9P9K7JCZCQB1"
STORE = "https://apps.microsoft.com/detail/" + STORE_ID
STORE_UTM = STORE + "?ocid=dhinovatech_showtell"

ICON = "/assets/images/showtell-icon.png"
ICON_WEBP = "/assets/images/showtell-icon.webp"
PRIVACY = "/showtell/privacy.html"
STEPTELL = "/steptell/"
# When the page's copy last changed in substance; the WebPage schema reports it.
MODIFIED = "2026-12-15"
OGIMG = "/assets/images/showtell-og.png"
OGW, OGH = 1200, 630
OGALT = ("Showtell - free screen recorder and tutorial video maker for Windows: "
         "auto zoom, captions and a step-by-step guide from one recording")

# The store slides tools/build-showtell-shots.py writes. HERO is slide 1; the
# other eight are slides 3-10, in the order of listing "shots" and of
# listing "captions"[2:].
HERO = "tutorial-video-maker"
SHOTS = ["auto-zoom-screen-recording", "step-by-step-guide", "record-screen-voice-webcam",
         "video-editor", "ai-narration-captions", "blur-passwords-in-video",
         "export-youtube-tiktok-pdf", "languages"]
SHOT_W, SHOT_H = 1200, 675
SHOT_ICONS = ["bi-magic", "bi-list-ol", "bi-record-circle", "bi-film", "bi-stars",
              "bi-eye-slash", "bi-box-arrow-up-right", "bi-translate"]
# The eight "all in one app" tiles of store slide 2, in the kit's order.
TILE_ICONS = ["bi-record-circle", "bi-magic", "bi-list-ol", "bi-film", "bi-stars",
              "bi-eye-slash", "bi-box-arrow-up-right", "bi-translate"]
CHIP_ICONS = ["bi-zoom-in text-info", "bi-list-ol text-warning", "bi-stars text-success"]
STEP_ICONS = ["bi-record-circle", "bi-magic", "bi-send"]
USE_ICONS = ["bi-mortarboard", "bi-display", "bi-headset", "bi-easel", "bi-youtube", "bi-bug"]
# Description paragraphs 2-8 are "HEADING\n• bullet..." sections; each becomes
# a card in the "what it does" section, in this order and with these icons.
DEEP = [(2, "bi-magic"), (3, "bi-list-ol"), (4, "bi-record-circle"), (5, "bi-film"),
        (6, "bi-stars"), (7, "bi-shield-lock"), (8, "bi-box-arrow-up-right")]
AI_ICONS = ["bi-pencil-square", "bi-badge-cc", "bi-soundwave"]
# Format names are the same in every language.
FORMATS = ["MP4 (H.264 / HEVC)", "GIF", "PDF", "Word (.docx)", "PowerPoint (.pptx)",
           "HTML", "Markdown", "SCORM 1.2 / 2004", "SRT", "VTT", "MP3", "M4A", "WAV",
           "ZIP", ".showtell"]

# How Showtell, a basic screen recorder and a recorder plus a separate editor
# fare on each row of the comparison, the same in every language:
# y = yes, p = partly or by hand, n = no. Rows follow t["cmp_rows"].
CMP_MARKS = [
    "yyy",  # records screen, window or area with voice and computer sound
    "ynp",  # zoom follows every click automatically
    "ynn",  # numbered step-by-step guide from the same recording
    "ynp",  # passwords and private details blurred automatically
    "ynp",  # pauses cut and waiting sped up automatically
    "ynp",  # captions and narration made on your PC, nothing uploaded
    "ypy",  # one-click export for YouTube, Shorts, TikTok, Teams
    "ypp",  # no account, no subscription
]
MARK_ICON = {"y": "bi-check-circle-fill peer-y", "p": "bi-dash-circle-fill peer-p",
             "n": "bi-x-circle-fill peer-n"}

# Strings keys that are the same in every language, so only "en" carries them.
SAME_IN_ALL = {"cmp_us", "free_title", "pro_title"}

GA_ID = "G-T0S5ZW1QGM"
HEAD_BEGIN = "  <!-- BEGIN generated analytics + consent block -->"
HEAD_END = "  <!-- END generated analytics + consent block -->"
BAR_BEGIN = "<!-- BEGIN generated consent banner -->"
BAR_END = "<!-- END generated consent banner -->"

DENIED_REGIONS = [
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE",
    "IS", "LI", "NO",
    "GB", "CH",
]

# (code, menu label, dir, hreflang, og locale) - the app's 25 languages.
LANGS = [
    ("en", "English", "ltr", "en", "en_US"),
    ("de", "Deutsch (German)", "ltr", "de", "de_DE"),
    ("fr", "Français (French)", "ltr", "fr", "fr_FR"),
    ("es", "Español (Spanish)", "ltr", "es", "es_ES"),
    ("it", "Italiano (Italian)", "ltr", "it", "it_IT"),
    ("pt", "Português (Brasil)", "ltr", "pt-BR", "pt_BR"),
    ("nl", "Nederlands (Dutch)", "ltr", "nl", "nl_NL"),
    ("pl", "Polski (Polish)", "ltr", "pl", "pl_PL"),
    ("cs", "Čeština (Czech)", "ltr", "cs", "cs_CZ"),
    ("ro", "Română (Romanian)", "ltr", "ro", "ro_RO"),
    ("da", "Dansk (Danish)", "ltr", "da", "da_DK"),
    ("sv", "Svenska (Swedish)", "ltr", "sv", "sv_SE"),
    ("nb", "Norsk (Norwegian)", "ltr", "nb", "nb_NO"),
    ("fi", "Suomi (Finnish)", "ltr", "fi", "fi_FI"),
    ("uk", "Українська (Ukrainian)", "ltr", "uk", "uk_UA"),
    ("tr", "Türkçe (Turkish)", "ltr", "tr", "tr_TR"),
    ("ja", "日本語 (Japanese)", "ltr", "ja", "ja_JP"),
    ("ko", "한국어 (Korean)", "ltr", "ko", "ko_KR"),
    ("zh", "简体中文 (Simplified Chinese)", "ltr", "zh-Hans", "zh_CN"),
    ("zh-tw", "繁體中文 (Traditional Chinese)", "ltr", "zh-Hant", "zh_TW"),
    ("th", "ไทย (Thai)", "ltr", "th", "th_TH"),
    ("vi", "Tiếng Việt (Vietnamese)", "ltr", "vi", "vi_VN"),
    ("id", "Bahasa Indonesia (Indonesian)", "ltr", "id", "id_ID"),
    ("ar", "العربية (Arabic)", "rtl", "ar", "ar_AR"),
    ("he", "עברית (Hebrew)", "rtl", "he", "he_IL"),
]
BY_CODE = {row[0]: row for row in LANGS}

E = html.escape


def url_for(code):
    return "/%s/" % SECTION if code == "en" else "/%s/%s/" % (SECTION, code)


def abs_url(code):
    return SITE + url_for(code)


def shot_url(code, slug):
    rel = "assets/images/showtell/%s/%s.webp" % (code, slug)
    if code != "en" and not os.path.exists(os.path.join(ROOT, rel)):
        rel = "assets/images/showtell/en/%s.webp" % slug
    return "/" + rel


def built_langs():
    return [x for x in LANGS if x[0] in LISTING and x[0] in S]


def split_section(p):
    """A description section: (heading line, [bullets without their mark])."""
    head, _sep, rest = p.partition("\n")
    bullets = [b.strip().lstrip("•").strip() for b in rest.split("\n") if b.strip()]
    return head.strip(), bullets


def _region_js(codes, per_row=10, indent=" " * 8):
    rows = [", ".join("'%s'" % c for c in codes[i:i + per_row])
            for i in range(0, len(codes), per_row)]
    return (",\n" + indent).join(rows)


def analytics_block():
    return """%s
  <!-- Google tag (gtag.js), gated by Consent Mode v2. -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('consent', 'default', {
      'ad_storage': 'denied',
      'ad_user_data': 'denied',
      'ad_personalization': 'denied',
      'analytics_storage': 'denied',
      'functionality_storage': 'granted',
      'security_storage': 'granted',
      'region': [
        %s
      ],
      'wait_for_update': 500
    });
    gtag('consent', 'default', {
      'ad_storage': 'denied',
      'ad_user_data': 'denied',
      'ad_personalization': 'denied',
      'analytics_storage': 'granted',
      'functionality_storage': 'granted',
      'security_storage': 'granted'
    });
    (function () {
      try {
        var answered = localStorage.getItem('dhin-consent');
        if (answered === 'granted' || answered === 'denied') {
          gtag('consent', 'update', {'analytics_storage': answered});
        }
      } catch (e) { }
    })();
    gtag('js', new Date());
    gtag('config', '%s');
  </script>
%s""" % (HEAD_BEGIN, GA_ID, _region_js(DENIED_REGIONS), GA_ID, HEAD_END)


def _consent(code):
    return CONSENT_L.get(code) or CONSENT_L.get(code.split("-")[0]) or CONSENT_L["en"]


def consent_banner_html(code):
    c = _consent(code)
    return """%s
<div class="consent-bar" id="consentBar" role="region" aria-label="%s" hidden>
  <p class="consent-bar-text">%s <a href="/privacy.html" class="consent-bar-link">%s</a></p>
  <div class="consent-bar-actions">
    <button type="button" class="consent-btn consent-btn-ghost" data-consent="deny">%s</button>
    <button type="button" class="consent-btn consent-btn-solid" data-consent="allow">%s</button>
  </div>
</div>
<script src="/assets/js/consent.js"></script>
%s""" % (BAR_BEGIN, E(c["aria"]), E(c["body"]), E(c.get("privacy", "Privacy Policy")),
         E(c["decline"]), E(c["accept"]), BAR_END)


def privacy_label(code):
    return _consent(code).get("privacy", "Privacy Policy")


# --------------------------------------------------------------------------
# Shared navigation - Showtell owns its own language tree.
# --------------------------------------------------------------------------

def lang_items(active, icon):
    out = []
    for code, label, _d, _hl, _og in built_langs():
        cls = "dropdown-item py-1 small"
        icon_cls = "bi %s text-primary me-2" % icon
        if code == active:
            cls += " active fw-bold"
            icon_cls = "bi %s me-2" % icon
        out.append(
            '<li><a class="%s" href="%s"%s><i class="%s" aria-hidden="true"></i>%s</a></li>'
            % (cls, url_for(code), ' aria-current="true"' if code == active else '',
               icon_cls, E(label)))
    return "".join(out)


def navbar(code, t):
    return """  <nav class="navbar navbar-expand-lg navbar-dhin sticky-top py-3">
    <div class="container">
      <a class="navbar-brand d-flex align-items-center gap-2" href="/">
        <img src="/assets/images/LogoWithText.webp" alt="Dhinovatech" class="brand-logo-with-text-img" decoding="async" width="512" height="82">
      </a>
      <button class="navbar-toggler border-0 text-white" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
        <i class="bi bi-list fs-2" aria-hidden="true"></i>
      </button>
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav ms-auto align-items-lg-center">
          <li class="nav-item">
            <a class="nav-link nav-link-custom" href="/">Home</a>
          </li>

          <!-- Our Apps - build-nav-apps.py replaces this menu with the Apps link -->
          <li class="nav-item dropdown">
            <a class="nav-link nav-link-custom dropdown-toggle active" href="#" id="appsDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">
              Our Apps
            </a>
            <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg mt-2" aria-labelledby="appsDropdown">
              <li><a class="dropdown-item py-2" href="/showtell/"><img src="__ICON__" alt="Showtell Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">Showtell Tutorial Video Maker</a></li>
              <li><a class="dropdown-item py-2" href="/steptell/"><img src="/assets/images/steptell-icon.webp" alt="Steptell Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">Steptell Steps Recorder</a></li>
              <li><a class="dropdown-item py-2" href="/apps/">All apps</a></li>
            </ul>
          </li>

          <li class="nav-item">
            <a class="nav-link nav-link-custom" href="/about.html">About Us</a>
          </li>
          <li class="nav-item">
            <a class="nav-link nav-link-custom" href="/contact.html">Contact Us</a>
          </li>

          <!-- Language Selector - Showtell only -->
          <li class="nav-item dropdown ms-lg-2 mt-2 mt-lg-0">
            <button class="btn btn-outline-primary dropdown-toggle fw-semibold px-3 py-2 rounded-3 shadow d-flex align-items-center gap-2" type="button" id="langSelector" data-bs-toggle="dropdown" aria-expanded="false">
              <i class="bi bi-translate fs-5" aria-hidden="true"></i> <span>__LANG_LABEL__</span>
            </button>
            <ul class="dropdown-menu dropdown-menu-dark dropdown-menu-end border-secondary shadow-lg mt-2 scrollable-menu" style="max-height: 380px; overflow-y: auto;" aria-labelledby="langSelector">
              __LANG_SELECTOR__
            </ul>
          </li>

          <!-- Microsoft Store CTA -->
          <li class="nav-item ms-lg-2 mt-3 mt-lg-0">
            <a href="__STORE__" target="_blank" rel="noopener" class="btn btn-primary fw-bold px-3 py-2 rounded-3 shadow d-flex align-items-center gap-2">
              <i class="bi bi-microsoft fs-5" aria-hidden="true"></i> __STORE_CTA__
            </a>
          </li>
        </ul>
      </div>
    </div>
  </nav>
""".replace("__LANG_SELECTOR__", lang_items(code, "bi-translate")) \
   .replace("__LANG_LABEL__", E(BY_CODE[code][1])) \
   .replace("__ICON__", ICON_WEBP) \
   .replace("__STORE__", E(STORE_UTM)) \
   .replace("__STORE_CTA__", E(t["cta_store"]))


# build-nav-apps.py replaces this with the localized studio footer (current
# app highlighted, its privacy policy kept); it is here so the page is whole
# when this builder runs alone.
FOOTER = """  <footer class="footer-dhin">
    <div class="container">
      <div class="row gy-4 mb-5">
        <div class="col-lg-4">
          <a class="d-flex align-items-center gap-2 mb-3" href="/">
            <img src="/assets/images/LogoWithText.webp" alt="Dhinovatech Logo" class="brand-logo-with-text-img" loading="lazy" decoding="async" width="512" height="82">
          </a>
          <p class="text-secondary small pe-lg-4">
            Dhinovatech is an independent app studio making privacy-first mobile &amp; desktop apps, available on Google Play and Microsoft Store.
          </p>
        </div>
        <div class="col-lg-2 col-6">
          <h4 class="h6 text-white fw-bold mb-3">Studio</h4>
          <ul class="list-unstyled small d-flex flex-column gap-2 mb-0">
            <li><a href="/" class="footer-link">Home</a></li>
            <li><a href="/apps/" class="footer-link">Apps</a></li>
            <li><a href="/about.html" class="footer-link">About Us</a></li>
            <li><a href="/contact.html" class="footer-link">Contact Us</a></li>
            <li><a href="/privacy.html" class="footer-link">Privacy Policy</a></li>
            <li><a href="/terms.html" class="footer-link">Terms of Service</a></li>
          </ul>
        </div>
        <div class="col-lg-3 col-6">
          <h4 class="h6 text-white fw-bold mb-3">Our Applications</h4>
          <ul class="list-unstyled small d-flex flex-column gap-2 mb-0">
            <li><a href="/showtell/" class="footer-link text-primary fw-semibold"><i class="bi bi-camera-reels me-1" aria-hidden="true"></i> Showtell Tutorial Video Maker</a></li>
            <li><a href="/steptell/" class="footer-link"><i class="bi bi-record-circle me-1" aria-hidden="true"></i> Steptell Steps Recorder</a></li>
            <li><a href="/smart-photos/" class="footer-link"><i class="bi bi-images me-1" aria-hidden="true"></i> Smart Photos</a></li>
            <li><a href="/KeepOne/" class="footer-link"><i class="bi bi-intersect me-1" aria-hidden="true"></i> KeepOne Duplicate Finder</a></li>
            <li><a href="/apps/" class="footer-link"><i class="bi bi-grid me-1" aria-hidden="true"></i> All apps</a></li>
          </ul>
        </div>
        <div class="col-lg-3">
          <h4 class="h6 text-white fw-bold mb-3">Support &amp; Legal</h4>
          <p class="small text-secondary mb-2"><i class="bi bi-envelope-fill me-2 text-primary" aria-hidden="true"></i>support@dhinovatech.com</p>
          <p class="small text-secondary mb-2"><i class="bi bi-globe me-2 text-primary" aria-hidden="true"></i>www.dhinovatech.com</p>
          <p class="small mb-0"><a href="/showtell/privacy.html" class="footer-link"><i class="bi bi-shield-check me-2 text-primary" aria-hidden="true"></i>Showtell Privacy Policy</a></p>
        </div>
      </div>
      <div class="pt-4 border-top border-secondary text-center text-secondary small">
        <p class="mb-0">&copy; 2026 Dhinovatech. All rights reserved.</p>
      </div>
    </div>
  </footer>
"""

# Same structure as the Steptell, KeepOne and Smart Photos pages, re-keyed to
# the store slides: plum background, pink accent (#ff4d8d, the coloured half
# of every slide headline) and the yellow of the "100% FREE" badge. The custom
# properties are declared site-wide in custom.css, so re-declaring them here
# re-keys the shared chrome for this section only. Blue stays reserved for the
# Microsoft Store buttons (.btn-primary, .btn-store-ms are not touched).
PAGE_CSS = """  <style>
    :root {
      --dhin-accent-blue: #ff4d8d;
      --dhin-border-glow: rgba(255, 77, 141, 0.32);
      --dhin-shadow-glow: 0 0 25px rgba(255, 77, 141, 0.18);
      --dhin-gradient-primary: linear-gradient(135deg, #ff4d8d 0%, #8b5cf6 100%);
      --sh-pink: #ff4d8d;
      --sh-pink-soft: #ff8fbf;
      --sh-yellow: #ffd15c;
      --sh-violet: #8b5cf6;
      --sh-ink: #1b0b3f;
    }
    :root, [data-bs-theme="dark"] {
      --bs-primary-rgb: 255, 77, 141;
      --bs-primary-bg-subtle: rgba(255, 77, 141, 0.12);
      --bs-primary-border-subtle: rgba(255, 77, 141, 0.32);
      --bs-primary-text-emphasis: #ff8fbf;
    }
    .text-primary { color: #ff6ba0 !important; }
    .text-gradient {
      background: linear-gradient(135deg, #ffd15c 0%, #ff8fbf 45%, #ff4d8d 100%);
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .btn-dhin-primary { box-shadow: 0 4px 15px rgba(255, 77, 141, 0.24); }
    .btn-dhin-primary:hover { box-shadow: 0 8px 25px rgba(255, 77, 141, 0.38); }
    .btn-dhin-outline:hover { background: rgba(255, 77, 141, 0.1); }
    .hero-section {
      padding: 56px 0 64px;
      background:
        radial-gradient(circle at 20% 15%, rgba(139, 92, 246, 0.30) 0%, rgba(8, 12, 20, 0) 58%),
        radial-gradient(circle at 85% 70%, rgba(255, 77, 141, 0.16) 0%, rgba(8, 12, 20, 0) 55%);
    }
    @media (max-width: 991.98px) { .hero-section { padding: 32px 0 48px; } }
    .hero-title { overflow-wrap: anywhere; }

    .glow-aura-violet { box-shadow: 0 0 45px rgba(139, 92, 246, 0.35); }
    .sh-icon-box {
      width: 52px; height: 52px; border-radius: 14px;
      display: flex; align-items: center; justify-content: center;
      font-size: 1.4rem; flex-shrink: 0;
      background: linear-gradient(135deg, rgba(255,77,141,0.18), rgba(139,92,246,0.18));
      color: var(--sh-pink-soft); border: 1px solid rgba(255,77,141,0.32);
    }
    .sh-icon-box-sm { width: 38px; height: 38px; font-size: 1.1rem; border-radius: 10px; }
    .sh-badge-row { display: flex; flex-wrap: wrap; gap: .5rem; }
    .sh-step {
      width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-weight: 800; font-size: 1.1rem;
      background: rgba(255,77,141,0.16); color: var(--sh-pink-soft);
      border: 1px solid rgba(255,77,141,0.45);
    }

    /* Hero */
    .sh-hero-icon { width: 60px; height: 60px; flex-shrink: 0; }
    .sh-hero-icon img { width: 100%; height: 100%; object-fit: contain; display: block; }
    .sh-hero-kind { font-weight: 600; color: #e2e8f0; font-size: .95rem; line-height: 1.3; }
    .sh-hero-tagline {
      font-size: clamp(1.15rem, 1rem + 0.8vw, 1.6rem); font-weight: 500;
      line-height: 1.35; letter-spacing: 0; color: #ff8fbf; margin-top: .6rem;
    }
    .sh-cta-strip .sh-price { margin: 0; }
    .sh-price {
      display: flex; align-items: center; gap: .5rem; flex-wrap: wrap;
      font-size: .92rem; color: #cbd5e1;
    }
    .sh-price-tag {
      background: var(--sh-yellow); color: var(--sh-ink);
      border-radius: 20px; padding: 3px 14px; font-size: .95rem; font-weight: 800;
      white-space: nowrap; text-decoration: none;
      box-shadow: 0 0 18px rgba(255, 209, 92, .3);
    }
    .sh-price-tag:hover { color: var(--sh-ink); background: #ffdf85; }
    .sh-window {
      border-radius: 14px; overflow: hidden; background: #2a0f5c;
      border: 1px solid rgba(255,255,255,.12);
      box-shadow: 0 30px 70px -25px rgba(0,0,0,.9);
    }
    .sh-window img { display: block; width: 100%; height: auto; }

    .sh-narrow { max-width: 760px; }

    /* At a glance */
    .sh-glance-def { font-size: 1.1rem; color: #e2e8f0; line-height: 1.6; }
    .sh-facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0; margin: 0; }
    .sh-fact { padding: 1rem 1.1rem; border-top: 1px solid rgba(255,255,255,.08); }
    .sh-fact dt { font-size: .75rem; text-transform: uppercase; letter-spacing: .06em; color: var(--sh-pink-soft); font-weight: 700; margin-bottom: .3rem; }
    .sh-fact dd { margin: 0; font-size: .92rem; color: #cbd5e1; }

    /* Screenshot gallery */
    .sh-shot { overflow: hidden; margin: 0; }
    .sh-shot img { display: block; width: 100%; height: auto; border-bottom: 1px solid rgba(255,255,255,.07); }
    .sh-shot figcaption { padding: 1rem 1.1rem 1.1rem; }
    .sh-shot-kicker { font-size: .72rem; letter-spacing: .08em; font-weight: 700; color: var(--sh-pink-soft); text-transform: uppercase; }
    .sh-shot-title { font-size: 1.02rem; font-weight: 700; color: #fff; margin: .25rem 0 .5rem; }
    .sh-shot-points { margin: 0; padding: 0; list-style: none; display: flex; flex-wrap: wrap; gap: .35rem .9rem; }
    .sh-shot-points li { font-size: .82rem; color: #a9b4c8; }
    .sh-shot-points li i { color: var(--sh-pink); margin-inline-end: .25rem; }

    /* Cards */
    .invariant-card { border-left: 3px solid var(--sh-pink) !important; transition: transform .2s ease, box-shadow .2s ease; }
    [dir="rtl"] .invariant-card { border-left: 0 !important; border-right: 3px solid var(--sh-pink) !important; }
    .invariant-card:hover { transform: translateY(-3px); box-shadow: 0 10px 30px rgba(255, 77, 141, 0.1); }
    .pillar-card { transition: transform .2s ease, border-color .2s ease; }
    .pillar-card:hover { transform: translateY(-3px); border-color: rgba(255, 77, 141, 0.4) !important; }
    .sh-check-list li { display: flex; gap: .6rem; margin-bottom: .6rem; font-size: .9rem; color: #cbd5e1; }
    .sh-check-list li i { color: var(--sh-pink); flex-shrink: 0; margin-top: .1rem; }
    .sh-format {
      display: inline-flex; align-items: center; gap: .4rem;
      padding: .45rem .9rem; border-radius: 999px; font-size: .88rem; font-weight: 600;
      background: rgba(139,92,246,.14); border: 1px solid rgba(139,92,246,.4); color: #e4dcff;
    }
    .sh-format i { color: var(--sh-yellow); }

    /* Comparison */
    .peer-table { font-size: .9rem; border-collapse: separate; border-spacing: 0; }
    .peer-table th, .peer-table td { padding: .8rem .85rem; border-bottom: 1px solid rgba(255,255,255,.07); vertical-align: middle; }
    .peer-table td { text-align: center; min-width: 120px; }
    .peer-table thead th { background: rgba(17, 24, 39, .95); color: #94a3b8; font-weight: 600; text-align: center; }
    .peer-table thead th:first-child { text-align: start; }
    .peer-table th.sh-col, .peer-table td.sh-col { background: rgba(255, 77, 141, .07); border-left: 1px solid rgba(255,77,141,.25); border-right: 1px solid rgba(255,77,141,.25); }
    .peer-table thead th.sh-col { color: var(--sh-pink-soft); border-top: 2px solid var(--sh-pink); }
    .peer-table tbody th { min-width: 220px; font-weight: 600; }
    .peer-table td i { font-size: 1.15rem; }
    .peer-y { color: #34d399; }
    .peer-p { color: var(--sh-yellow); }
    .peer-n { color: #f87171; }
    .peer-legend { display: flex; flex-wrap: wrap; justify-content: center; gap: .4rem 1.2rem; font-size: .82rem; color: #a9b4c8; }

    /* Pricing */
    .sh-plan { display: flex; flex-direction: column; border: 1px solid rgba(255,255,255,.1) !important; }
    .sh-plan-free { border: 2px solid var(--sh-yellow) !important; box-shadow: 0 0 40px rgba(255, 209, 92, .14); }
    .sh-plan-price { font-size: 2.6rem; font-weight: 800; line-height: 1.1; color: var(--sh-yellow); }
    .sh-plan-price-sm { font-size: 1.15rem; font-weight: 600; color: #e2e8f0; line-height: 1.4; min-height: 2.6rem; display: flex; align-items: center; }
    .sh-plan-opt { background: rgba(255,255,255,.08); color: #cbd5e1; font-size: .72rem; font-weight: 600; }
    .sh-quota {
      display: flex; align-items: center; gap: .9rem;
      padding: .9rem 1.1rem; border-radius: 14px;
      background: rgba(255, 209, 92, .1); border: 1px solid rgba(255, 209, 92, .38);
    }
    .sh-quota-num { font-size: 2.2rem; font-weight: 800; line-height: 1; color: var(--sh-yellow); flex-shrink: 0; }
    .sh-quota-label { font-weight: 700; color: #fff; line-height: 1.3; }
    .sh-quota-pro { background: rgba(139, 92, 246, .12); border-color: rgba(139, 92, 246, .4); }
    .sh-quota-pro .sh-quota-num { color: #c4b5fd; }

    .sh-deep-h { font-size: .88rem; letter-spacing: .04em; line-height: 1.35; }

    /* On-device AI */
    .sh-ai-size { font-size: .78rem; font-weight: 700; color: var(--sh-yellow); white-space: nowrap; }

    /* FAQ */
    .accordion-button:not(.collapsed) { background: rgba(255, 77, 141, 0.08); color: var(--sh-pink-soft); box-shadow: none; }
    .accordion-button:focus { box-shadow: 0 0 0 0.2rem rgba(255, 77, 141, 0.25); }
    .accordion-button::after { filter: invert(1) grayscale(100%) brightness(200%); }
    [dir="rtl"] .accordion-button::after { margin-left: 0; margin-right: auto; }

    @media (prefers-reduced-motion: reduce) {
      .invariant-card, .pillar-card { transition: none; }
    }
  </style>
"""


def hreflang_block(code):
    rows = ['  <link rel="canonical" href="%s">' % abs_url(code),
            '  <meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">',
            '  <link rel="alternate" hreflang="x-default" href="%s">' % abs_url("en")]
    for c, _label, _d, hl, _og in built_langs():
        rows.append('  <link rel="alternate" hreflang="%s" href="%s">' % (hl, abs_url(c)))
    return "\n".join(rows)


def schema(code, t, lst, title, desc):
    graph = [
        {"@type": "Organization", "@id": SITE + "/#organization",
         "name": "Dhinovatech", "url": SITE + "/"},
        {"@type": "SoftwareApplication",
         "@id": SITE + "/showtell/#software",
         "name": "Showtell",
         "alternateName": lst["title"],
         "operatingSystem": "Windows 10 version 22H2 (build 19045) and later, Windows 11",
         "applicationCategory": "MultimediaApplication",
         "applicationSubCategory": "Screen recorder and tutorial video maker",
         "description": desc,
         "abstract": lst["description"][0],
         "url": abs_url(code),
         "inLanguage": [hl for _c, _l, _d, hl, _og in built_langs()],
         "image": SITE + ICON,
         "downloadUrl": STORE,
         "installUrl": STORE,
         "featureList": lst["features"],
         "isAccessibleForFree": True,
         "processorRequirements": "x64 or ARM64",
         "memoryRequirements": "8 GB RAM (16 GB recommended for the optional AI tools)",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock", "url": STORE},
         "screenshot": [SITE + shot_url(code, s) for s in [HERO] + SHOTS],
         "publisher": {"@id": SITE + "/#organization"},
         "author": {"@id": SITE + "/#organization"}},
        {"@type": "WebPage", "@id": abs_url(code) + "#webpage", "url": abs_url(code),
         "name": title, "description": desc, "inLanguage": BY_CODE[code][3],
         "dateModified": MODIFIED, "about": {"@id": SITE + "/showtell/#software"},
         "mainEntity": {"@id": SITE + "/showtell/#software"},
         "primaryImageOfPage": SITE + shot_url(code, HERO)},
        {"@type": "HowTo", "@id": abs_url(code) + "#howto",
         "name": t["steps_h"], "inLanguage": BY_CODE[code][3],
         "tool": [{"@type": "HowToTool", "name": "Showtell"}],
         "step": [{"@type": "HowToStep", "position": n, "name": s["t"], "text": s["d"],
                   "url": abs_url(code) + "#how-it-works"}
                  for n, s in enumerate(t["steps"], 1)]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Apps", "item": SITE + "/apps/"},
            {"@type": "ListItem", "position": 3, "name": "Showtell", "item": abs_url("en")},
        ]},
        {"@type": "FAQPage", "@id": abs_url(code) + "#faq",
         "inLanguage": BY_CODE[code][3],
         "mainEntity": [{"@type": "Question", "name": f["q"],
                         "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                        for f in t["faqs"]]},
    ]
    if code != "en":
        graph[4]["itemListElement"].append(
            {"@type": "ListItem", "position": 4,
             "name": "Showtell (%s)" % code, "item": abs_url(code)})
    return json.dumps({"@context": "https://schema.org", "@graph": graph},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# ---------------------------------------------------------------- sections

def eyebrow(icon, text):
    return ('<span class="badge bg-primary-subtle text-primary border border-primary-subtle '
            'rounded-pill px-3 py-2 fw-semibold mb-2"><i class="bi %s me-1" aria-hidden="true">'
            '</i> %s</span>' % (icon, E(text)))


def section_head(icon, eb, h, sub):
    return """      <div class="text-center mx-auto mb-5 sh-narrow">
        %s
        <h2 class="display-5 fw-bold text-white">%s</h2>
        %s
      </div>""" % (eyebrow(icon, eb), E(h),
                   '<p class="text-secondary fs-5 mb-0">%s</p>' % E(sub) if sub else "")


def store_button(t):
    return """<a href="%s" target="_blank" rel="noopener" class="btn btn-store btn-store-ms shadow-lg">
              <i class="bi bi-microsoft" aria-hidden="true"></i>
              <span class="btn-store-copy">
                <span class="btn-store-pre">%s</span>
                <span class="btn-store-name">Microsoft Store</span>
              </span>
            </a>""" % (E(STORE_UTM), E(t["store_pre"]))


def store_kind(lst):
    """The descriptor of the localized title ("Tutorial Video Maker & Screen Recorder").

    Each language's title was written from that market's measured Store
    searches, so the hero shows it rather than a second, invented one.
    """
    title = lst["title"]
    for sep in (": ", " : ", " - ", " – "):
        if title.startswith("Showtell" + sep):
            return title[len("Showtell" + sep):]
    return lst["kind"]


def check_items(rows, indent="              "):
    return "\n".join(
        '%s<li><i class="bi bi-check2-circle" aria-hidden="true"></i><span>%s</span></li>'
        % (indent, E(r)) for r in rows)


def render_price(lst, centred=False):
    return ('<p class="sh-price mt-3 mb-0%s"><a class="sh-price-tag" href="#pricing">'
            '<i class="bi bi-unlock-fill me-1" aria-hidden="true"></i>%s</a>'
            '<span>%s</span></p>'
            % (" justify-content-center" if centred else "",
               E(lst["free"]), E(lst["free_sub"])))


def cta_strip(t, lst):
    """The store button again, where a reader who is convinced looks for it."""
    return """      <div class="sh-cta-strip d-flex flex-column flex-md-row align-items-center justify-content-center gap-3 mt-5">
        %s
        %s
      </div>
""" % (store_button(t), render_price(lst).replace(" mt-3", ""))


def render_hero(code, t, lst):
    badges = "\n".join(
        '            <span class="badge bg-dark border border-secondary text-white-50 px-3 py-2 rounded-pill">'
        '<i class="bi %s me-1" aria-hidden="true"></i> %s</span>' % (i, E(b))
        for i, b in zip(CHIP_ICONS, lst["chips"]))
    return """  <section class="hero-section position-relative overflow-hidden">
    <div class="container">
      <div class="row align-items-center gy-5">
        <div class="col-lg-6">
          <div class="d-flex align-items-center gap-3 mb-4">
            <span class="sh-hero-icon">
              <img src="%(icon)s" alt="" decoding="async" width="256" height="256">
            </span>
            <span>
              <span class="d-block sh-hero-kind">%(kind)s</span>
              <span class="d-block small text-secondary">
                <i class="bi bi-microsoft me-1" aria-hidden="true"></i>Microsoft Store &middot; Windows 10 &amp; 11
              </span>
            </span>
          </div>

          <h1 class="hero-title mb-3"><span class="d-block">Showtell</span> <span class="d-block sh-hero-tagline">%(h1)s</span></h1>
          <p class="lead text-secondary mb-4 pe-lg-4 fs-5">%(lead)s</p>

          <div class="d-flex flex-wrap gap-3 align-items-center">
            %(store)s
            <a href="#screenshots" class="btn btn-dhin-outline btn-lg rounded-pill px-4">
              <i class="bi bi-images me-2" aria-hidden="true"></i> %(cta_see)s
            </a>
          </div>
          %(price)s

          <div class="sh-badge-row pt-4 mt-2">
%(badges)s
          </div>
        </div>

        <div class="col-lg-6">
          <div class="position-relative">
            <div class="position-absolute top-50 start-50 translate-middle w-100 h-100 rounded-circle bg-primary opacity-25 blur-3xl glow-aura-violet" aria-hidden="true"></div>
            <div class="sh-window position-relative">
              <img src="%(hero)s" alt="%(hero_alt)s" decoding="async" fetchpriority="high" width="%(w)d" height="%(h)d">
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
""" % dict(icon=ICON_WEBP, kind=E(store_kind(lst)), h1=E(lst["headline"]), lead=E(lst["short"]),
           store=store_button(t), cta_see=E(t["shots"]), price=render_price(lst),
           badges=badges, hero=shot_url(code, HERO), hero_alt=E(lst["captions"][0]),
           w=SHOT_W, h=SHOT_H)


def render_glance(t, lst):
    """One definition sentence and the key facts, as a description list.

    Written to be quoted: search snippets and AI answers lift a page's own
    plain statement of what a thing is, what it costs and what it needs far
    more readily than they assemble one from marketing copy. The definition is
    the store description's opening paragraph, already keyword-tuned per market.
    """
    facts = "\n".join(
        '            <div class="sh-fact"><dt>%s</dt><dd>%s</dd></div>' % (E(k), E(v))
        for k, v in t["glance"])
    return """  <!-- At a glance -->
  <section class="py-5 border-top border-secondary-subtle" id="at-a-glance">
    <div class="container py-3">
      <div class="row justify-content-center">
        <div class="col-lg-10">
          <h2 class="h3 text-white fw-bold mb-3"><i class="bi bi-info-circle text-primary me-2" aria-hidden="true"></i>%s</h2>
          <p class="sh-glance-def mb-4">%s</p>
          <dl class="sh-facts card card-glass border border-secondary-subtle overflow-hidden">
%s
          </dl>
        </div>
      </div>
    </div>
  </section>
""" % (E(t["glance_h"]), E(lst["description"][0]), facts)


def render_overview(lst):
    """Store slide 2 as real text: everything in one app."""
    ov = lst["overview"]
    tiles = []
    for icon, (name, what) in zip(TILE_ICONS, ov["tiles"]):
        tiles.append("""        <div class="col-xl-3 col-md-6">
          <div class="card card-glass h-100 p-4 pillar-card border border-secondary-subtle">
            <div class="d-flex align-items-center gap-3 mb-2">
              <span class="sh-icon-box sh-icon-box-sm"><i class="bi %s" aria-hidden="true"></i></span>
              <h3 class="h6 text-white fw-bold mb-0">%s</h3>
            </div>
            <p class="text-secondary small mb-0">%s</p>
          </div>
        </div>""" % (icon, E(name), E(what)))
    return """  <!-- Overview -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="overview">
    <div class="container py-4">
%s
      <div class="row g-4 justify-content-center">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-stars", ov["eyebrow"], ov["title"], lst["description"][1]),
       "\n".join(tiles))


def render_gallery(code, t, lst):
    cards = []
    for i, (slug, icon) in enumerate(zip(SHOTS, SHOT_ICONS)):
        shot = lst["shots"][i]
        cap = lst["captions"][i + 2]
        points = "".join('<li><i class="bi bi-check2" aria-hidden="true"></i>%s</li>' % E(p)
                         for p in shot["points"])
        cards.append("""        <div class="col-md-6">
          <figure class="card card-glass sh-shot h-100">
            <img src="%s" alt="%s" loading="lazy" decoding="async" width="%d" height="%d">
            <figcaption>
              <div class="sh-shot-kicker"><i class="bi %s me-1" aria-hidden="true"></i>%s</div>
              <h3 class="sh-shot-title">%s</h3>
              <ul class="sh-shot-points">%s</ul>
            </figcaption>
          </figure>
        </div>""" % (shot_url(code, slug), E(cap), SHOT_W, SHOT_H, icon, E(shot["kicker"]),
                     E(shot["title"]), points))
    return """  <!-- Screenshots -->
  <section class="py-5" id="screenshots">
    <div class="container py-4">
%s
      <div class="row g-4">
%s
      </div>
%s    </div>
  </section>
""" % (section_head("bi-images", t["shots"], t["shots_h"], lst["captions"][1]),
       "\n".join(cards), cta_strip(t, lst))


def render_pricing(t, lst):
    """Every feature free; Pro only removes the corner label and end card.

    No price: the Store sets it per market and the app shows the live one.
    """
    return """  <!-- Pricing -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="pricing">
    <div class="container py-4">
%s
      <div class="row justify-content-center g-4">
        <div class="col-md-6 col-lg-5">
          <div class="card card-glass h-100 p-4 p-lg-5 sh-plan sh-plan-free">
            <h3 class="h5 text-white fw-bold mb-1">%s</h3>
            <p class="sh-plan-price mb-3">%s</p>
            <div class="sh-quota mb-4">
              <span class="sh-quota-num"><i class="bi bi-infinity" aria-hidden="true"></i></span>
              <span class="sh-quota-label">%s</span>
            </div>
            <ul class="list-unstyled sh-check-list mb-4">
%s
            </ul>
            <div class="mt-auto">%s</div>
          </div>
        </div>
        <div class="col-md-6 col-lg-5">
          <div class="card card-glass h-100 p-4 p-lg-5 sh-plan">
            <h3 class="h5 text-white fw-bold mb-1">%s <span class="badge rounded-pill sh-plan-opt align-middle ms-1">%s</span></h3>
            <p class="sh-plan-price sh-plan-price-sm mb-3">%s</p>
            <div class="sh-quota sh-quota-pro mb-4">
              <span class="sh-quota-num"><i class="bi bi-patch-check" aria-hidden="true"></i></span>
              <span class="sh-quota-label">%s</span>
            </div>
            <ul class="list-unstyled sh-check-list mb-0">
%s
            </ul>
          </div>
        </div>
      </div>
      <p class="text-secondary small text-center mx-auto mt-4 mb-0 sh-narrow">%s</p>
    </div>
  </section>
""" % (section_head("bi-unlock-fill", lst["free"], t["price_h"], t["price_sub"]),
       E(t["free_title"]), E(t["free_price"]), E(t["quota_label"]),
       check_items(t["free_items"]), store_button(t),
       E(t["pro_title"]), E(t["pro_badge"]), E(t["pro_price"]), E(t["pro_label"]),
       check_items(t["pro_items"]), E(t["price_fine"]))


def render_steps(t, lst):
    steps = []
    for n, (icon, s) in enumerate(zip(STEP_ICONS, t["steps"]), 1):
        steps.append("""        <div class="col-md-4">
          <div class="card card-glass h-100 p-4">
            <div class="d-flex align-items-center gap-3 mb-3">
              <div class="sh-step">%d</div>
              <i class="bi %s fs-4 text-primary" aria-hidden="true"></i>
            </div>
            <h3 class="h6 text-white fw-bold mb-2">%s</h3>
            <p class="text-secondary small mb-0">%s</p>
          </div>
        </div>""" % (n, icon, E(s["t"]), E(s["d"])))
    return """  <!-- How it works -->
  <section class="py-5" id="how-it-works">
    <div class="container py-4">
%s
      <div class="row g-4">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-signpost-split", t["steps_eb"], t["steps_h"], t["steps_sub"]),
       "\n".join(steps))


def render_deep(t, lst):
    """The listing's own feature sections, each heading over its bullets."""
    cards = []
    for n, icon in DEEP:
        head, bullets = split_section(lst["description"][n])
        cards.append("""        <div class="col-lg-6">
          <div class="card card-glass h-100 p-4 invariant-card">
            <div class="d-flex align-items-center gap-3 mb-3">
              <span class="sh-icon-box sh-icon-box-sm"><i class="bi %s" aria-hidden="true"></i></span>
              <h3 class="sh-deep-h text-white fw-bold mb-0">%s</h3>
            </div>
            <ul class="list-unstyled sh-check-list mb-0">
%s
            </ul>
          </div>
        </div>""" % (icon, E(head), check_items(bullets)))
    return """  <!-- What it does -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="features">
    <div class="container py-4">
%s
      <div class="row g-4">
%s
      </div>
%s    </div>
  </section>
""" % (section_head("bi-camera-reels", t["deep_eb"], t["deep_h"], t["deep_sub"]),
       "\n".join(cards), cta_strip(t, lst))


def render_compare(t):
    labels = {"y": t["cmp_yes"], "p": t["cmp_part"], "n": t["cmp_no"]}
    head = "\n".join([
        '                <th scope="col">%s</th>' % E(t["cmp_feature"]),
        '                <th scope="col" class="sh-col">%s</th>' % E(t["cmp_us"]),
        '                <th scope="col">%s</th>' % E(t["cmp_them1"]),
        '                <th scope="col">%s</th>' % E(t["cmp_them2"]),
    ])
    rows = []
    for marks, label in zip(CMP_MARKS, t["cmp_rows"]):
        cells = ['                  <th scope="row" class="text-white">%s</th>' % E(label)]
        for i, m in enumerate(marks):
            cells.append('                  <td%s><i class="bi %s" role="img" aria-label="%s" title="%s"></i></td>'
                         % (' class="sh-col"' if i == 0 else "", MARK_ICON[m],
                            E(labels[m]), E(labels[m])))
        rows.append("                <tr>\n%s\n                </tr>" % "\n".join(cells))
    legend = "".join('<span><i class="bi %s me-1" aria-hidden="true"></i>%s</span>'
                     % (MARK_ICON[m], E(labels[m])) for m in "ypn")
    return """  <!-- Compare -->
  <section class="py-5" id="compare">
    <div class="container py-4">
%s
      <div class="card card-glass p-2 p-md-3 border border-secondary-subtle shadow-lg">
        <div class="table-responsive">
          <table class="table table-dark table-borderless mb-0 peer-table">
            <thead>
              <tr class="border-bottom border-secondary">
%s
              </tr>
            </thead>
            <tbody>
%s
            </tbody>
          </table>
        </div>
      </div>
      <div class="peer-legend mt-3">%s</div>
    </div>
  </section>
""" % (section_head("bi-bar-chart-steps", t["cmp_eb"], t["cmp_h"], t["cmp_sub"]),
       head, "\n".join(rows), legend)


def render_ai(t, lst):
    """The optional on-device models: what each adds, its size, and the rules."""
    cards = []
    for icon, (name, size, what) in zip(AI_ICONS, t["ai_rows"]):
        cards.append("""        <div class="col-lg-4">
          <div class="card card-glass h-100 p-4 pillar-card border border-secondary-subtle">
            <div class="d-flex align-items-center gap-3 mb-2">
              <span class="sh-icon-box sh-icon-box-sm"><i class="bi %s" aria-hidden="true"></i></span>
              <div>
                <h3 class="h6 text-white fw-bold mb-0">%s</h3>
                <span class="sh-ai-size">%s</span>
              </div>
            </div>
            <p class="text-secondary small mb-0">%s</p>
          </div>
        </div>""" % (icon, E(name), E(size), E(what)))
    return """  <!-- On-device AI -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="offline-ai">
    <div class="container py-4">
%s
      <div class="row g-4">
%s
      </div>
      <div class="card card-glass p-4 mt-4 border border-primary border-opacity-25">
        <ul class="list-unstyled sh-check-list mb-0">
%s
        </ul>
      </div>
      <p class="extra-small text-secondary text-center mt-3 mb-0">%s</p>
    </div>
  </section>
""" % (section_head("bi-cpu", t["ai_eb"], t["ai_h"], t["ai_sub"]), "\n".join(cards),
       check_items(t["ai_items"], "          "), E(lst["description"][10]))


def render_uses(t):
    cards = []
    for icon, c in zip(USE_ICONS, t["use_cards"]):
        cards.append("""        <div class="col-lg-4 col-md-6">
          <div class="card card-glass h-100 p-4 pillar-card border border-secondary-subtle">
            <span class="sh-icon-box mb-3"><i class="bi %s" aria-hidden="true"></i></span>
            <h3 class="h6 text-white fw-bold mb-2">%s</h3>
            <p class="text-secondary small mb-0">%s</p>
          </div>
        </div>""" % (icon, E(c["t"]), E(c["d"])))
    return """  <!-- Who it is for -->
  <section class="py-5" id="use-cases">
    <div class="container py-4">
%s
      <div class="row g-4">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-people", t["use_eb"], t["use_h"], ""), "\n".join(cards))


def render_privacy(code, t):
    half = (len(t["priv_items"]) + 1) // 2
    cols = []
    for chunk in (t["priv_items"][:half], t["priv_items"][half:]):
        cols.append("""          <div class="col-md-6">
            <ul class="list-unstyled sh-check-list mb-0">
%s
            </ul>
          </div>""" % check_items(chunk))
    return """  <!-- Private by design -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="privacy">
    <div class="container py-4">
%s
      <div class="card card-glass p-4 p-md-5 invariant-card">
        <div class="row g-3 mb-3">
%s
        </div>
        <a class="small" href="%s"><i class="bi bi-shield-check me-1" aria-hidden="true"></i>%s</a>
      </div>
    </div>
  </section>
""" % (section_head("bi-shield-lock", t["priv_eb"], t["priv_h"], t["priv_sub"]),
       "\n".join(cols), PRIVACY, E(privacy_label(code)))


def render_export(t, lst):
    chips = "\n".join('          <span class="sh-format"><i class="bi bi-file-earmark-play" aria-hidden="true"></i>%s</span>'
                      % E(f) for f in FORMATS)
    return """  <!-- Export formats -->
  <section class="py-5" id="export">
    <div class="container py-4">
%s
      <div class="d-flex flex-wrap justify-content-center gap-2 mx-auto mb-5" style="max-width: 900px;">
%s
      </div>
      <div class="card card-glass p-4 border border-primary border-opacity-25 mx-auto" style="max-width: 900px;">
        <div class="d-flex gap-3 align-items-start">
          <img src="/assets/images/steptell-icon.webp" alt="" width="52" height="52" loading="lazy" decoding="async" style="border-radius: 12px; flex-shrink: 0;">
          <div>
            <h3 class="h6 text-white fw-bold mb-2">%s</h3>
            <p class="text-secondary small mb-2">%s</p>
            <a class="small fw-semibold" href="%s">%s <i class="bi bi-arrow-right-short" aria-hidden="true"></i></a>
          </div>
        </div>
      </div>
    </div>
  </section>
""" % (section_head("bi-box-arrow-up-right", t["exp_eb"], t["exp_h"], t["exp_sub"]), chips,
       E(t["sib_h"]), E(t["sib_p"]), STEPTELL, E(t["sib_link"]))


def render_features(t, lst):
    feats = lst["features"]
    half = (len(feats) + 1) // 2
    cols = []
    for chunk in (feats[:half], feats[half:]):
        cols.append("""          <div class="col-md-6">
            <ul class="list-unstyled sh-check-list mb-0">
%s
            </ul>
          </div>""" % check_items(chunk))
    return """  <!-- Every feature -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="all-features">
    <div class="container py-4">
      <div class="card card-glass p-4 p-md-5 border border-primary border-opacity-25">
        <h2 class="h4 text-white fw-bold mb-4"><i class="bi bi-list-check text-primary me-2" aria-hidden="true"></i>%s</h2>
        <div class="row g-3">
%s
        </div>
        <p class="extra-small text-secondary mt-4 mb-0">%s %s</p>
      </div>
    </div>
  </section>
""" % (E(t["feat_h"]), "\n".join(cols), E(lst["description"][11]), E(lst["description"][12]))


def render_faq(t):
    items = []
    for i, f in enumerate(t["faqs"], 1):
        first = i == 1
        items.append("""            <div class="accordion-item bg-transparent border-bottom border-secondary">
              <h3 class="accordion-header" id="faq%dHeading">
                <button class="accordion-button%s bg-transparent text-white fw-semibold py-4" type="button" data-bs-toggle="collapse" data-bs-target="#faq%d" aria-expanded="%s" aria-controls="faq%d">
                  %s
                </button>
              </h3>
              <div id="faq%d" class="accordion-collapse collapse%s" aria-labelledby="faq%dHeading" data-bs-parent="#showtellFaqAccordion">
                <div class="accordion-body text-secondary small pb-4">
                  %s
                </div>
              </div>
            </div>""" % (i, "" if first else " collapsed", i, "true" if first else "false", i,
                         E(f["q"]), i, " show" if first else "", i, E(f["a"])))
    return """  <!-- FAQ -->
  <section class="py-5" id="faq">
    <div class="container py-4">
%s
      <div class="row justify-content-center">
        <div class="col-lg-9">
          <div class="accordion accordion-flush" id="showtellFaqAccordion">
%s
          </div>
        </div>
      </div>
    </div>
  </section>
""" % (section_head("bi-question-circle", t["faq_eb"], t["faq_h"], ""), "\n".join(items))


def render_final(t, lst):
    return """  <!-- Final CTA -->
  <section class="py-5">
    <div class="container py-4">
      <div class="card card-glass p-5 text-center border-0 position-relative overflow-hidden" style="background: linear-gradient(135deg, rgba(139,92,246,0.22) 0%%, rgba(255,77,141,0.10) 100%%);">
        <div class="sh-narrow mx-auto position-relative" style="z-index: 2;">
          <div class="mx-auto mb-3" style="width: 90px; height: 90px;">
            <img src="%s" alt="Showtell Icon" class="w-100 h-100 object-fit-contain" loading="lazy" decoding="async" width="256" height="256">
          </div>
          <h2 class="display-6 fw-bold text-white mb-3">%s</h2>
          <p class="text-secondary fs-5 mb-4">%s</p>
          <div class="d-flex justify-content-center">
            %s
          </div>
          %s
          <p class="small mt-4 mb-0"><a href="mailto:support@dhinovatech.com"><i class="bi bi-envelope me-1" aria-hidden="true"></i>support@dhinovatech.com</a></p>
        </div>
      </div>
    </div>
  </section>
""" % (ICON_WEBP, E(lst["headline"]), E(lst["captions"][1]),
       store_button(t), render_price(lst, True))


def build(code):
    t = dict(S["en"])
    t.update(S.get(code, {}))
    lst = LISTING[code]
    _c, _label, direction, hl, og = BY_CODE[code]
    title = t["seo_title"]
    desc = lst["short"]

    og_alts = "\n".join('  <meta property="og:locale:alternate" content="%s">' % o
                        for c2, _l, _d, _h, o in built_langs() if c2 != code)

    body = "\n".join([
        render_hero(code, t, lst),
        # What it is and what it costs, stated plainly; then everything it
        # does; then what it looks like and that it is free; then how, in
        # depth, against the alternatives, the AI, for whom, privacy, output.
        render_glance(t, lst),
        render_overview(lst),
        render_gallery(code, t, lst),
        render_pricing(t, lst),
        render_steps(t, lst),
        render_deep(t, lst),
        render_compare(t),
        render_ai(t, lst),
        render_uses(t),
        render_privacy(code, t),
        render_export(t, lst),
        render_features(t, lst),
        render_faq(t),
        render_final(t, lst),
    ])

    return """<!DOCTYPE html>
<html lang="{hl}" dir="{dir}" data-bs-theme="dark">
<head>
{analytics_block}
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">

  <!-- Bootstrap 5.3 CDN & Icons -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH" crossorigin="anonymous">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">

  <!-- Custom CSS -->
  <link rel="stylesheet" href="/assets/css/custom.css">
  <link rel="icon" type="image/x-icon" href="/favicon.ico">
  <link rel="icon" type="image/png" href="/favicon.png">
  <link rel="apple-touch-icon" href="/favicon.png">

{page_css}
  <!-- BEGIN SEO block (canonical/hreflang/social/schema) -->
{hreflang}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Dhinovatech">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{site}{ogimg}">
  <meta property="og:image:width" content="{ogw}">
  <meta property="og:image:height" content="{ogh}">
  <meta property="og:image:alt" content="{ogalt}">
  <meta property="og:locale" content="{og}">
{og_alts}
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{site}{ogimg}">
  <meta name="twitter:image:alt" content="{ogalt}">
  <script type="application/ld+json">
{schema}
  </script>
  <!-- END SEO block -->
  <!-- BEGIN resource hints -->
  <link rel="preload" as="image" href="{hero_shot}" fetchpriority="high">
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="dns-prefetch" href="https://cdn.jsdelivr.net">
  <link rel="preconnect" href="https://www.googletagmanager.com">
  <link rel="dns-prefetch" href="https://www.googletagmanager.com">
  <link rel="manifest" href="/site.webmanifest">
  <meta name="theme-color" content="#080c14">
  <meta name="color-scheme" content="dark light">
  <!-- END resource hints -->
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
<!-- Navigation Bar (independent Showtell tree) -->
{navbar}
<main id="main">

{body}
</main>
{footer}
  <!-- Bootstrap 5.3 JS Bundle -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>
  <script src="/assets/js/nav.js"></script>

  <!-- BEGIN generated UX block -->
  <div class="install-bar" role="complementary" aria-label="Showtell">
    <img src="{icon}" alt="" width="42" height="42" loading="lazy" decoding="async">
    <div class="install-bar-text">
      <div class="install-bar-title">Showtell</div>
      <div class="install-bar-sub"><i class="bi bi-microsoft" aria-hidden="true"></i> Microsoft Store</div>
    </div>
    <a href="{store}" target="_blank" rel="noopener" class="btn btn-primary btn-sm rounded-pill px-3">Install</a>
  </div>
  <button type="button" class="to-top" aria-label="Back to top" title="Back to top">
    <i class="bi bi-arrow-up" aria-hidden="true"></i>
  </button>
  <script src="/assets/js/ux.js"></script>
  <!-- END generated UX block -->
{consent_banner}
</body>
</html>
""".format(
        hl=hl, dir=direction, title=E(title), desc=E(desc),
        analytics_block=analytics_block(), page_css=PAGE_CSS,
        hreflang=hreflang_block(code), canonical=abs_url(code), site=SITE,
        ogimg=OGIMG, ogw=OGW, ogh=OGH, ogalt=E(OGALT), og=og, og_alts=og_alts,
        schema=schema(code, t, lst, title, desc), hero_shot=shot_url(code, HERO),
        navbar=navbar(code, t), body=body, footer=FOOTER, icon=ICON_WEBP,
        store=E(STORE_UTM), consent_banner=consent_banner_html(code))


def check(code, t, lst):
    """Fail loudly when the listing or strings no longer have the shape used above."""
    problems = []
    if len(lst["description"]) != 13:
        problems.append("description has %d paragraphs, expected 13" % len(lst["description"]))
    else:
        problems += ["description paragraph %d has no bullets" % n
                     for n, _i in DEEP if "\n" not in lst["description"][n]]
    for key, n in (("cmp_rows", len(CMP_MARKS)), ("steps", 3), ("use_cards", len(USE_ICONS)),
                   ("ai_rows", len(AI_ICONS))):
        if len(t[key]) != n:
            problems.append("%s has %d items, expected %d" % (key, len(t[key]), n))
    if len(lst["shots"]) != len(SHOTS) or len(lst["captions"]) != 10:
        problems.append("listing shots/captions do not match the eight gallery slides")
    if len(lst["overview"]["tiles"]) != len(TILE_ICONS):
        problems.append("slide 2 has %d tiles, expected %d" % (len(lst["overview"]["tiles"]), len(TILE_ICONS)))
    if problems:
        raise SystemExit("%s: %s" % (code, "; ".join(problems)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    base = os.path.join(ROOT, SECTION)
    for code, _label, _d, _hl, _og in built_langs():
        t = dict(S["en"])
        t.update(S.get(code, {}))
        check(code, t, LISTING[code])
        folder = base if code == "en" else os.path.join(base, code)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "index.html")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(build(code))
        missing = [k for k in S["en"] if k not in S.get(code, {}) and k not in SAME_IN_ALL]
        print("wrote %s%s" % (os.path.relpath(path, ROOT),
                              "  (English fallback: %d keys)" % len(missing) if code != "en" and missing else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
