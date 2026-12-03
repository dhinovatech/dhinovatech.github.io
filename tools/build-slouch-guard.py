#!/usr/bin/env python3
"""
Generate /slouch-guard/ - "SlouchGuard: Posture Reminder & Posture Corrector",
the free Microsoft Store (WinUI 3) app, in the app's 19 languages.

Built on the Datewise/KeepOne/Smart Photos template. The folder keeps its
hyphen because the URL was published before the app's name lost its space;
privacy.html in the same folder is hand-written and never touched here.

The copy comes from two files:

  * tools/slouch-guard-listing.json - the Store listing's translated text, the
    words on the slides, and the app's own setup, "How it works" and stretch
    strings, refreshed by tools/build-slouch-guard-shots.py.
  * tools/slouch-guard-strings.json - written for this page: title,
    description, at-a-glance facts, guides (one per search intent), the
    comparison, plan notes and FAQ.

Facts checked in the app repository on 2026-12-03 (v2.0): free core with no
time limit; one Durable add-on, SlouchGuard Pro, bought once; 14 days of Pro on
new installs; people who had the paid app keep Pro. The app's price changes to
free at 2026-12-09 00:00 UTC (EntitlementState.PaidEraEnds). Windows 10 1809+,
webcam. The only automatic network use is the Store licence check. No price on
the page: the Store sets it per market. A wellness tool: never claim that it
treats or prevents pain. No CPU or memory figures: none are measured.

Before v2.0 the app claimed 41 languages. The 23 folders it no longer ships
are redirect pages (RETIRED) so old links and bookmarks still arrive.

Run:  python tools/build-slouch-guard.py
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


S = _load("slouch-guard-strings.json")
LISTING = _load("slouch-guard-listing.json")
CONSENT_L = _load("consent-strings.json")

SECTION = "slouch-guard"
SITE = "https://www.dhinovatech.com"
STORE_ID = "9NJH1LC3PQ8N"
STORE = "https://apps.microsoft.com/detail/" + STORE_ID
STORE_UTM = STORE + "?ocid=dhinovatech_slouch-guard"

ICON = "/assets/images/slouch-guard-icon.png"
ICON_WEBP = "/assets/images/slouch-guard-icon.webp"
PRIVACY = "/slouch-guard/privacy.html"
# When the page's copy last changed in substance; the WebPage schema reports it.
MODIFIED = "2026-12-03"
OGIMG = "/assets/images/slouch-guard-og.png"
OGW, OGH = 1200, 630
OGALT = "SlouchGuard - free posture reminder and posture corrector for Windows, no video saved or sent"

# HERO is store slide 1; the others are slides 3-9, in the order of listing
# "shots" (and of listing "captions"[1:]).
HERO = "posture-reminder-app"
SHOTS = ["slouch-detection-webcam", "posture-alert-screen-glow", "lightweight-posture-app",
         "private-posture-corrector", "posture-calibration-setup", "posture-history-streaks",
         "desk-stretch-reminder"]
SHOT_W, SHOT_H = 1200, 675
SHOT_ICONS = ["bi-camera-video", "bi-bell", "bi-feather", "bi-lock", "bi-stopwatch",
              "bi-graph-up", "bi-person-arms-up"]
TILE_ICONS = ["bi-camera-video", "bi-person-bounding-box", "bi-bell", "bi-stopwatch",
              "bi-graph-up", "bi-person-arms-up", "bi-feather", "bi-lock"]
CHIP_ICONS = ["bi-person-check text-info", "bi-feather text-warning", "bi-camera-video-off text-success"]
GUIDE_ICONS = ["bi-person-workspace", "bi-person-bounding-box", "bi-display", "bi-bell",
               "bi-webcam", "bi-person-arms-up"]
GUIDE_IDS = ["stop-slouching", "forward-head-posture", "correct-sitting-posture",
             "sit-up-straight-reminder", "webcam-posture-check", "stretch-reminder"]
STRETCH_ICONS = ["bi-arrow-left-right", "bi-arrow-repeat", "bi-arrow-bar-left", "bi-arrows-expand-vertical",
                 "bi-arrow-clockwise", "bi-hand-index", "bi-arrows-expand", "bi-person-standing",
                 "bi-arrow-up", "bi-eye"]

# SlouchGuard, a timer, a brace or wearable - per t["cmp_rows"] row:
# y = yes, p = partly, n = no.
CMP_MARKS = ["ynp", "ynp", "yyn", "ypp", "ynp", "yyn"]
MARK_ICON = {"y": "bi-check-circle-fill peer-y", "p": "bi-dash-circle-fill peer-p",
             "n": "bi-x-circle-fill peer-n"}

# Folders of languages the app does not ship -> where each one sends the reader.
RETIRED = {"am": "en", "arz": "ar", "bho": "hi", "bn": "en", "fa": "en", "gu": "en",
           "ha": "en", "jv": "id", "kn": "en", "ml": "en", "mr": "en", "nan": "zh",
           "or": "en", "pa": "en", "pcm": "en", "ps": "en", "sw": "en", "te": "en",
           "tl": "en", "vi": "en", "wuu": "zh", "yo": "en", "yue": "zh"}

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

# (code, menu label, dir, hreflang, og locale) - the app's 19 languages.
# Portuguese is the Brazilian listing ("tela", "salvo").
LANGS = [
    ("en", "English", "ltr", "en", "en_US"),
    ("de", "Deutsch (German)", "ltr", "de", "de_DE"),
    ("fr", "Français (French)", "ltr", "fr", "fr_FR"),
    ("es", "Español (Spanish)", "ltr", "es", "es_ES"),
    ("it", "Italiano (Italian)", "ltr", "it", "it_IT"),
    ("pt", "Português (Brasil)", "ltr", "pt-BR", "pt_BR"),
    ("nl", "Nederlands (Dutch)", "ltr", "nl", "nl_NL"),
    ("pl", "Polski (Polish)", "ltr", "pl", "pl_PL"),
    ("ru", "Русский (Russian)", "ltr", "ru", "ru_RU"),
    ("tr", "Türkçe (Turkish)", "ltr", "tr", "tr_TR"),
    ("ja", "日本語 (Japanese)", "ltr", "ja", "ja_JP"),
    ("ko", "한국어 (Korean)", "ltr", "ko", "ko_KR"),
    ("zh", "简体中文 (Simplified Chinese)", "ltr", "zh-Hans", "zh_CN"),
    ("th", "ไทย (Thai)", "ltr", "th", "th_TH"),
    ("id", "Bahasa Indonesia (Indonesian)", "ltr", "id", "id_ID"),
    ("hi", "हिन्दी (Hindi)", "ltr", "hi", "hi_IN"),
    ("ta", "தமிழ் (Tamil)", "ltr", "ta", "ta_IN"),
    ("ur", "اردو (Urdu)", "rtl", "ur", "ur_PK"),
    ("ar", "العربية (Arabic)", "rtl", "ar", "ar_AR"),
]
BY_CODE = {row[0]: row for row in LANGS}

E = html.escape


def url_for(code):
    return "/%s/" % SECTION if code == "en" else "/%s/%s/" % (SECTION, code)


def abs_url(code):
    return SITE + url_for(code)


def shot_url(code, slug):
    rel = "assets/images/slouch-guard/%s/%s.webp" % (code, slug)
    if code != "en" and not os.path.exists(os.path.join(ROOT, rel)):
        rel = "assets/images/slouch-guard/en/%s.webp" % slug
    return "/" + rel


def built_langs():
    return [x for x in LANGS if x[0] in LISTING and x[0] in S]


def bullet(line):
    return line.lstrip("•·-– ").strip()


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
# Shared navigation - SlouchGuard owns its own language tree.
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

          <!-- Our Apps - SlouchGuard owns its own language tree; build-nav-apps.py
               adds Smart Photos, KeepOne, Steptell and Mortgage above it -->
          <li class="nav-item dropdown">
            <a class="nav-link nav-link-custom dropdown-toggle active" href="#" id="appsDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">
              Our Apps
            </a>
            <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg mt-2" aria-labelledby="appsDropdown">
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/slouch-guard/">
                  <span><img src="__ICON__" alt="SlouchGuard Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">SlouchGuard Posture Reminder</span>
                  <span class="badge bg-primary-subtle text-primary border border-primary-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View __N__ Languages">__N__ Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
                  __LANG_SUBMENU__
                </ul>
              </li>
              <li><a class="dropdown-item py-2" href="/nudge/"><img src="/assets/images/nudge-icon.webp" alt="Nudge Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: cover;" class="me-2" decoding="async" width="512" height="512">Nudge Offline Journal</a></li>
              <li><a class="dropdown-item py-2" href="/stow/"><img src="/assets/images/stow-icon.png" alt="Stow Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: cover;" class="me-2" decoding="async">Stow Photo &amp; File Organizer</a></li>
              <li><a class="dropdown-item py-2" href="/glowcompare-windows/"><i class="bi bi-microsoft text-primary me-2" aria-hidden="true"></i>GlowCompare for Windows</a></li>
              <li><a class="dropdown-item py-2" href="/glowcompare/"><i class="bi bi-google-play text-danger me-2" aria-hidden="true"></i>GlowCompare for Android</a></li>
              <li><hr class="dropdown-divider"></li>
              <li><a class="dropdown-item py-2" href="/notelock/"><i class="bi bi-shield-lock text-warning me-2" aria-hidden="true"></i>Notelock Secure Notes</a></li>
              <li><a class="dropdown-item py-2" href="/milk-monthly-expense-calendar/"><i class="bi bi-calendar2-check text-success me-2" aria-hidden="true"></i>Milk Monthly Expense Calendar</a></li>
              <li><a class="dropdown-item py-2" href="/mortgage-loan-emi-pro/"><i class="bi bi-calculator text-primary me-2" aria-hidden="true"></i>Mortgage EMI Pro</a></li>
              <li><a class="dropdown-item py-2" href="/aes-vault/"><i class="bi bi-safe2 text-danger me-2" aria-hidden="true"></i>AES Vault Encryption</a></li>
            </ul>
          </li>

          <li class="nav-item">
            <a class="nav-link nav-link-custom" href="/about.html">About Us</a>
          </li>
          <li class="nav-item">
            <a class="nav-link nav-link-custom" href="/contact.html">Contact Us</a>
          </li>

          <!-- Language Selector - SlouchGuard only -->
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
""".replace("__LANG_SUBMENU__", lang_items(code, "bi-globe")) \
   .replace("__LANG_SELECTOR__", lang_items(code, "bi-translate")) \
   .replace("__LANG_LABEL__", E(BY_CODE[code][1])) \
   .replace("__ICON__", ICON_WEBP) \
   .replace("__N__", str(len(built_langs()))) \
   .replace("__STORE__", E(STORE_UTM)) \
   .replace("__STORE_CTA__", E(t["cta_store"]))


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
            <li><a href="/about.html" class="footer-link">About Us</a></li>
            <li><a href="/contact.html" class="footer-link">Contact Us</a></li>
            <li><a href="/privacy.html" class="footer-link">Privacy Policy</a></li>
            <li><a href="/terms.html" class="footer-link">Terms of Service</a></li>
          </ul>
        </div>
        <div class="col-lg-3 col-6">
          <h4 class="h6 text-white fw-bold mb-3">Our Applications</h4>
          <ul class="list-unstyled small d-flex flex-column gap-2 mb-0">
            <li><a href="/smart-photos/" class="footer-link">Smart Photos</a></li>
            <li><a href="/KeepOne/" class="footer-link">KeepOne Duplicate Finder</a></li>
            <li><a href="/steptell/" class="footer-link">Steptell Steps Recorder</a></li>
            <li><a href="/slouch-guard/" class="footer-link text-primary fw-semibold">SlouchGuard Posture Reminder</a></li>
            <li><a href="/Sortwise/" class="footer-link">Sortwise File Organizer</a></li>
            <li><a href="/pubmaker/" class="footer-link">PubMaker Pub File Editor</a></li>
            <li><a href="/plantell/" class="footer-link">PlanTell MPP Viewer</a></li>
            <li><a href="/blockzen/" class="footer-link">Blockzen Block Puzzle</a></li>
            <li><a href="/crownwise/" class="footer-link">Crownwise Queens Puzzle</a></li>
            <li><a href="/nudge/" class="footer-link">Nudge Offline Journal &amp; AI</a></li>
            <li><a href="/stow/" class="footer-link">Stow Photo &amp; File Organizer</a></li>
            <li><a href="/glowcompare/" class="footer-link">GlowCompare</a></li>
            <li><a href="/glowcompare-windows/" class="footer-link">GlowCompare for Windows</a></li>
            <li><a href="/milk-monthly-expense-calendar/" class="footer-link">Milk Calendar</a></li>
            <li><a href="/notelock/" class="footer-link">Notelock</a></li>
            <li><a href="/mortgage-loan-emi-pro/" class="footer-link">Mortgage EMI Pro</a></li>
            <li><a href="/aes-vault/" class="footer-link">AES Vault</a></li>
          </ul>
        </div>
        <div class="col-lg-3">
          <h4 class="h6 text-white fw-bold mb-3">Support &amp; Legal</h4>
          <p class="small text-secondary mb-2"><i class="bi bi-envelope-fill me-2 text-primary" aria-hidden="true"></i>support@dhinovatech.com</p>
          <p class="small text-secondary mb-2"><i class="bi bi-globe me-2 text-primary" aria-hidden="true"></i>www.dhinovatech.com</p>
          <p class="small mb-0"><a href="/slouch-guard/privacy.html" class="footer-link"><i class="bi bi-shield-check me-2 text-primary" aria-hidden="true"></i>SlouchGuard Privacy Policy</a></p>
        </div>
      </div>
      <div class="pt-4 border-top border-secondary text-center text-secondary small">
        <p class="mb-0">&copy; 2026 Dhinovatech. All rights reserved.</p>
      </div>
    </div>
  </footer>
