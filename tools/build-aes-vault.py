#!/usr/bin/env python3
"""
Generate /aes-vault/ - "AES Vault: File Encryption & Folder Lock", the
Microsoft Store (WinUI 3) app that password-protects files and folders with
AES-256 on Windows 10 and 11, in the app's 25 languages.

Built on the same template as /pubmaker/, /Sortwise/, /steptell/, /KeepOne/
and /smart-photos/: its own navigation tree whose language switcher lists only
the AES Vault locales, every CTA pointing at the Microsoft Store listing, real
store slides in the hero and the gallery, and the install bar / back-to-top
chrome wrapped in tools/build-ux.py's BEGIN/END markers so that builder
replaces it rather than appending a copy.

This builder writes index.html files only; /aes-vault/privacy.html is rendered
by tools/build-privacy.py from tools/privacy-facts.json.

The copy comes from two files:

  * tools/aes-vault-listing.json - the store listing's own translated text
    (localized title, short description, the 11 description paragraphs, the 20
    feature bullets, the 10 slide captions) and the words on the store slides,
    refreshed from the app repository by tools/build-aes-vault-shots.py.
  * tools/aes-vault-strings.json - what is written for this page: the
    at-a-glance facts, password-protecting a folder in three steps, the trial
    explained, the comparison with Windows' own tools and 7-Zip, what people
    lock, privacy points and the FAQ. App claims were checked against the app
    repo's README, docs/FILE_FORMAT.md, docs/BACKWARD_COMPATIBILITY.md,
    docs/STORE_RELEASE.md and Services/LicenseService.cs on 2026-11-24; the
    Windows and 7-Zip facts on the web the same day.

Pricing: a paid app with a 15-day free trial in which every feature works.
After the trial, creating new encrypted content asks to buy; decrypting,
checking and inspecting files always keep working. One purchase in the
Microsoft Store, no subscription; AES Vault 1.x buyers already own 2.0 (same
Store product). The page prints no price: the Store sets it per market and
runs sales. The structured-data Offer carries the US list price (PRICE_USD).

Comparison facts (checked 2026-11-24): EFS ("Encrypt contents to secure
data") is not in Windows Home and is tied to the Windows account, not a
password; it does not survive a copy to FAT/exFAT drives or e-mail. Manual
BitLocker is Pro/Enterprise/Education; Home gets automatic Device encryption
of the system drive on supported hardware only; both protect whole drives,
and files copied off them are plain. 7-Zip is free and encrypts .7z/.zip
archives with AES-256, and .7z can encrypt file names.

Store links are ordinary https://apps.microsoft.com/detail/... URLs so they
work everywhere and stay crawlable; assets/js/ux.js upgrades them to
ms-windows-store:// in place when the visitor is on Windows.

Run:  python tools/build-aes-vault.py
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


S = _load("aes-vault-strings.json")
LISTING = _load("aes-vault-listing.json")
CONSENT_L = _load("consent-strings.json")

SECTION = "aes-vault"
SITE = "https://www.dhinovatech.com"
STORE_ID = "9N8XWF00VRNJ"
STORE = "https://apps.microsoft.com/detail/" + STORE_ID
STORE_UTM = STORE + "?ocid=dhinovatech_aesvault"
# The US list price on the Store (2026-11-24), for the structured-data Offer
# only. The page itself prints no price.
PRICE_USD = "4.99"

ICON = "/assets/images/aes-vault-icon.png"
ICON_WEBP = "/assets/images/aes-vault-icon.webp"
PRIVACY = "/aes-vault/privacy.html"
# When the page's copy last changed in substance; the WebPage schema reports it.
MODIFIED = "2026-11-24"
OGIMG = "/assets/images/aes-vault-og.png"
OGW, OGH = 1200, 630
OGALT = ("AES Vault - file encryption and folder lock for Windows: AES-256, "
         "right-click to lock, 100% offline, 15-day free trial")

# The store slides tools/build-aes-vault-shots.py writes. HERO is slide 1; the
# gallery is slides 3-10, in the order of listing "shots" (and of listing
# "captions"[2:]). Slide 2 is set as text (render_overview).
HERO = "aes-vault-file-encryption-folder-lock"
SHOTS = ["encrypt-files-and-folders-aes-256", "batch-file-encryption-progress",
         "decrypt-aenc-file-password-hint", "hide-file-names-verify-encryption",
         "encrypt-text-messages", "secure-file-shredder",
         "password-generator-sha256-checksum", "file-encryption-app-25-languages"]
SHOT_W, SHOT_H = 1200, 675
SHOT_ICONS = ["bi-file-earmark-lock2", "bi-speedometer2", "bi-unlock", "bi-shield-check",
              "bi-chat-square-text", "bi-trash3", "bi-key", "bi-translate"]
# The ten overview tiles of store slide 2, keyed by the kit's own icon names.
TILE_ICONS = {"aes": "bi-shield-lock", "folder": "bi-folder-symlink", "explorer": "bi-mouse",
              "offline": "bi-cloud-slash", "hint": "bi-lightbulb", "hide": "bi-eye-slash",
              "text": "bi-chat-square-text", "shred": "bi-trash3", "password": "bi-key",
              "languages": "bi-translate"}
CHIP_ICONS = ["bi-shield-lock text-warning", "bi-cloud-slash text-success",
              "bi-person-x text-info", "bi-mouse text-warning"]
USE_ICONS = ["bi-bank", "bi-person-vcard", "bi-heart-pulse", "bi-images",
             "bi-usb-drive", "bi-people"]
# Store description paragraphs 2-5 are "HEADING\n- item\n- item" blocks.
DETAIL = [(2, "bi-file-earmark-lock2"), (3, "bi-shield-lock"),
          (4, "bi-shield-check"), (5, "bi-tools")]
# Paragraph 6 is "100% OFFLINE AND PRIVATE", 7 "UPGRADING FROM AES VAULT 1.x?".
P_PRIVACY, P_UPGRADE = 6, 7

# How the four ways of locking files fare on each row of the comparison, the
# same in every language: y = yes, p = partly, n = no. Columns: AES Vault,
# EFS, BitLocker / Device encryption, 7-Zip. Facts in the docstring above.
CMP_MARKS = [
    "ynpy",   # works on Windows Home
    "ynny",   # a password on one file or folder
    "ynny",   # stays encrypted when copied to USB, cloud or e-mail
    "yppy",   # right-click in File Explorer
    "ynpy",   # hide file names
    "ynnn",   # password hint stored with the file
    "ynnn",   # shredder and secure text included
    "yppy",   # price
]
MARK_ICON = {"y": "bi-check-circle-fill peer-y", "p": "bi-dash-circle-fill peer-p",
             "n": "bi-x-circle-fill peer-n"}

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
# Portuguese is the Brazilian listing.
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
    ("hu", "Magyar (Hungarian)", "ltr", "hu", "hu_HU"),
    ("sv", "Svenska (Swedish)", "ltr", "sv", "sv_SE"),
    ("ru", "Русский (Russian)", "ltr", "ru", "ru_RU"),
    ("uk", "Українська (Ukrainian)", "ltr", "uk", "uk_UA"),
    ("tr", "Türkçe (Turkish)", "ltr", "tr", "tr_TR"),
    ("ja", "日本語 (Japanese)", "ltr", "ja", "ja_JP"),
    ("ko", "한국어 (Korean)", "ltr", "ko", "ko_KR"),
    ("zh", "简体中文 (Simplified Chinese)", "ltr", "zh-Hans", "zh_CN"),
    ("zh-tw", "繁體中文 (Traditional Chinese)", "ltr", "zh-Hant", "zh_TW"),
    ("id", "Bahasa Indonesia (Indonesian)", "ltr", "id", "id_ID"),
    ("vi", "Tiếng Việt (Vietnamese)", "ltr", "vi", "vi_VN"),
    ("th", "ไทย (Thai)", "ltr", "th", "th_TH"),
    ("hi", "हिन्दी (Hindi)", "ltr", "hi", "hi_IN"),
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
    rel = "assets/images/aes-vault/%s/%s.webp" % (code, slug)
    if code != "en" and not os.path.exists(os.path.join(ROOT, rel)):
        rel = "assets/images/aes-vault/en/%s.webp" % slug
    return "/" + rel


def built_langs():
    return [x for x in LANGS if x[0] in LISTING and x[0] in S]


def split_head(p):
    """A description block "HEADING\\nbody" -> (heading, body lines)."""
    head, _sep, rest = p.partition("\n")
    return head.strip(), [l.strip() for l in rest.split("\n") if l.strip()]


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


def privacy_label(code, t):
    return t.get("priv_link") or _consent(code).get("privacy", "Privacy Policy")


# --------------------------------------------------------------------------
# Shared navigation - AES Vault owns its own language tree.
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

          <!-- Our Apps - AES Vault owns its own language tree; build-nav-apps.py
               adds Smart Photos, KeepOne, Steptell, Sortwise, PubMaker and Mortgage above it -->
          <li class="nav-item dropdown">
            <a class="nav-link nav-link-custom dropdown-toggle active" href="#" id="appsDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">
              Our Apps
            </a>
            <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg mt-2" aria-labelledby="appsDropdown">
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/aes-vault/">
                  <span><img src="__ICON__" alt="AES Vault Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">AES Vault Encryption</span>
                  <span class="badge bg-warning-subtle text-warning border border-warning-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View __N__ Languages">__N__ Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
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
              <li><a class="dropdown-item py-2" href="/slouch-guard/"><i class="bi bi-person-workspace text-info me-2" aria-hidden="true"></i>Slouch Guard</a></li>
              <li><a class="dropdown-item py-2" href="/notelock/"><i class="bi bi-shield-lock text-warning me-2" aria-hidden="true"></i>Notelock Secure Notes</a></li>
              <li><a class="dropdown-item py-2" href="/milk-monthly-expense-calendar/"><i class="bi bi-calendar2-check text-success me-2" aria-hidden="true"></i>Milk Monthly Expense Calendar</a></li>
              <li><a class="dropdown-item py-2" href="/mortgage-loan-emi-pro/"><i class="bi bi-calculator text-primary me-2" aria-hidden="true"></i>Mortgage EMI Pro</a></li>
            </ul>
          </li>

          <li class="nav-item">
            <a class="nav-link nav-link-custom" href="/about.html">About Us</a>
          </li>
          <li class="nav-item">
            <a class="nav-link nav-link-custom" href="/contact.html">Contact Us</a>
          </li>

          <!-- Language Selector - AES Vault only -->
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
            <li><a href="/datewise/" class="footer-link">Datewise Photo Date Changer</a></li>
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
            <li><a href="/slouch-guard/" class="footer-link">Slouch Guard AI</a></li>
            <li><a href="/notelock/" class="footer-link">Notelock</a></li>
            <li><a href="/mortgage-loan-emi-pro/" class="footer-link">Mortgage EMI Pro</a></li>
            <li><a href="/aes-vault/" class="footer-link text-primary fw-semibold">AES Vault</a></li>
          </ul>
        </div>
        <div class="col-lg-3">
          <h4 class="h6 text-white fw-bold mb-3">Support &amp; Legal</h4>
          <p class="small text-secondary mb-2"><i class="bi bi-envelope-fill me-2 text-primary" aria-hidden="true"></i>support@dhinovatech.com</p>
          <p class="small text-secondary mb-2"><i class="bi bi-globe me-2 text-primary" aria-hidden="true"></i>www.dhinovatech.com</p>
          <p class="small mb-0"><a href="/aes-vault/privacy.html" class="footer-link"><i class="bi bi-shield-check me-2 text-primary" aria-hidden="true"></i>AES Vault Privacy Policy</a></p>
        </div>
      </div>
      <div class="pt-4 border-top border-secondary text-center text-secondary small">
        <p class="mb-0">&copy; 2026 Dhinovatech. All rights reserved.</p>
      </div>
    </div>
  </footer>
"""

# Same structure as the PubMaker, Sortwise, Steptell and KeepOne pages,
# re-keyed to the gold and royal blue of the AES Vault store slides (gold
# "15 DAYS FREE TRIAL" badge and "Only you hold the key." line, blue-to-violet
# backdrop). The custom properties are declared site-wide in custom.css, so
# re-declaring them here re-keys the shared chrome for this section only.
# .btn-primary and .btn-store-ms (the Microsoft Store buttons) are not touched.
PAGE_CSS = """  <style>
    :root {
      --dhin-accent-blue: #ffc83d;
      --dhin-border-glow: rgba(255, 200, 61, 0.32);
      --dhin-shadow-glow: 0 0 25px rgba(255, 200, 61, 0.16);
      --dhin-gradient-primary: linear-gradient(135deg, #ffc83d 0%, #2f55e0 100%);
      --av-gold: #ffc83d;
      --av-blue: #2f55e0;
      --av-sky: #8fb0ff;
      --av-violet: #6b45d8;
      --av-ink: #14142a;
    }
    :root, [data-bs-theme="dark"] {
      --bs-primary-rgb: 255, 200, 61;
      --bs-primary-bg-subtle: rgba(255, 200, 61, 0.12);
      --bs-primary-border-subtle: rgba(255, 200, 61, 0.32);
      --bs-primary-text-emphasis: #ffe08f;
    }
    .text-gradient {
      background: linear-gradient(135deg, #fff1c4 0%, #ffc83d 55%, #8fb0ff 100%);
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .btn-dhin-primary { box-shadow: 0 4px 15px rgba(255, 200, 61, 0.24); }
    .btn-dhin-primary:hover { box-shadow: 0 8px 25px rgba(255, 200, 61, 0.38); }
    .btn-dhin-outline:hover { background: rgba(255, 200, 61, 0.1); }
    .hero-section {
      padding: 56px 0 64px;
      background: radial-gradient(circle at 22% 18%, rgba(47, 85, 224, 0.42) 0%, rgba(8, 12, 20, 0) 62%);
    }
    @media (max-width: 991.98px) { .hero-section { padding: 32px 0 48px; } }
    .hero-title { overflow-wrap: anywhere; }

    .glow-aura-blue { box-shadow: 0 0 45px rgba(47, 85, 224, 0.5); }
    .av-icon-box {
      width: 52px; height: 52px; border-radius: 14px;
      display: flex; align-items: center; justify-content: center;
      font-size: 1.4rem; flex-shrink: 0;
      background: linear-gradient(135deg, rgba(255,200,61,0.16), rgba(47,85,224,0.18));
      color: var(--av-gold); border: 1px solid rgba(255,200,61,0.3);
    }
    .av-icon-box-sm { width: 38px; height: 38px; font-size: 1.1rem; border-radius: 10px; }
    .av-badge-row { display: flex; flex-wrap: wrap; gap: .5rem; }
    .av-step {
      width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-weight: 800; font-size: 1.1rem;
      background: rgba(255,200,61,0.16); color: var(--av-gold);
      border: 1px solid rgba(255,200,61,0.4);
    }

    /* Hero */
    .av-hero-icon { width: 60px; height: 60px; flex-shrink: 0; }
    .av-hero-icon img { width: 100%; height: 100%; object-fit: contain; display: block; }
    .av-hero-kind { font-weight: 600; color: #e2e8f0; font-size: .95rem; line-height: 1.3; }
    .av-hero-tagline {
      font-size: clamp(1.15rem, 1rem + 0.8vw, 1.6rem); font-weight: 500;
      line-height: 1.35; letter-spacing: 0; color: #ffe08f; margin-top: .6rem;
    }
    .av-cta-strip .av-price { margin: 0; }
    .av-price {
      display: flex; align-items: center; gap: .5rem; flex-wrap: wrap;
      font-size: .92rem; color: #cbd5e1;
    }
    .av-price-tag {
      background: var(--av-gold); color: var(--av-ink);
      border-radius: 20px; padding: 3px 14px; font-size: .95rem; font-weight: 800;
      white-space: nowrap; text-decoration: none;
      box-shadow: 0 0 18px rgba(255, 200, 61, .3);
    }
    .av-price-tag:hover { color: var(--av-ink); background: #ffd978; }
    .av-window {
      border-radius: 14px; overflow: hidden; background: #1b2a7a;
      border: 1px solid rgba(255,255,255,.12);
      box-shadow: 0 30px 70px -25px rgba(0,0,0,.9);
    }
    .av-window img { display: block; width: 100%; height: auto; }

    .av-narrow { max-width: 760px; }

    /* At a glance */
    .av-glance-def { font-size: 1.1rem; color: #e2e8f0; line-height: 1.6; }
    .av-facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0; margin: 0; }
    .av-fact { padding: 1rem 1.1rem; border-top: 1px solid rgba(255,255,255,.08); }
    .av-fact dt { font-size: .75rem; text-transform: uppercase; letter-spacing: .06em; color: var(--av-gold); font-weight: 700; margin-bottom: .3rem; }
    .av-fact dd { margin: 0; font-size: .92rem; color: #cbd5e1; }

    /* Notice */
    .av-notice { background: rgba(143, 176, 255, .07); border: 1px solid rgba(143, 176, 255, .3) !important; }
    .av-notice-head { color: var(--av-sky); }
    .av-warn { background: rgba(255, 200, 61, .07); border: 1px solid rgba(255, 200, 61, .32) !important; }

    /* Screenshot gallery */
    .av-shot { overflow: hidden; margin: 0; }
    .av-shot img { display: block; width: 100%; height: auto; border-bottom: 1px solid rgba(255,255,255,.07); }
    .av-shot figcaption { padding: 1rem 1.1rem 1.1rem; }
    .av-shot-kicker { font-size: .72rem; letter-spacing: .08em; font-weight: 700; color: var(--av-gold); text-transform: uppercase; }
    .av-shot-title { font-size: 1.02rem; font-weight: 700; color: #fff; margin: .25rem 0 .6rem; }
    .av-shot ul { margin: 0; padding: 0; list-style: none; }
    .av-shot li { font-size: .86rem; color: #cbd5e1; display: flex; gap: .5rem; margin-bottom: .25rem; }
    .av-shot li i { color: var(--av-gold); flex-shrink: 0; }

    /* Cards */
    .invariant-card { border-left: 3px solid var(--av-gold) !important; transition: transform .2s ease, box-shadow .2s ease; }
    [dir="rtl"] .invariant-card { border-left: 0 !important; border-right: 3px solid var(--av-gold) !important; }
    .invariant-card:hover { transform: translateY(-3px); box-shadow: 0 10px 30px rgba(255, 200, 61, 0.1); }
    .pillar-card { transition: transform .2s ease, border-color .2s ease; }
    .pillar-card:hover { transform: translateY(-3px); border-color: rgba(255, 200, 61, 0.4) !important; }
    .av-check-list li { display: flex; gap: .6rem; margin-bottom: .6rem; font-size: .9rem; color: #cbd5e1; }
    .av-check-list li i { color: var(--av-gold); flex-shrink: 0; margin-top: .1rem; }
    .av-detail-head { font-size: .78rem; letter-spacing: .07em; font-weight: 700; color: var(--av-sky); text-transform: uppercase; }

    /* Comparison */
    .peer-table { font-size: .9rem; border-collapse: separate; border-spacing: 0; }
    .peer-table th, .peer-table td { padding: .8rem .85rem; border-bottom: 1px solid rgba(255,255,255,.07); vertical-align: top; min-width: 150px; }
    .peer-table thead th { background: rgba(17, 24, 39, .95); color: #94a3b8; font-weight: 600; }
    .peer-table th.av-col, .peer-table td.av-col { background: rgba(255, 200, 61, .07); border-left: 1px solid rgba(255,200,61,.25); border-right: 1px solid rgba(255,200,61,.25); }
    .peer-table thead th.av-col { color: var(--av-gold); border-top: 2px solid var(--av-gold); }
    .peer-table tbody th { min-width: 170px; font-weight: 600; }
    .peer-cell { display: flex; gap: .45rem; align-items: flex-start; }
    .peer-cell i { flex-shrink: 0; margin-top: .15rem; }
    .peer-y { color: #34d399; }
    .peer-p { color: var(--av-gold); }
    .peer-n { color: #f87171; }

    /* Pricing */
    .av-plan { display: flex; flex-direction: column; border: 1px solid rgba(255,255,255,.1) !important; }
    .av-plan-trial { border: 2px solid var(--av-gold) !important; box-shadow: 0 0 40px rgba(255, 200, 61, .14); }
    .av-plan-price { font-size: 2.6rem; font-weight: 800; line-height: 1.1; color: var(--av-gold); }
    .av-plan-price-sm { font-size: 1.15rem; font-weight: 600; color: #e2e8f0; line-height: 1.4; min-height: 2.6rem; display: flex; align-items: center; }
    .av-quota {
      display: flex; align-items: center; gap: .9rem;
      padding: .9rem 1.1rem; border-radius: 14px;
      background: rgba(255, 200, 61, .1); border: 1px solid rgba(255, 200, 61, .38);
    }
    .av-quota-num { font-size: 2.2rem; font-weight: 800; line-height: 1; color: var(--av-gold); flex-shrink: 0; }
    .av-quota-label { font-weight: 700; color: #fff; line-height: 1.3; }
    .av-quota-full { background: rgba(143, 176, 255, .1); border-color: rgba(143, 176, 255, .38); }
    .av-quota-full .av-quota-num { color: var(--av-sky); }

    /* FAQ */
    .accordion-button:not(.collapsed) { background: rgba(255, 200, 61, 0.08); color: var(--av-gold); box-shadow: none; }
    .accordion-button:focus { box-shadow: 0 0 0 0.2rem rgba(255, 200, 61, 0.25); }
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
         "@id": SITE + "/aes-vault/#software",
         "name": "AES Vault",
         "alternateName": lst["title"],
         "operatingSystem": "Windows 10, Windows 11",
         "applicationCategory": "SecurityApplication",
         "applicationSubCategory": "File encryption and folder lock software",
         "description": desc,
         "abstract": lst["description"][1],
         "url": abs_url(code),
         "inLanguage": [hl for _c, _l, _d, hl, _og in built_langs()],
         "image": SITE + ICON,
         "downloadUrl": STORE,
         "installUrl": STORE,
         "softwareVersion": "2",
         "featureList": lst["features"],
         "keywords": ", ".join(lst["search_terms"]),
         "offers": {"@type": "Offer", "price": PRICE_USD, "priceCurrency": "USD",
                    "description": lst["trial"],
                    "availability": "https://schema.org/InStock", "url": STORE},
         "screenshot": [SITE + shot_url(code, s) for s in [HERO] + SHOTS],
         "publisher": {"@id": SITE + "/#organization"},
         "author": {"@id": SITE + "/#organization"}},
        {"@type": "WebPage", "@id": abs_url(code) + "#webpage", "url": abs_url(code),
         "name": title, "description": desc, "inLanguage": BY_CODE[code][3],
         "dateModified": MODIFIED, "about": {"@id": SITE + "/aes-vault/#software"},
         "mainEntity": {"@id": SITE + "/aes-vault/#software"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "AES Vault", "item": abs_url("en")},
        ]},
        {"@type": "HowTo", "@id": abs_url(code) + "#how-to",
         "name": t["steps_h"], "inLanguage": BY_CODE[code][3],
         "step": [{"@type": "HowToStep", "position": n, "name": s["t"], "text": s["d"]}
                  for n, s in enumerate(t["steps"], 1)]},
        {"@type": "FAQPage", "@id": abs_url(code) + "#faq",
         "inLanguage": BY_CODE[code][3],
         "mainEntity": [{"@type": "Question", "name": f["q"],
                         "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                        for f in t["faqs"]]},
    ]
    if code != "en":
        graph[3]["itemListElement"].append(
            {"@type": "ListItem", "position": 3,
             "name": "AES Vault (%s)" % code, "item": abs_url(code)})
    return json.dumps({"@context": "https://schema.org", "@graph": graph},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# ---------------------------------------------------------------- sections

def eyebrow(icon, text):
    return ('<span class="badge bg-primary-subtle text-primary border border-primary-subtle '
            'rounded-pill px-3 py-2 fw-semibold mb-2"><i class="bi %s me-1" aria-hidden="true">'
            '</i> %s</span>' % (icon, E(text)))


def section_head(icon, eb, h, sub):
    return """      <div class="text-center mx-auto mb-5 av-narrow">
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
    """The descriptor of the localized store title ("File Encryption & Folder Lock").

    Each language's title was written for that market's Store searches, so
    the hero shows it rather than a second, invented one.
    """
    title = lst["title"]
    for sep in (" - ", " – ", ": ", "："):
        if title.startswith("AES Vault" + sep):
            return title[len("AES Vault" + sep):]
    return lst["kind"]