"""

# Same structure as the Steptell, KeepOne and Smart Photos pages, re-keyed to
# the blue, cyan and gold of the SlouchGuard store slides. The custom properties are declared site-wide in
# custom.css, so re-declaring them here re-keys the shared chrome for this
# section only. Blue stays reserved for the Microsoft Store buttons
# (.btn-primary and .btn-store-ms are not touched).
PAGE_CSS = """  <style>
    :root {
      --dhin-accent-blue: #67e8f9;
      --dhin-border-glow: rgba(103, 232, 249, 0.32);
      --dhin-shadow-glow: 0 0 25px rgba(103, 232, 249, 0.18);
      --dhin-gradient-primary: linear-gradient(135deg, #67e8f9 0%, #1458d8 100%);
      --sg-accent: #67e8f9;
      --sg-deep: #1458d8;
      --sg-amber: #ffd166;
      --sg-ink: #07203f;
    }
    :root, [data-bs-theme="dark"] {
      --bs-primary-rgb: 103, 232, 249;
      --bs-primary-bg-subtle: rgba(103, 232, 249, 0.12);
      --bs-primary-border-subtle: rgba(103, 232, 249, 0.32);
      --bs-primary-text-emphasis: #bfefff;
    }
    .text-gradient {
      background: linear-gradient(135deg, #e6fbff 0%, #67e8f9 55%, #ffd166 100%);
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .btn-dhin-primary { box-shadow: 0 4px 15px rgba(103, 232, 249, 0.24); }
    .btn-dhin-primary:hover { box-shadow: 0 8px 25px rgba(103, 232, 249, 0.38); }
    .btn-dhin-outline:hover { background: rgba(103, 232, 249, 0.1); }
    .hero-section {
      padding: 56px 0 64px;
      background: radial-gradient(circle at 22% 18%, rgba(20, 88, 216, 0.34) 0%, rgba(8, 12, 20, 0) 62%);
    }
    @media (max-width: 991.98px) { .hero-section { padding: 32px 0 48px; } }
    .hero-title { overflow-wrap: anywhere; }

    .glow-aura-blue { box-shadow: 0 0 45px rgba(20, 88, 216, 0.35); }
    .sg-icon-box {
      width: 52px; height: 52px; border-radius: 14px;
      display: flex; align-items: center; justify-content: center;
      font-size: 1.4rem; flex-shrink: 0;
      background: linear-gradient(135deg, rgba(103,232,249,0.16), rgba(255,209,102,0.12));
      color: var(--sg-accent); border: 1px solid rgba(103,232,249,0.3);
    }
    .sg-icon-box-sm { width: 38px; height: 38px; font-size: 1.1rem; border-radius: 10px; }
    .sg-badge-row { display: flex; flex-wrap: wrap; gap: .5rem; }
    .sg-step {
      width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-weight: 800; font-size: 1.1rem;
      background: rgba(103,232,249,0.16); color: var(--sg-accent);
      border: 1px solid rgba(103,232,249,0.4);
    }

    /* Hero */
    .sg-hero-icon { width: 60px; height: 60px; flex-shrink: 0; }
    .sg-hero-icon img { width: 100%; height: 100%; object-fit: contain; display: block; border-radius: 14px; }
    .sg-final-icon { width: 90px; height: 90px; }
    .sg-final-icon img { border-radius: 20px; }
    .sg-hero-kind { font-weight: 600; color: #e2e8f0; font-size: .95rem; line-height: 1.3; }
    .sg-hero-tagline {
      font-size: clamp(1.15rem, 1rem + 0.8vw, 1.6rem); font-weight: 500;
      line-height: 1.35; letter-spacing: 0; color: #bfefff; margin-top: .6rem;
    }
    .sg-cta-strip .sg-price { margin: 0; }
    .sg-price {
      display: flex; align-items: center; gap: .5rem; flex-wrap: wrap;
      font-size: .92rem; color: #cbd5e1;
    }
    .sg-price-tag {
      background: var(--sg-amber); color: var(--sg-ink);
      border-radius: 20px; padding: 3px 14px; font-size: .95rem; font-weight: 800;
      max-width: 100%; text-decoration: none;
      box-shadow: 0 0 18px rgba(255, 209, 102, .3);
    }
    .sg-price-tag:hover { color: var(--sg-ink); background: #ffe08f; }
    .sg-window {
      border-radius: 14px; overflow: hidden; background: #0b2a5c;
      border: 1px solid rgba(255,255,255,.12);
      box-shadow: 0 30px 70px -25px rgba(0,0,0,.9);
    }
    .sg-window img { display: block; width: 100%; height: auto; }

    .sg-narrow { max-width: 760px; }

    /* At a glance */
    .sg-glance-def { font-size: 1.1rem; color: #e2e8f0; line-height: 1.6; }
    .sg-facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0; margin: 0; }
    .sg-fact { padding: 1rem 1.1rem; border-top: 1px solid rgba(255,255,255,.08); }
    .sg-fact dt { font-size: .75rem; text-transform: uppercase; letter-spacing: .06em; color: var(--sg-accent); font-weight: 700; margin-bottom: .3rem; }
    .sg-fact dd { margin: 0; font-size: .92rem; color: #cbd5e1; }

    /* Screenshot gallery */
    .sg-shot { overflow: hidden; margin: 0; }
    .sg-shot img { display: block; width: 100%; height: auto; border-bottom: 1px solid rgba(255,255,255,.07); }
    .sg-shot figcaption { padding: 1rem 1.1rem 1.1rem; }
    .sg-shot-kicker { font-size: .72rem; letter-spacing: .08em; font-weight: 700; color: var(--sg-accent); text-transform: uppercase; }
    .sg-shot-title { font-size: 1.02rem; font-weight: 700; color: #fff; margin: .25rem 0 .6rem; }
    .sg-shot ul { margin: 0; padding: 0; list-style: none; }
    .sg-shot li { font-size: .86rem; color: #cbd5e1; display: flex; gap: .5rem; margin-bottom: .25rem; }
    .sg-shot li i { color: var(--sg-accent); flex-shrink: 0; }

    /* Cards */
    .invariant-card { border-left: 3px solid var(--sg-accent) !important; transition: transform .2s ease, box-shadow .2s ease; }
    [dir="rtl"] .invariant-card { border-left: 0 !important; border-right: 3px solid var(--sg-accent) !important; }
    .invariant-card:hover { transform: translateY(-3px); box-shadow: 0 10px 30px rgba(103, 232, 249, 0.1); }
    .pillar-card { transition: transform .2s ease, border-color .2s ease; }
    .pillar-card:hover { transform: translateY(-3px); border-color: rgba(103, 232, 249, 0.4) !important; }
    .sg-check-list li { display: flex; gap: .6rem; margin-bottom: .6rem; font-size: .9rem; color: #cbd5e1; }
    .sg-check-list li i { color: var(--sg-accent); flex-shrink: 0; margin-top: .1rem; }
    .sg-detail-head { font-size: .78rem; letter-spacing: .07em; font-weight: 700; color: var(--sg-amber); text-transform: uppercase; }
    .hero-section .lead { color: #cbd5e1 !important; font-weight: 400; }
    main .text-secondary { color: #aab4c5 !important; }
    .sg-example { color: #bfefff; }
    .sg-oneapp { background: rgba(255, 209, 102, .07); border: 1px solid rgba(255, 209, 102, .28) !important; }

    /* SlouchGuard vs by hand */
    .peer-table { font-size: .9rem; border-collapse: separate; border-spacing: 0; }
    .peer-table th, .peer-table td { padding: .8rem .85rem; border-bottom: 1px solid rgba(255,255,255,.07); vertical-align: top; min-width: 150px; }
    .peer-table thead th { background: rgba(17, 24, 39, .95); color: #94a3b8; font-weight: 600; }
    .peer-table th.sg-col, .peer-table td.sg-col { background: rgba(103, 232, 249, .07); border-left: 1px solid rgba(103,232,249,.25); border-right: 1px solid rgba(103,232,249,.25); }
    .peer-table thead th.sg-col { color: var(--sg-accent); border-top: 2px solid var(--sg-accent); }
    .peer-table tbody th { min-width: 170px; font-weight: 600; }
    .peer-cell { display: flex; gap: .45rem; align-items: flex-start; }
    .peer-cell i { flex-shrink: 0; margin-top: .15rem; }
    .peer-y { color: #34d399; }
    .peer-p { color: var(--sg-amber); }
    .peer-n { color: #f87171; }

    /* Pricing */
    .sg-plan { display: flex; flex-direction: column; border: 1px solid rgba(255,255,255,.1) !important; }
    .sg-plan-free { border: 2px solid var(--sg-accent) !important; box-shadow: 0 0 40px rgba(103, 232, 249, .14); }
    .sg-plan-price { font-size: 2.6rem; font-weight: 800; line-height: 1.1; color: var(--sg-accent); }
    .sg-plan-price-sm { font-size: 1.15rem; font-weight: 600; color: #e2e8f0; line-height: 1.4; min-height: 2.6rem; display: flex; align-items: center; }
    .sg-plan-opt { background: rgba(255,255,255,.08); color: #cbd5e1; font-size: .72rem; font-weight: 600; }
    .sg-trial { padding: .9rem 1.1rem; border-radius: 14px; font-size: .9rem; color: #e2e8f0; background: rgba(255, 209, 102, .1); border: 1px solid rgba(255, 209, 102, .38); }
    .sg-tag-free { background: var(--sg-amber); color: var(--sg-ink); font-weight: 800; }
    .sg-tag-pro { background: rgba(103, 232, 249, .16); color: var(--sg-accent); border: 1px solid rgba(103, 232, 249, .4); }
    .sg-hold { color: #bfefff; }

    /* FAQ */
    .accordion-button:not(.collapsed) { background: rgba(103, 232, 249, 0.08); color: var(--sg-accent); box-shadow: none; }
    .accordion-button:focus { box-shadow: 0 0 0 0.2rem rgba(103, 232, 249, 0.25); }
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
         "@id": SITE + "/slouch-guard/#software",
         "name": "SlouchGuard",
         "alternateName": [lst["title"], "Slouch Guard"],
         "operatingSystem": "Windows 10 version 1809 (build 17763) and later, Windows 11",
         "applicationCategory": "HealthApplication",
         "applicationSubCategory": "Posture reminder and posture corrector",
         "description": desc,
         "abstract": lst["intro"],
         "url": abs_url(code),
         "inLanguage": [hl for _c, _l, _d, hl, _og in built_langs()],
         "image": SITE + ICON,
         "downloadUrl": STORE,
         "installUrl": STORE,
         "featureList": lst["features"],
         "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock", "url": STORE},
         "screenshot": [SITE + shot_url(code, s) for s in [HERO] + SHOTS],
         "publisher": {"@id": SITE + "/#organization"},
         "author": {"@id": SITE + "/#organization"}},
        {"@type": "WebPage", "@id": abs_url(code) + "#webpage", "url": abs_url(code),
         "name": title, "description": desc, "inLanguage": BY_CODE[code][3],
         "dateModified": MODIFIED, "about": {"@id": SITE + "/slouch-guard/#software"},
         "mainEntity": {"@id": SITE + "/slouch-guard/#software"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "SlouchGuard", "item": abs_url("en")},
        ]},
        {"@type": "FAQPage", "@id": abs_url(code) + "#faq",
         "inLanguage": BY_CODE[code][3],
         "mainEntity": [{"@type": "Question", "name": f["q"],
                         "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                        for f in t["guides"] + t["faqs"]]},
        {"@type": "HowTo", "@id": abs_url(code) + "#howto", "name": t["guide_h"],
         "inLanguage": BY_CODE[code][3],
         "step": [{"@type": "HowToStep", "position": n, "name": h, "text": s}
                  for n, (h, s) in enumerate(how_steps(lst), 1)]},
    ]
    if code != "en":
        graph[3]["itemListElement"].append(
            {"@type": "ListItem", "position": 3,
             "name": "SlouchGuard (%s)" % code, "item": abs_url(code)})
    return json.dumps({"@context": "https://schema.org", "@graph": graph},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# ---------------------------------------------------------------- sections

def eyebrow(icon, text):
    return ('<span class="badge bg-primary-subtle text-primary border border-primary-subtle '
            'rounded-pill px-3 py-2 fw-semibold mb-2"><i class="bi %s me-1" aria-hidden="true">'
            '</i> %s</span>' % (icon, E(text)))


def section_head(icon, eb, h, sub):
    return """      <div class="text-center mx-auto mb-5 sg-narrow">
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
    """The descriptor of the localized store title ("Posture Reminder & ...").

    Each language's title was written from that market's Store searches, so
    the hero shows it rather than a second, invented one.
    """
    title = lst["title"]
    for sep in (" : ", ": ", "："):
        if title.startswith("SlouchGuard" + sep):
            return title[len("SlouchGuard" + sep):]
    return lst["tagline"]


def check_items(rows, indent="              "):
    return "\n".join(
        '%s<li><i class="bi bi-check2-circle" aria-hidden="true"></i><span>%s</span></li>'
        % (indent, E(r)) for r in rows)


def render_price(lst, centred=False):
    return ('<p class="sg-price mt-3 mb-0%s"><a class="sg-price-tag" href="#pricing">'
            '<i class="bi bi-gift-fill me-1" aria-hidden="true"></i>%s</a>'
            '<span>%s</span></p>'
            % (" justify-content-center" if centred else "", E(lst["free"]), E(lst["cap"])))


def cta_strip(t, lst):
    """The store button again, where a reader who is convinced looks for it."""
    return """      <div class="sg-cta-strip d-flex flex-column flex-md-row align-items-center justify-content-center gap-3 mt-5">
        %s
        %s
      </div>
""" % (store_button(t), render_price(lst).replace(" mt-3", ""))


def render_hero(code, t, lst):
    badges = "\n".join(
        '            <span class="badge bg-dark border border-secondary text-white-50 px-3 py-2 rounded-pill text-wrap">'
        '<i class="bi %s me-1" aria-hidden="true"></i> %s</span>' % (i, E(b))
        for i, b in zip(CHIP_ICONS, lst["chips"]))
    return """  <section class="hero-section position-relative overflow-hidden">
    <div class="container">
      <div class="row align-items-center gy-5">
        <div class="col-lg-6">
          <div class="d-flex align-items-center gap-3 mb-4">
            <span class="sg-hero-icon">
              <img src="%(icon)s" alt="" decoding="async" width="256" height="256">
            </span>
            <span>
              <span class="d-block sg-hero-kind">%(kind)s</span>
              <span class="d-block small text-secondary">
                <i class="bi bi-microsoft me-1" aria-hidden="true"></i>Microsoft Store &middot; Windows 10 &amp; 11
              </span>
            </span>
          </div>

          <h1 class="hero-title mb-3"><span class="d-block">SlouchGuard</span> <span class="d-block sg-hero-tagline">%(h1)s %(h2)s</span></h1>
          <p class="lead text-secondary mb-4 pe-lg-4 fs-5">%(lead)s</p>

          <div class="d-flex flex-wrap gap-3 align-items-center">
            %(store)s
            <a href="#screenshots" class="btn btn-dhin-outline btn-lg rounded-pill px-4">
              <i class="bi bi-images me-2" aria-hidden="true"></i> %(cta_see)s
            </a>
          </div>
          %(price)s

          <div class="sg-badge-row pt-4 mt-2">
%(badges)s
          </div>
        </div>

        <div class="col-lg-6">
          <div class="position-relative">
            <div class="position-absolute top-50 start-50 translate-middle w-100 h-100 rounded-circle bg-primary opacity-25 blur-3xl glow-aura-blue" aria-hidden="true"></div>
            <div class="sg-window position-relative">
              <img src="%(hero)s" alt="%(hero_alt)s" decoding="async" fetchpriority="high" width="%(w)d" height="%(h)d">
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
""" % dict(icon=ICON_WEBP, kind=E(store_kind(lst)),
           h1=E(lst["h1"]), h2=E(lst["h2"]), lead=E(lst["short"]),
           store=store_button(t), cta_see=E(t["shots"]), price=render_price(lst),
           badges=badges, hero=shot_url(code, HERO), hero_alt=E(lst["captions"][0]),
           w=SHOT_W, h=SHOT_H)


def render_glance(t, lst):
    """One definition paragraph and the key facts, as a description list.

    Written to be quoted: search snippets and AI answers lift a page's own
    plain statement of what a thing is, what it costs and what it needs far
    more readily than they assemble one from marketing copy.
    """
    facts = "\n".join(
        '            <div class="sg-fact"><dt>%s</dt><dd>%s</dd></div>' % (E(k), E(v))
        for k, v in t["glance"])
    return """  <!-- At a glance -->
  <section class="py-5 border-top border-secondary-subtle" id="at-a-glance">
    <div class="container py-3">
      <div class="row justify-content-center">
        <div class="col-lg-10">
          <h2 class="h3 text-white fw-bold mb-3"><i class="bi bi-info-circle text-primary me-2" aria-hidden="true"></i>%s</h2>
          <p class="sg-glance-def mb-4">%s</p>
          <dl class="sg-facts card card-glass border border-secondary-subtle overflow-hidden">
%s
          </dl>
        </div>
      </div>
    </div>
  </section>
""" % (E(t["glance_h"]), E(lst["intro"]), facts)


def render_overview(lst):
    cards = []
    for icon, (name, what) in zip(TILE_ICONS, lst["tiles"]):
        cards.append("""        <div class="col-lg-3 col-md-6">
          <div class="card card-glass h-100 p-4 pillar-card border border-secondary-subtle">
            <span class="sg-icon-box mb-3"><i class="bi %s" aria-hidden="true"></i></span>
            <h3 class="h6 text-white fw-bold mb-2">%s</h3>
            <p class="text-secondary small mb-0">%s</p>
          </div>
        </div>""" % (icon, E(name), E(what)))
    return """  <!-- What it does -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="features-overview">
    <div class="container py-4">
%s
      <div class="row g-4 justify-content-center">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-grid-3x3-gap", lst["overview_kicker"], lst["overview_title"], ""), "\n".join(cards))


def render_gallery(code, t, lst):
    cards = []
    for i, (slug, icon) in enumerate(zip(SHOTS, SHOT_ICONS)):
        shot = lst["shots"][i]
        points = "".join('<li><i class="bi bi-check2" aria-hidden="true"></i><span>%s</span></li>'
                         % E(p) for p in shot["points"])
        cards.append("""        <div class="col-md-6">
          <figure class="card card-glass sg-shot h-100">
            <img src="%s" alt="%s" loading="lazy" decoding="async" width="%d" height="%d">
            <figcaption>
              <div class="sg-shot-kicker"><i class="bi %s me-1" aria-hidden="true"></i>%s</div>
              <h3 class="sg-shot-title">%s</h3>
              <ul>%s</ul>
            </figcaption>
          </figure>
        </div>""" % (shot_url(code, slug), E(lst["captions"][i + 1]), SHOT_W, SHOT_H, icon,
                     E(shot["kicker"]), E(shot["title"]), points))
    return """  <!-- Screenshots -->
  <section class="py-5" id="screenshots">
    <div class="container py-4">
%s
      <div class="row g-4 justify-content-center">
%s
      </div>
%s    </div>
  </section>
""" % (section_head("bi-images", t["shots"], t["shots_h"], ""), "\n".join(cards),
       cta_strip(t, lst))


def render_guides(t, lst):
    """One card per search intent; the headings are the questions people type."""
    cards = []
    for gid, icon, g in zip(GUIDE_IDS, GUIDE_ICONS, t["guides"]):
        cards.append("""        <div class="col-lg-6">
          <article class="card card-glass h-100 p-4 invariant-card" id="%s">
            <div class="d-flex align-items-center gap-3 mb-3">
              <span class="sg-icon-box sg-icon-box-sm"><i class="bi %s" aria-hidden="true"></i></span>
              <h3 class="h5 text-white fw-bold mb-0">%s</h3>
            </div>
            <p class="text-secondary mb-0">%s</p>
          </article>
        </div>""" % (gid, icon, E(g["q"]), E(g["a"])))
    return """  <!-- Guides -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="guides">
    <div class="container py-4">
%s
      <div class="row g-4 justify-content-center">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-journal-check", t["guide_eb"], t["guide_h"], ""), "\n".join(cards))


def how_steps(lst):
    """The app's own setup wizard, then what the alert does."""
    ui, alert = lst["ui"], lst["shots"][1]
    stop = "。" if any(p.endswith("。") for p in [ui["OnboardBody2"]]) else ". "
    return [(ui["OnboardTitle2"], ui["OnboardBody2"]), (ui["OnboardTitle3"], ui["OnboardBody3"]),
            (alert["title"], stop.join(alert["points"]))]


def render_steps(lst):
    ui = lst["ui"]
    steps = []
    for n, (h, s) in enumerate(how_steps(lst), 1):
        steps.append("""        <div class="col-lg-4">
          <div class="card card-glass h-100 p-4">
            <div class="d-flex align-items-start gap-3">
              <div class="sg-step">%d</div>
              <div>
                <h3 class="h6 text-white fw-bold mb-2">%s</h3>
                <p class="text-secondary small mb-0">%s</p>
              </div>
            </div>
          </div>
        </div>""" % (n, E(h), E(s)))
    methods = []
    for n, icon in ((1, "bi-feather"), (2, "bi-battery-charging"), (3, "bi-rulers")):
        title = ui["HowWorksSec%dTitle" % n].lstrip("0123456789٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹०१२३४५६७८९.．、)） ").strip()
        rows = [bullet(l) for l in ui["HowWorksSec%dDesc" % n].split("\n") if l.strip()]
        methods.append("""        <div class="col-lg-4">
          <div class="card card-glass h-100 p-4 invariant-card">
            <span class="sg-icon-box mb-3"><i class="bi %s" aria-hidden="true"></i></span>
            <h3 class="h5 text-white fw-bold mb-3">%s</h3>
            <ul class="list-unstyled sg-check-list mb-0">
%s
            </ul>
          </div>
        </div>""" % (icon, E(title), check_items(rows)))
    return """  <!-- How it works -->
  <section class="py-5" id="how-it-works">
    <div class="container py-4">
%s
      <div class="row g-4 mb-4">
%s
      </div>
      <div class="row g-4">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-signpost-split", ui["HowItWorks"], ui["HowWorksTitle"], ui["HowWorksDesc"]),
       "\n".join(steps), "\n".join(methods))


def render_stretches(t, lst):
    """The app's stretch library, word for word, with what is free marked."""
    cards = []
    for s, icon in zip(lst["stretches"], STRETCH_ICONS):
        badge = (('<span class="badge rounded-pill sg-tag-free">%s</span>' % E(lst["free_word"]))
                 if s["free"] else '<span class="badge rounded-pill sg-tag-pro">Pro</span>')
        cards.append("""        <div class="col-lg-4 col-md-6">
          <div class="card card-glass h-100 p-4 pillar-card border border-secondary-subtle">
            <div class="d-flex align-items-center gap-3 mb-2">
              <span class="sg-icon-box sg-icon-box-sm"><i class="bi %s" aria-hidden="true"></i></span>
              <h3 class="h6 text-white fw-bold mb-0 flex-grow-1">%s</h3>
              %s
            </div>
            <p class="text-secondary small mb-2">%s</p>
            <p class="small sg-hold mb-0"><i class="bi bi-stopwatch me-1" aria-hidden="true"></i>%s</p>
          </div>
        </div>""" % (icon, E(s["name"]), badge, E(s["step"]), E(s["hold"])))
    return """  <!-- Desk stretches -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="desk-stretches">
    <div class="container py-4">
%s
      <div class="row g-4 justify-content-center">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-person-arms-up", lst["shots"][6]["kicker"], t["stretch_h"], t["stretch_sub"]),
       "\n".join(cards))


def render_compare(t):
    h = t["cmp_head"]
    head = "\n".join([
        '                <th scope="col">%s</th>' % E(h[0]),
        '                <th scope="col" class="sg-col">SlouchGuard</th>',
        '                <th scope="col">%s</th>' % E(h[1]),
        '                <th scope="col">%s</th>' % E(h[2]),
    ])
    rows = []
    for marks, row in zip(CMP_MARKS, t["cmp_rows"]):
        cells = ['                  <th scope="row" class="text-white">%s</th>' % E(row[0])]
        for i, (m, cell) in enumerate(zip(marks, row[1:])):
            cells.append('                  <td%s><span class="peer-cell"><i class="bi %s" aria-hidden="true"></i>'
                         '<span class="%s">%s</span></span></td>'
                         % (' class="sg-col"' if i == 0 else "", MARK_ICON[m],
                            "text-white fw-semibold" if i == 0 else "text-secondary", E(cell)))
        rows.append("                <tr>\n%s\n                </tr>" % "\n".join(cells))
    return """  <!-- SlouchGuard, a timer or a brace -->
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
    </div>
  </section>
""" % (section_head("bi-arrow-left-right", t["cmp_eb"], t["cmp_h"], t["cmp_sub"]),
       head, "\n".join(rows))


def render_pricing(t, lst):
    ui, tiles, shots = lst["ui"], lst["tiles"], lst["shots"]
    dash = " – "
    free = [tiles[0][0] + dash + tiles[0][1], tiles[2][0] + dash + tiles[2][1],
            tiles[3][0] + dash + tiles[3][1], shots[5]["points"][0], shots[5]["points"][2],
            shots[6]["points"][1], lst["extra"][1]]
    pro = [ui["ProfilesLabel"] + dash + ui["ProfilesDesc"], ui["HabitSummary"] + dash + ui["Past30Days"],
           t["pro_insight"], t["pro_stretch"], ui["GlowStyle"] + dash + ui["GlowStyleDesc"],
           ui["ExportLabel"] + dash + ui["ExportDesc"]]
    return """  <!-- Pricing -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="pricing">
    <div class="container py-4">
%s
      <div class="row justify-content-center g-4">
        <div class="col-md-6 col-lg-5">
          <div class="card card-glass h-100 p-4 p-lg-5 sg-plan sg-plan-free">
            <h3 class="h5 text-white fw-bold mb-1">SlouchGuard</h3>
            <p class="sg-plan-price mb-1">%s</p>
            <p class="text-white fw-semibold mb-4">%s</p>
            <ul class="list-unstyled sg-check-list mb-4">
%s
            </ul>
            <div class="mt-auto">%s</div>
          </div>
        </div>
        <div class="col-md-6 col-lg-5">
          <div class="card card-glass h-100 p-4 p-lg-5 sg-plan">
            <h3 class="h5 text-white fw-bold mb-1">%s <span class="badge rounded-pill sg-plan-opt align-middle ms-1">%s</span></h3>
            <p class="sg-plan-price-sm mb-3">%s</p>
            <ul class="list-unstyled sg-check-list mb-4">
%s
            </ul>
            <p class="sg-trial mt-auto mb-0"><i class="bi bi-hourglass-split me-2" aria-hidden="true"></i>%s</p>
          </div>
        </div>
      </div>
    </div>
  </section>
""" % (section_head("bi-gift", t["price_eb"], t["price_h"], t["price_sub"]),
       E(lst["free_word"]), E(lst["cap"]), check_items(free), store_button(t),
       E(ui["ProSectionTitle"]), E(t["pro_badge"]), E(lst["pro_h"]), check_items(pro), E(t["trial"]))


def render_privacy(code, t, lst):
    ui, shot = lst["ui"], lst["shots"][3]
    rows = [ui["OnboardPrivacy1"], ui["OnboardPrivacy2"], ui["OnboardPrivacy3"], t["glance"][4][1]]
    return """  <!-- Private -->
  <section class="py-5" id="privacy">
    <div class="container py-4">
%s
      <div class="card card-glass p-4 p-md-5 invariant-card">
        <ul class="list-unstyled sg-check-list mb-4">
%s
        </ul>
        <a class="small" href="%s"><i class="bi bi-shield-check me-1" aria-hidden="true"></i>%s</a>
      </div>
    </div>
  </section>
""" % (section_head("bi-shield-lock", shot["kicker"], shot["title"], ""),
       check_items(rows, "          "), PRIVACY, E(privacy_label(code)))


def render_features(t, lst):
    feats = lst["features"]
    half = (len(feats) + 1) // 2
    cols = []
    for chunk in (feats[:half], feats[half:]):
        cols.append("""          <div class="col-md-6">
            <ul class="list-unstyled sg-check-list mb-0">
%s
            </ul>
          </div>""" % check_items(chunk))
    return """  <!-- Every feature -->
  <section class="pb-5" id="features">
    <div class="container pb-4">
      <div class="card card-glass p-4 p-md-5 border border-primary border-opacity-25">
        <h2 class="h4 text-white fw-bold mb-4"><i class="bi bi-list-check text-primary me-2" aria-hidden="true"></i>%s</h2>
        <div class="row g-3">
%s
        </div>
      </div>
    </div>
  </section>
""" % (E(t["feat_h"]), "\n".join(cols))


def render_faq(t, lst):
    items = []
    for i, f in enumerate(t["faqs"], 1):
        first = i == 1
        items.append("""            <div class="accordion-item bg-transparent border-bottom border-secondary">
              <h3 class="accordion-header" id="faq%dHeading">
                <button class="accordion-button%s bg-transparent text-white fw-semibold py-4" type="button" data-bs-toggle="collapse" data-bs-target="#faq%d" aria-expanded="%s" aria-controls="faq%d">
                  %s
                </button>
              </h3>
              <div id="faq%d" class="accordion-collapse collapse%s" aria-labelledby="faq%dHeading" data-bs-parent="#slouchguardFaqAccordion">
                <div class="accordion-body text-secondary pb-4">
                  %s
                </div>
              </div>
            </div>""" % (i, "" if first else " collapsed", i, "true" if first else "false", i,
                         E(f["q"]), i, " show" if first else "", i, E(f["a"])))
    return """  <!-- FAQ -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="faq">
    <div class="container py-4">
%s
      <div class="row justify-content-center">
        <div class="col-lg-9">
          <div class="accordion accordion-flush" id="slouchguardFaqAccordion">
%s
          </div>
        </div>
      </div>
    </div>
  </section>
""" % (section_head("bi-question-circle", "FAQ", t["faq_h"], ""), "\n".join(items))


def render_final(code, t, lst):
    return """  <!-- Final CTA -->
  <section class="py-5">
    <div class="container py-4">
      <div class="card card-glass p-5 text-center border-0 position-relative overflow-hidden" style="background: linear-gradient(135deg, rgba(20,88,216,0.28) 0%%, rgba(255,209,102,0.08) 100%%);">
        <div class="sg-narrow mx-auto position-relative" style="z-index: 2;">
          <div class="mx-auto mb-3 sg-final-icon">
            <img src="%s" alt="SlouchGuard" class="w-100 h-100 object-fit-contain" loading="lazy" decoding="async" width="256" height="256">
          </div>
          <h2 class="display-6 fw-bold text-white mb-3">%s %s</h2>
          <p class="text-secondary fs-5 mb-4">%s</p>
          <div class="d-flex justify-content-center">
            %s
          </div>
          %s
          <p class="small text-secondary mt-4 mb-2">%s</p>
          <p class="small mb-0"><a href="%s"><i class="bi bi-shield-check me-1" aria-hidden="true"></i>%s</a></p>
        </div>
      </div>
    </div>
  </section>
""" % (ICON_WEBP, E(lst["h1"]), E(lst["h2"]), E(lst["tagline"]),
       store_button(t), render_price(lst, True), E(lst["note"]), PRIVACY, E(privacy_label(code)))


def build(code):
    t = S[code]
    lst = LISTING[code]
    _c, _label, direction, hl, og = BY_CODE[code]
    title = t["seo_title"]
    desc = t["seo_desc"]

    og_alts = "\n".join('  <meta property="og:locale:alternate" content="%s">' % o
                        for c2, _l, _d, _h, o in built_langs() if c2 != code)

    body = "\n".join([
        render_hero(code, t, lst),
        render_glance(t, lst),
        render_overview(lst),
        render_gallery(code, t, lst),
        render_guides(t, lst),
        render_steps(lst),
        render_stretches(t, lst),
        render_compare(t),
        render_pricing(t, lst),
        render_privacy(code, t, lst),
        render_features(t, lst),
        render_faq(t, lst),
        render_final(code, t, lst),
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
<!-- Navigation Bar (independent SlouchGuard tree) -->
{navbar}
<main id="main">

{body}
</main>
{footer}
  <!-- Bootstrap 5.3 JS Bundle -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>
  <script src="/assets/js/nav.js"></script>

  <!-- BEGIN generated UX block -->
  <div class="install-bar" role="complementary" aria-label="SlouchGuard">
    <img src="{icon}" alt="" width="42" height="42" loading="lazy" decoding="async">
    <div class="install-bar-text">
      <div class="install-bar-title">SlouchGuard</div>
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


def redirect_page(target):
    """A page that only sends the reader on, for a language the app dropped.

    GitHub Pages cannot answer with a 301, so this is the nearest thing: an
    immediate refresh, a canonical pointing at the destination, and noindex
    so the old URL leaves the index (and stays out of sitemap.xml).
    """
    return """<!DOCTYPE html>
<html lang="{hl}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>SlouchGuard</title>
  <meta name="robots" content="noindex,follow">
  <link rel="canonical" href="{url}">
  <meta http-equiv="refresh" content="0; url={path}">
</head>
<body>
<main id="main">
  <p><a href="{path}">SlouchGuard</a></p>
</main>
</body>
</html>
""".format(hl=BY_CODE[target][3], url=abs_url(target), path=url_for(target))


def check(code, t, lst):
    """Fail loudly when the listing or strings no longer have the shape used above."""
    problems = ["missing key " + k for k in S["en"] if k not in t]
    for key, n in (("cmp_rows", len(CMP_MARKS)), ("guides", len(GUIDE_IDS)), ("glance", 6), ("cmp_head", 3)):
        if len(t.get(key, [])) != n:
            problems.append("%s should have %d items" % (key, n))
    if any(len(r) != 4 for r in t.get("cmp_rows", [])):
        problems.append("a cmp_rows row does not have 4 cells")
    if len(lst["shots"]) != len(SHOTS) or len(lst["tiles"]) != len(TILE_ICONS) \
            or len(lst["stretches"]) != len(STRETCH_ICONS) or len(lst["extra"]) != 2:
        problems.append("listing shots/tiles/stretches/extra changed")
    if problems:
        raise SystemExit("%s: %s" % (code, "; ".join(problems)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    base = os.path.join(ROOT, SECTION)
    for code, _label, _d, _hl, _og in built_langs():
        check(code, S[code], LISTING[code])
        folder = base if code == "en" else os.path.join(base, code)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "index.html")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(build(code))
        print("wrote %s" % os.path.relpath(path, ROOT))
    for code, target in RETIRED.items():
        folder = os.path.join(base, code)
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "index.html"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(redirect_page(target))
    print("wrote %d redirect pages for retired languages" % len(RETIRED))
    return 0


if __name__ == "__main__":
    sys.exit(main())