def check_items(rows, indent="              "):
    return "\n".join(
        '%s<li><i class="bi bi-check2-circle" aria-hidden="true"></i><span>%s</span></li>'
        % (indent, E(r)) for r in rows)


def render_price(t, lst, centred=False):
    return ('<p class="av-price mt-3 mb-0%s"><a class="av-price-tag" href="#pricing">'
            '<i class="bi bi-gift-fill me-1" aria-hidden="true"></i>%s</a>'
            '<span>%s</span></p>'
            % (" justify-content-center" if centred else "", E(lst["trial"]), E(t["price_line"])))


def cta_strip(t, lst):
    """The store button again, where a reader who is convinced looks for it."""
    return """      <div class="av-cta-strip d-flex flex-column flex-md-row align-items-center justify-content-center gap-3 mt-5">
        %s
        %s
      </div>
""" % (store_button(t), render_price(t, lst).replace(" mt-3", ""))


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
            <span class="av-hero-icon">
              <img src="%(icon)s" alt="" decoding="async" width="256" height="256">
            </span>
            <span>
              <span class="d-block av-hero-kind">%(kind)s</span>
              <span class="d-block small text-secondary">
                <i class="bi bi-microsoft me-1" aria-hidden="true"></i>Microsoft Store &middot; Windows 10 &amp; 11
              </span>
            </span>
          </div>

          <h1 class="hero-title mb-3"><span class="d-block">AES Vault</span> <span class="d-block av-hero-tagline">%(h1)s</span></h1>
          <p class="lead text-secondary mb-4 pe-lg-4 fs-5">%(lead)s</p>

          <div class="d-flex flex-wrap gap-3 align-items-center">
            %(store)s
            <a href="#screenshots" class="btn btn-dhin-outline btn-lg rounded-pill px-4">
              <i class="bi bi-images me-2" aria-hidden="true"></i> %(cta_see)s
            </a>
          </div>
          %(price)s

          <div class="av-badge-row pt-4 mt-2">
%(badges)s
          </div>
        </div>

        <div class="col-lg-6">
          <div class="position-relative">
            <div class="position-absolute top-50 start-50 translate-middle w-100 h-100 rounded-circle bg-primary opacity-25 blur-3xl glow-aura-blue" aria-hidden="true"></div>
            <div class="av-window position-relative">
              <img src="%(hero)s" alt="%(hero_alt)s" decoding="async" fetchpriority="high" width="%(w)d" height="%(h)d">
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
""" % dict(icon=ICON_WEBP, kind=E(store_kind(lst)),
           h1=E(lst["line1"] + " " + lst["line2"]), lead=E(lst["short"]),
           store=store_button(t), cta_see=E(t["shots"]), price=render_price(t, lst),
           badges=badges, hero=shot_url(code, HERO), hero_alt=E(lst["captions"][0]),
           w=SHOT_W, h=SHOT_H)


def render_glance(t, lst):
    """One definition paragraph and the key facts, as a description list.

    Written to be quoted: search snippets and AI answers lift a page's own
    plain statement of what a thing is, what it costs and what it needs far
    more readily than they assemble one from marketing copy. The definition is
    the store description's second paragraph, already keyword-tuned per market.
    """
    facts = "\n".join(
        '            <div class="av-fact"><dt>%s</dt><dd>%s</dd></div>' % (E(k), E(v))
        for k, v in t["glance"])
    return """  <!-- At a glance -->
  <section class="py-5 border-top border-secondary-subtle" id="at-a-glance">
    <div class="container py-3">
      <div class="row justify-content-center">
        <div class="col-lg-10">
          <h2 class="h3 text-white fw-bold mb-3"><i class="bi bi-info-circle text-primary me-2" aria-hidden="true"></i>%s</h2>
          <p class="av-glance-def mb-4">%s</p>
          <dl class="av-facts card card-glass border border-secondary-subtle overflow-hidden">
%s
          </dl>
        </div>
      </div>
    </div>
  </section>
""" % (E(t["glance_h"]), E(lst["description"][1]), facts)


def render_howto(t, lst):
    """Why Windows alone can't do it, then password-protecting a folder in three steps."""
    steps = []
    for n, s in enumerate(t["steps"], 1):
        steps.append("""        <div class="col-md-4">
          <div class="card card-glass h-100 p-4">
            <div class="d-flex align-items-center gap-3 mb-2">
              <div class="av-step">%d</div>
              <h3 class="h6 text-white fw-bold mb-0">%s</h3>
            </div>
            <p class="text-secondary small mb-0">%s</p>
          </div>
        </div>""" % (n, E(s["t"]), E(s["d"])))
    return """  <!-- Password-protect a folder in three steps -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="password-protect-folder">
    <div class="container py-4">
%s
      <div class="card card-glass av-notice p-4 mb-5 mx-auto av-narrow">
        <h3 class="h6 fw-bold av-notice-head mb-2"><i class="bi bi-info-circle me-2" aria-hidden="true"></i>%s</h3>
        <p class="text-light mb-0">%s</p>
      </div>
      <div class="row g-4">
%s
      </div>
%s    </div>
  </section>
""" % (section_head("bi-lock", t["steps_eb"], t["steps_h"], t["steps_sub"]),
       E(t["notice_h"]), E(t["notice"]), "\n".join(steps),
       cta_strip(t, lst))


def render_overview(lst):
    """Store slide 2 as real text: everything in one app."""
    ov = lst["overview"]
    tiles = []
    for key, name, what in ov["tiles"]:
        tiles.append("""        <div class="col-xl-3 col-lg-4 col-md-6">
          <div class="card card-glass h-100 p-4 pillar-card border border-secondary-subtle">
            <div class="d-flex align-items-center gap-3 mb-2">
              <span class="av-icon-box av-icon-box-sm"><i class="bi %s" aria-hidden="true"></i></span>
              <h3 class="h6 text-white fw-bold mb-0">%s</h3>
            </div>
            <p class="text-secondary small mb-0">%s</p>
          </div>
        </div>""" % (TILE_ICONS.get(key, "bi-check2-circle"), E(name), E(what)))
    return """  <!-- Overview -->
  <section class="py-5" id="overview">
    <div class="container py-4">
%s
      <div class="row g-4 justify-content-center">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-grid-3x3-gap", "AES Vault", ov["title"], ov["sub"]), "\n".join(tiles))


def _shot_card(code, slug, icon, kicker, title, points, alt):
    pts = "".join('<li><i class="bi bi-check2" aria-hidden="true"></i><span>%s</span></li>'
                  % E(p) for p in points)
    return """        <div class="col-md-6">
          <figure class="card card-glass av-shot h-100">
            <img src="%s" alt="%s" loading="lazy" decoding="async" width="%d" height="%d">
            <figcaption>
              <div class="av-shot-kicker"><i class="bi %s me-1" aria-hidden="true"></i>%s</div>
              <h3 class="av-shot-title">%s</h3>
              %s
            </figcaption>
          </figure>
        </div>""" % (shot_url(code, slug), E(alt), SHOT_W, SHOT_H, icon, E(kicker), E(title),
                     "<ul>%s</ul>" % pts if pts else "")


def render_gallery(code, t, lst):
    cards = []
    for i, (slug, icon) in enumerate(zip(SHOTS, SHOT_ICONS)):
        shot = lst["shots"][i]
        cards.append(_shot_card(code, slug, icon, shot["kicker"], shot["title"],
                                shot["points"], lst["captions"][i + 2]))
    return """  <!-- Screenshots -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="screenshots">
    <div class="container py-4">
%s
      <div class="row g-4 justify-content-center">
%s
      </div>
%s    </div>
  </section>
""" % (section_head("bi-images", t["shots"], t["shots_h"], ""), "\n".join(cards),
       cta_strip(t, lst))


def render_pricing(t, lst):
    """A 15-day trial with every feature, then one purchase; decrypting never stops.

    No price: the Store sets it per market and runs sales.
    """
    up_head, up_body = split_head(lst["description"][P_UPGRADE])
    return """  <!-- Pricing -->
  <section class="py-5" id="pricing">
    <div class="container py-4">
%s
      <div class="row justify-content-center g-4">
        <div class="col-md-6 col-lg-5">
          <div class="card card-glass h-100 p-4 p-lg-5 av-plan av-plan-trial">
            <h3 class="h5 text-white fw-bold mb-1">%s</h3>
            <p class="av-plan-price mb-3">%s</p>
            <div class="av-quota mb-4">
              <span class="av-quota-num">15</span>
              <span class="av-quota-label">%s</span>
            </div>
            <ul class="list-unstyled av-check-list mb-4">
%s
            </ul>
            <div class="mt-auto">%s</div>
          </div>
        </div>
        <div class="col-md-6 col-lg-5">
          <div class="card card-glass h-100 p-4 p-lg-5 av-plan">
            <h3 class="h5 text-white fw-bold mb-1">%s</h3>
            <p class="av-plan-price av-plan-price-sm mb-3">%s</p>
            <div class="av-quota av-quota-full mb-4">
              <span class="av-quota-num"><i class="bi bi-unlock" aria-hidden="true"></i></span>
              <span class="av-quota-label">%s</span>
            </div>
            <ul class="list-unstyled av-check-list mb-0">
%s
            </ul>
          </div>
        </div>
      </div>
      <div class="card card-glass av-notice p-4 mt-4 mx-auto av-narrow">
        <h3 class="av-detail-head mb-2"><i class="bi bi-arrow-up-circle me-2" aria-hidden="true"></i>%s</h3>
        <p class="text-light mb-0">%s</p>
      </div>
      <p class="text-secondary small text-center mx-auto mt-4 mb-0 av-narrow">%s</p>
    </div>
  </section>
""" % (section_head("bi-gift", t["price_eb"], t["price_h"], t["price_sub"]),
       E(t["trial_title"]), E(t["trial_price"]), E(lst["trial_sub"]),
       check_items(t["trial_items"]), store_button(t),
       E(t["full_title"]), E(t["full_price"]), E(t["full_label"]),
       check_items(t["full_items"]), E(up_head),
       E(" ".join(up_body)), E(t["price_fine"]))


def render_compare(t):
    head = "\n".join([
        '                <th scope="col">%s</th>' % E(t["cmp_feature"]),
        '                <th scope="col" class="av-col">AES Vault</th>',
        '                <th scope="col">%s</th>' % E(t["cmp_a"]),
        '                <th scope="col">%s</th>' % E(t["cmp_b"]),
        '                <th scope="col">7-Zip</th>',
    ])
    rows = []
    for marks, row in zip(CMP_MARKS, t["cmp_rows"]):
        cells = ['                  <th scope="row" class="text-white">%s</th>' % E(row[0])]
        for i, (m, cell) in enumerate(zip(marks, row[1:])):
            cells.append('                  <td%s><span class="peer-cell"><i class="bi %s" aria-hidden="true"></i>'
                         '<span class="%s">%s</span></span></td>'
                         % (' class="av-col"' if i == 0 else "", MARK_ICON[m],
                            "text-white fw-semibold" if i == 0 else "text-secondary", E(cell)))
        rows.append("                <tr>\n%s\n                </tr>" % "\n".join(cells))
    return """  <!-- AES Vault vs EFS, BitLocker and 7-Zip -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="compare">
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
      <p class="text-secondary small text-center mx-auto mt-4 mb-2 av-narrow">%s</p>
      <p class="text-secondary small text-center mt-2 mb-0">%s</p>
    </div>
  </section>
""" % (section_head("bi-arrow-left-right", t["cmp_eb"], t["cmp_h"], t["cmp_sub"]),
       head, "\n".join(rows), E(t["cmp_note"]), E(t["cmp_tm"]))


def render_uses(t, lst):
    cards = []
    for icon, c in zip(USE_ICONS, t["use_cards"]):
        cards.append("""        <div class="col-lg-4 col-md-6">
          <div class="card card-glass h-100 p-4 pillar-card border border-secondary-subtle">
            <span class="av-icon-box mb-3"><i class="bi %s" aria-hidden="true"></i></span>
            <h3 class="h6 text-white fw-bold mb-2">%s</h3>
            <p class="text-secondary small mb-0">%s</p>
          </div>
        </div>""" % (icon, E(c["t"]), E(c["d"])))
    return """  <!-- What people lock -->
  <section class="py-5" id="use-cases">
    <div class="container py-4">
%s
      <div class="row g-4">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-stars", t["use_eb"], t["use_h"], ""), "\n".join(cards))


def render_detail(t, lst):
    """The store description's feature blocks, set as cards."""
    cards = []
    for n, icon in DETAIL:
        head, lines = split_head(lst["description"][n])
        cards.append("""        <div class="col-lg-6">
          <div class="card card-glass h-100 p-4 invariant-card">
            <div class="d-flex align-items-center gap-3 mb-3">
              <span class="av-icon-box av-icon-box-sm"><i class="bi %s" aria-hidden="true"></i></span>
              <h3 class="av-detail-head mb-0">%s</h3>
            </div>
            <ul class="list-unstyled av-check-list mb-0">
%s
            </ul>
          </div>
        </div>""" % (icon, E(head), check_items([bullet(l) for l in lines])))
    return """  <!-- In detail -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="security">
    <div class="container py-4">
%s
      <div class="row g-4">
%s
      </div>
    </div>
  </section>
""" % (section_head("bi-shield-lock", t["detail_eb"], t["detail_h"], t["detail_sub"]),
       "\n".join(cards))


def render_privacy(code, t, lst):
    _h, body = split_head(lst["description"][P_PRIVACY])
    return """  <!-- Private by design -->
  <section class="py-5" id="privacy">
    <div class="container py-4">
%s
      <div class="card card-glass p-4 p-md-5 invariant-card">
        <p class="text-white mb-4">%s</p>
        <ul class="list-unstyled av-check-list mb-4">
%s
        </ul>
        <div class="card av-warn p-3 mb-4">
          <p class="text-light small mb-0"><i class="bi bi-exclamation-triangle text-primary me-2" aria-hidden="true"></i>%s</p>
        </div>
        <a class="small" href="%s"><i class="bi bi-shield-check me-1" aria-hidden="true"></i>%s</a>
      </div>
    </div>
  </section>
""" % (section_head("bi-incognito", t["priv_eb"], t["priv_h"], ""),
       E(" ".join(body)), check_items(t["priv_items"], "          "),
       E(t["priv_warn"]), PRIVACY, E(privacy_label(code, t)))


def render_features(t, lst):
    feats = lst["features"]
    half = (len(feats) + 1) // 2
    cols = []
    for chunk in (feats[:half], feats[half:]):
        cols.append("""          <div class="col-md-6">
            <ul class="list-unstyled av-check-list mb-0">
%s
            </ul>
          </div>""" % check_items(chunk))
    return """  <!-- Every feature -->
  <section class="py-5 bg-dark border-top border-bottom border-secondary-subtle" id="features">
    <div class="container py-4">
      <div class="card card-glass p-4 p-md-5 border border-primary border-opacity-25">
        <h2 class="h4 text-white fw-bold mb-4"><i class="bi bi-list-check text-primary me-2" aria-hidden="true"></i>%s</h2>
        <div class="row g-3">
%s
        </div>
      </div>
    </div>
  </section>
""" % (E(t["feat_h"]), "\n".join(cols))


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
              <div id="faq%d" class="accordion-collapse collapse%s" aria-labelledby="faq%dHeading" data-bs-parent="#aesVaultFaqAccordion">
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
          <div class="accordion accordion-flush" id="aesVaultFaqAccordion">
%s
          </div>
        </div>
      </div>
    </div>
  </section>
""" % (section_head("bi-question-circle", t["faq_eb"], t["faq_h"], ""), "\n".join(items))


def render_final(code, t, lst):
    return """  <!-- Final CTA -->
  <section class="py-5">
    <div class="container py-4">
      <div class="card card-glass p-5 text-center border-0 position-relative overflow-hidden" style="background: linear-gradient(135deg, rgba(47,85,224,0.32) 0%%, rgba(255,200,61,0.08) 100%%);">
        <div class="av-narrow mx-auto position-relative" style="z-index: 2;">
          <div class="mx-auto mb-3" style="width: 90px; height: 90px;">
            <img src="%s" alt="AES Vault Icon" class="w-100 h-100 object-fit-contain" loading="lazy" decoding="async" width="256" height="256">
          </div>
          <h2 class="display-6 fw-bold text-white mb-3">%s</h2>
          <p class="text-secondary fs-5 mb-4">%s</p>
          <div class="d-flex justify-content-center">
            %s
          </div>
          %s
          <p class="small mt-4 mb-0"><a href="%s"><i class="bi bi-shield-check me-1" aria-hidden="true"></i>%s</a></p>
        </div>
      </div>
    </div>
  </section>
""" % (ICON_WEBP, E(lst["line1"] + " " + lst["line2"]), E(lst["description"][-1]),
       store_button(t), render_price(t, lst, True), PRIVACY, E(privacy_label(code, t)))


def build(code):
    t = dict(S["en"])
    t.update(S.get(code, {}))
    lst = LISTING[code]
    _c, _label, direction, hl, og = BY_CODE[code]
    title = t["seo_title"]
    desc = t["seo_desc"]

    og_alts = "\n".join('  <meta property="og:locale:alternate" content="%s">' % o
                        for c2, _l, _d, _h, o in built_langs() if c2 != code)

    body = "\n".join([
        render_hero(code, t, lst),
        # What it is and what it costs, stated plainly; then the question most
        # visitors search for (how do I put a password on a folder?); then
        # what the app does and looks like; the trial; the honest comparison
        # with what Windows already has; what people lock; the security
        # detail, privacy and the FAQ.
        render_glance(t, lst),
        render_howto(t, lst),
        render_overview(lst),
        render_gallery(code, t, lst),
        render_pricing(t, lst),
        render_compare(t),
        render_uses(t, lst),
        render_detail(t, lst),
        render_privacy(code, t, lst),
        render_features(t, lst),
        render_faq(t),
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
<!-- Navigation Bar (independent AES Vault tree) -->
{navbar}
<main id="main">

{body}
</main>
{footer}
  <!-- Bootstrap 5.3 JS Bundle -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>
  <script src="/assets/js/nav.js"></script>

  <!-- BEGIN generated UX block -->
  <div class="install-bar" role="complementary" aria-label="AES Vault">
    <img src="{icon}" alt="" width="42" height="42" loading="lazy" decoding="async">
    <div class="install-bar-text">
      <div class="install-bar-title">AES Vault</div>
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
    d = lst["description"]
    if len(d) != 11:
        problems.append("description has %d paragraphs, expected 11" % len(d))
    else:
        problems += ["description paragraph %d has no heading line" % n
                     for n in [n for n, _i in DETAIL] + [P_PRIVACY, P_UPGRADE] if "\n" not in d[n]]
    for key, n in (("cmp_rows", len(CMP_MARKS)), ("steps", 3), ("use_cards", len(USE_ICONS)),
                   ("glance", 9), ("trial_items", 5), ("full_items", 4), ("priv_items", 4),
                   ("faqs", 14)):
        if len(t[key]) != n:
            problems.append("%s has %d items, expected %d" % (key, len(t[key]), n))
    if any(len(r) != 5 for r in t["cmp_rows"]):
        problems.append("a cmp_rows row does not have 5 cells")
    if len(lst["shots"]) != len(SHOTS) or len(lst["captions"]) != 10:
        problems.append("listing shots/captions do not match the gallery slides")
    if len(lst["overview"]["tiles"]) != 10 or len(lst["chips"]) != 4:
        problems.append("slide text no longer has 10 tiles and 4 hero chips")
    missing = [k for k in S["en"] if k not in S.get(code, {})] if code != "en" else []
    if missing:
        problems.append("untranslated keys: %s" % ", ".join(missing))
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
    print("  AES Vault: %d locale pages" % len(built_langs()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
