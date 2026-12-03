#!/usr/bin/env python3
"""
Generate the studio's own pages - Home, Apps, About, Contact - in every
root language.

Until 2026-12 the site had one hand-written English copy of each, and the app
catalog lived in a navbar "Our Apps" dropdown that had grown to 17 apps, each
with a submenu of up to 50 languages: thousands of links in every page's
<nav>, unusable on a phone and invisible to anyone who did not open it. The
catalog is now a page of its own, /apps/, with search and filters, and the
navbar carries a single "Apps" link (tools/build-nav-apps.py puts it on every
other page).

  English  /             /apps/          /about.html          /contact.html
  xx       /xx/          /xx/apps/       /xx/about.html       /xx/contact.html

Copy lives in tools/root-strings/<code>.json, one file per language. en.json is
the reference: a language file missing any of its keys fails the build rather
than shipping half-English pages. App names are brands and stay as they are;
each app's descriptor and one-line pitch are translated in the same file, so
the catalog reads in one voice and one length in every language.

"Details" links go to the app's own page in the reader's language when that
page exists and is indexable, else to the app's English page. The language
count on each card is read from the app's tree, so it cannot drift.

These pages write their own SEO block (canonical, full hreflang cluster,
schema), which build-seo.py leaves alone but still lists in sitemap.xml. The
analytics/consent head block, skip link and back-to-top control are added by
the cross-cutting passes, like everywhere else.

Run:  python tools/build-root.py      (build-all.py runs it with the generators)
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
STR_DIR = os.path.join(TOOLS, "root-strings")
SITE = "https://www.dhinovatech.com"
MODIFIED = "2026-12-01"
E = html.escape

# (code, native name, dir, hreflang, og locale)
LANGS = [
    ("en", "English", "ltr", "en", "en_US"),
    ("de", "Deutsch", "ltr", "de", "de_DE"),
    ("fr", "Français", "ltr", "fr", "fr_FR"),
    ("es", "Español", "ltr", "es", "es_ES"),
    ("it", "Italiano", "ltr", "it", "it_IT"),
    ("pt", "Português (Brasil)", "ltr", "pt-BR", "pt_BR"),
    ("nl", "Nederlands", "ltr", "nl", "nl_NL"),
    ("pl", "Polski", "ltr", "pl", "pl_PL"),
    ("cs", "Čeština", "ltr", "cs", "cs_CZ"),
    ("ro", "Română", "ltr", "ro", "ro_RO"),
    ("hu", "Magyar", "ltr", "hu", "hu_HU"),
    ("sv", "Svenska", "ltr", "sv", "sv_SE"),
    ("da", "Dansk", "ltr", "da", "da_DK"),
    ("nb", "Norsk bokmål", "ltr", "nb", "nb_NO"),
    ("fi", "Suomi", "ltr", "fi", "fi_FI"),
    ("uk", "Українська", "ltr", "uk", "uk_UA"),
    ("ru", "Русский", "ltr", "ru", "ru_RU"),
    ("tr", "Türkçe", "ltr", "tr", "tr_TR"),
    ("ja", "日本語", "ltr", "ja", "ja_JP"),
    ("ko", "한국어", "ltr", "ko", "ko_KR"),
    ("zh", "简体中文", "ltr", "zh-Hans", "zh_CN"),
    ("zh-tw", "繁體中文", "ltr", "zh-Hant", "zh_TW"),
    ("id", "Bahasa Indonesia", "ltr", "id", "id_ID"),
    ("ms", "Bahasa Melayu", "ltr", "ms", "ms_MY"),
    ("fil", "Filipino", "ltr", "fil", "fil_PH"),
    ("vi", "Tiếng Việt", "ltr", "vi", "vi_VN"),
    ("th", "ไทย", "ltr", "th", "th_TH"),
    ("hi", "हिन्दी", "ltr", "hi", "hi_IN"),
    ("ar", "العربية", "rtl", "ar", "ar_AR"),
    ("he", "עברית", "rtl", "he", "he_IL"),
]
BY_CODE = {row[0]: row for row in LANGS}
CODES = [row[0] for row in LANGS]

# Folder names the app trees use for a root language, in order of preference.
APP_LOCALE_ALIASES = {"fil": ["fil", "tl"], "nb": ["nb", "no"], "zh-tw": ["zh-tw", "zh-hk"]}

CATS = [
    ("photos", "bi-images"),
    ("productivity", "bi-briefcase"),
    ("security", "bi-shield-lock"),
    ("games", "bi-controller"),
    ("wellbeing", "bi-heart-pulse"),
    ("finance", "bi-calculator"),
]
CAT_ICON = dict(CATS)

MS = "https://apps.microsoft.com/detail/"
PLAY = "https://play.google.com/store/apps/details?id="

# The catalog, in the order it is shown inside each category.
#   price: free | freemium (free + optional Pro) | trial | None (not shown)
APPS = [
    dict(key="smart-photos", dir="smart-photos", name="Smart Photos", icon="smart-photos-icon",
         cat="photos", os="windows", store=MS + "9N1J0MC0V89G", price="freemium",
         schema="MultimediaApplication"),
    dict(key="keepone", dir="KeepOne", name="KeepOne", icon="keepone-icon",
         cat="photos", os="windows", store=MS + "9PP2PKFG978L", price="free",
         schema="UtilitiesApplication"),
    dict(key="datewise", dir="datewise", name="Datewise", icon="datewise-icon",
         cat="photos", os="windows", store=MS + "9P8L8MCC99LB", price="freemium",
         schema="UtilitiesApplication"),
    dict(key="sortwise", dir="Sortwise", name="Sortwise", icon="sortwise-icon",
         cat="photos", os="windows", store=MS + "9NSTWXHBQBJ0", price="freemium",
         schema="UtilitiesApplication"),
    dict(key="stow", dir="stow", name="Stow", icon="stow-icon",
         cat="photos", os="windows", store=MS + "9NHBR7SW2TZ0", price=None,
         schema="UtilitiesApplication"),
    dict(key="steptell", dir="steptell", name="Steptell", icon="steptell-icon",
         cat="productivity", os="windows", store=MS + "9MWWT8XPVF5K", price="free",
         schema="BusinessApplication"),
    dict(key="pubmaker", dir="pubmaker", name="PubMaker", icon="pubmaker-icon",
         cat="productivity", os="windows", store=MS + "9NXH5KK1JGTW", price="freemium",
         schema="DesignApplication"),
    dict(key="plantell", dir="plantell", name="PlanTell", icon="plantell-icon",
         cat="productivity", os="windows", store=MS + "9NMB4ND1JF0J", price="freemium",
         schema="BusinessApplication"),
    dict(key="aes-vault", dir="aes-vault", name="AES Vault", icon="aes-vault-icon",
         cat="security", os="windows", store=MS + "9N8XWF00VRNJ", price="trial",
         schema="SecurityApplication"),
    dict(key="notelock", dir="notelock", name="Notelock", icon="notelock-icon",
         cat="security", os="windows", store=MS + "9NRQLDJ9ZFCM", price="trial",
         schema="SecurityApplication"),
    dict(key="crownwise", dir="crownwise", name="Crownwise", icon="crownwise-icon",
         cat="games", os="windows", store=MS + "9P8JFJRPF7WK", price="freemium", no_ads=True,
         schema="GameApplication"),
    dict(key="blockzen", dir="blockzen", name="Blockzen", icon="blockzen-icon",
         cat="games", os="windows", store=MS + "9MVDR0KHMM89", price="freemium", no_ads=True,
         schema="GameApplication"),
    dict(key="nudge", dir="nudge", name="NudgeInward", icon="nudge-icon",
         cat="wellbeing", os="windows", store=MS + "9MV92P7RLDGB", price="freemium",
         schema="LifestyleApplication"),
    dict(key="slouch-guard", dir="slouch-guard", name="SlouchGuard", icon="slouch-guard-icon",
         cat="wellbeing", os="windows", store=MS + "9NJH1LC3PQ8N", price="freemium",
         schema="HealthApplication"),
    dict(key="glowcompare-windows", dir="glowcompare-windows", name="GlowCompare for Windows",
         icon="glowcompare-icon", cat="wellbeing", os="windows", store=MS + "9N4QM1FDQ1CB",
         price=None, schema="HealthApplication"),
    dict(key="glowcompare", dir="glowcompare", name="GlowCompare", icon="glowcompare-icon",
         cat="wellbeing", os="android", store=PLAY + "com.dhinova.glowcompare", price=None,
         schema="HealthApplication"),
    dict(key="mortgage", dir="mortgage-loan-emi-pro", name="Mortgage Loan EMI Pro",
         icon="mortgage-emi-icon", cat="finance", os="windows", store=MS + "9PFS2J56BJXR",
         price="freemium", schema="FinanceApplication"),
    dict(key="milk", dir="milk-monthly-expense-calendar", name="Milk Monthly Expense Calendar",
         icon="milk-calendar-icon", cat="finance", os="android",
         store=PLAY + "com.dhinova.milkmonthlyexpensecalendar", price=None,
         schema="FinanceApplication"),
]
APP_BY_KEY = {a["key"]: a for a in APPS}
APP_DIRS = {a["dir"] for a in APPS}
FEATURED = ["smart-photos", "crownwise", "plantell", "keepone", "steptell", "aes-vault"]

PAGES = ("home", "apps", "about", "contact")

with open(os.path.join(TOOLS, "image-sizes.json"), encoding="utf-8") as _fh:
    IMG_SIZES = json.load(_fh)

ROOT_NAV_MARK = "<!-- root nav (tools/build-root.py) -->"
FOOTER_BEGIN = "<!-- BEGIN root footer -->"
FOOTER_END = "<!-- END root footer -->"
APPS_LI_BEGIN = "<!-- BEGIN Apps nav link -->"
APPS_LI_END = "<!-- END Apps nav link -->"

BOOTSTRAP_LTR = ('<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" '
                 'rel="stylesheet" integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH" '
                 'crossorigin="anonymous">')
BOOTSTRAP_RTL = ('<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.rtl.min.css" '
                 'rel="stylesheet" integrity="sha384-dpuaG1suU0eT09tx5plTaGMLBsfDLzUCCUXOY2j/LSvXYuG6Bqs43ALlhIqAJVRb" '
                 'crossorigin="anonymous">')


# ------------------------------------------------------------------ strings
def load_strings():
    out = {}
    for code in CODES:
        path = os.path.join(STR_DIR, code + ".json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                out[code] = json.load(fh)
    return out


S = load_strings()


def built_codes():
    return [c for c in CODES if c in S]


def check(code, t):
    en = S["en"]
    problems = [k for k in en if k not in t]
    problems += ["apps." + k for k in en["apps"] if k not in t.get("apps", {})]
    for k in ("faq", "tips"):
        if k in t and len(t[k]) != len(en[k]):
            problems.append("%s has %d items, expected %d" % (k, len(t[k]), len(en[k])))
    for k, v in t.get("apps", {}).items():
        if len(v) != 2:
            problems.append("apps.%s must be [descriptor, pitch]" % k)
    if problems:
        raise SystemExit("root-strings/%s.json: missing or malformed: %s" % (code, ", ".join(problems)))


def fmt(s, n):
    return s.replace("{n}", str(n))


# --------------------------------------------------------------------- urls
def page_url(code, page):
    pre = "/" if code == "en" else "/%s/" % code
    return {"home": pre, "apps": pre + "apps/", "about": pre + "about.html",
            "contact": pre + "contact.html"}[page]


def page_file(code, page):
    rel = page_url(code, page).lstrip("/")
    if rel == "" or rel.endswith("/"):
        rel += "index.html"
    return os.path.join(ROOT, *rel.split("/"))


def abs_url(code, page):
    return SITE + page_url(code, page)


def _indexable(path):
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as fh:
        return 'content="noindex' not in fh.read()


def app_url(app, code):
    """The app's page in this language when it exists and is indexed, else its English page."""
    if code != "en":
        for c in APP_LOCALE_ALIASES.get(code, [code]):
            if _indexable(os.path.join(ROOT, app["dir"], c, "index.html")):
                return "/%s/%s/" % (app["dir"], c)
    return "/%s/" % app["dir"]


def app_lang_count(app):
    base = os.path.join(ROOT, app["dir"])
    n = 1
    for d in os.listdir(base):
        if _indexable(os.path.join(base, d, "index.html")):
            n += 1
    return n


def store_url(app, code):
    url = app["store"]
    if "play.google.com" in url and code != "en":
        url += "&hl=" + BY_CODE[code][3].replace("-", "_")
    return url


def icon(app):
    return "/assets/images/%s.webp" % app["icon"]


def size(name, fallback=(256, 256)):
    return tuple(IMG_SIZES.get(name, fallback))


# --------------------------------------------------------- page-language map
def root_locale(lang):
    """Map an <html lang> value from anywhere on the site to a root language."""
    lang = (lang or "en").strip()
    low = lang.lower()
    if low in ("zh-hant", "zh-tw", "zh-hk", "zh-mo") or low.startswith("zh-hant"):
        cand = "zh-tw"
    elif low.startswith("zh"):
        cand = "zh"
    elif low in ("tl", "fil"):
        cand = "fil"
    elif low in ("no", "nb", "nn"):
        cand = "nb"
    else:
        cand = low.split("-")[0]
    return cand if cand in S else "en"


def apps_nav_li(code, active=False, indent="          ", current="page"):
    """The single "Apps" item every navbar carries. Shared with build-nav-apps.py.

    On the catalog itself the link is the current page; on an app's own page
    it is the current section, so it is highlighted with aria-current="true".
    """
    t = tr(code)
    return ('%s\n%s<li class="nav-item">\n'
            '%s  <a class="nav-link nav-link-custom%s" href="%s"%s>'
            '<i class="bi bi-grid-3x3-gap-fill me-1" aria-hidden="true"></i>%s'
            '<span class="nav-count" aria-hidden="true">%d</span></a>\n'
            '%s</li>\n%s%s') % (
        APPS_LI_BEGIN, indent, indent, " active" if active else "",
        page_url(code, "apps"), ' aria-current="%s"' % current if active else "",
        E(t["nav_apps"]), len(APPS), indent, indent, APPS_LI_END)


def tr(code):
    t = dict(S["en"])
    t.update(S.get(code, {}))
    apps = dict(S["en"]["apps"])
    apps.update(S.get(code, {}).get("apps", {}))
    t["apps"] = apps
    return t


# ------------------------------------------------------------------- chrome
def lang_menu(code, page):
    items = []
    for c in built_codes():
        _c, label, _d, hl, _og = BY_CODE[c]
        cur = c == code
        items.append(
            '<li><a class="dropdown-item py-1%s" href="%s" hreflang="%s" lang="%s"%s>%s</a></li>'
            % (" active fw-semibold" if cur else "", page_url(c, page), hl, hl,
               ' aria-current="true"' if cur else "", E(label)))
    return "\n              ".join(items)


def navbar(code, page, t):
    def item(p, label):
        cur = p == page
        return ('<li class="nav-item">\n            <a class="nav-link nav-link-custom%s" href="%s"%s>%s</a>\n          </li>'
                % (" active" if cur else "", page_url(code, p),
                   ' aria-current="page"' if cur else "", E(label)))
    cta = ""
    if page != "apps":
        cta = """
          <li class="nav-item ms-lg-2 mt-3 mt-lg-0">
            <a href="%s" class="btn btn-dhin-primary btn-sm rounded-pill px-4"><i class="bi bi-grid-3x3-gap-fill me-2" aria-hidden="true"></i>%s</a>
          </li>""" % (page_url(code, "apps"), E(t["nav_cta"]))
    return """  %s
  <nav class="navbar navbar-expand-lg navbar-dhin sticky-top py-3">
    <div class="container">
      <a class="navbar-brand d-flex align-items-center gap-2" href="%s">
        <img src="/assets/images/LogoWithText.webp" alt="Dhinovatech" class="brand-logo-with-text-img" decoding="async" width="512" height="82">
      </a>
      <button class="navbar-toggler border-0 text-white" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="%s">
        <i class="bi bi-list fs-2" aria-hidden="true"></i>
      </button>
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav ms-auto align-items-lg-center">
          %s
          %s
          %s
          %s
          <li class="nav-item dropdown ms-lg-1">
            <button class="nav-link nav-link-custom dropdown-toggle lang-toggle" type="button" id="langMenu" data-bs-toggle="dropdown" aria-expanded="false" aria-label="%s: %s">
              <i class="bi bi-globe2 me-1" aria-hidden="true"></i><span>%s</span>
            </button>
            <ul class="dropdown-menu dropdown-menu-dark dropdown-menu-end border-secondary shadow-lg lang-menu" aria-labelledby="langMenu">
              %s
            </ul>
          </li>%s
        </ul>
      </div>
    </div>
  </nav>""" % (ROOT_NAV_MARK, page_url(code, "home"), E(t["nav_toggle"]),
               item("home", t["nav_home"]),
               apps_nav_li(code, page == "apps").replace("\n", "\n          ").rstrip(),
               item("about", t["nav_about"]), item("contact", t["nav_contact"]),
               E(t["lang_label"]), E(BY_CODE[code][1]), E(BY_CODE[code][1]),
               lang_menu(code, page), cta)


def footer(code, t, current=None, privacy=None):
    """The localized footer. Shared with build-nav-apps.py, which puts it on
    every app page too: `current` is the app directory to highlight and
    `privacy` an extra (href, label) for that app's own privacy policy."""
    apps = "\n".join(
        '            <li><a href="%s" class="footer-link%s"%s>%s</a></li>'
        % (app_url(a, code), " text-primary fw-semibold" if a["dir"] == current else "",
           ' aria-current="true"' if a["dir"] == current else "", E(a["name"]))
        for a in APPS)
    extra = ""
    if privacy:
        extra = ('\n          <p class="small mt-2 mb-0"><a href="%s" class="footer-link">'
                 '<i class="bi bi-shield-check me-2 text-info" aria-hidden="true"></i>%s</a></p>'
                 % (E(privacy[0]), E(privacy[1])))
    studio = "\n".join(
        '            <li><a href="%s" class="footer-link">%s</a></li>' % (href, E(label))
        for href, label in [(page_url(code, "home"), t["nav_home"]),
                            (page_url(code, "apps"), t["footer_all_apps"]),
                            (page_url(code, "about"), t["nav_about"]),
                            (page_url(code, "contact"), t["nav_contact"]),
                            ("/privacy.html", t["footer_privacy"]),
                            ("/terms.html", t["footer_terms"])])
    return """%s
  <footer class="footer-dhin">
    <div class="container">
      <div class="row gy-4 mb-5">
        <div class="col-lg-4">
          <a class="d-inline-flex align-items-center gap-2 mb-3" href="%s">
            <img src="/assets/images/LogoWithText.webp" alt="Dhinovatech" class="brand-logo-with-text-img" loading="lazy" decoding="async" width="512" height="82">
          </a>
          <p class="text-secondary small pe-lg-4">%s</p>
          <div class="d-flex gap-3 fs-5">
            <a href="%s" class="footer-link" aria-label="%s"><i class="bi bi-microsoft" aria-hidden="true"></i></a>
            <a href="%s" class="footer-link" aria-label="%s"><i class="bi bi-google-play" aria-hidden="true"></i></a>
            <a href="mailto:support@dhinovatech.com" class="footer-link" aria-label="support@dhinovatech.com"><i class="bi bi-envelope-fill" aria-hidden="true"></i></a>
          </div>
        </div>
        <div class="col-lg-2 col-6">
          <h2 class="h6 text-white fw-bold mb-3">%s</h2>
          <ul class="list-unstyled small d-flex flex-column gap-2 mb-0">
%s
          </ul>
        </div>
        <div class="col-lg-3 col-6">
          <h2 class="h6 text-white fw-bold mb-3">%s</h2>
          <ul class="list-unstyled small footer-app-list mb-0">
%s
          </ul>
        </div>
        <div class="col-lg-3">
          <h2 class="h6 text-white fw-bold mb-3">%s</h2>
          <a href="mailto:support@dhinovatech.com" class="text-info fw-semibold text-decoration-none d-block mb-2">support@dhinovatech.com</a>
          <p class="text-secondary small mb-0">%s</p>%s
        </div>
      </div>
      <div class="pt-4 border-top border-secondary-subtle d-flex flex-column flex-sm-row justify-content-between align-items-center gap-2 small text-secondary">
        <p class="mb-0">&copy; 2026 Dhinovatech. %s</p>
        <p class="mb-0"><i class="bi bi-globe2 me-1" aria-hidden="true"></i>%s</p>
      </div>
    </div>
  </footer>
%s""" % (FOOTER_BEGIN, page_url(code, "home"), E(t["footer_blurb"]),
         page_url(code, "apps") + "#cat-photos", E(t["store_ms"]),
         page_url(code, "apps") + "#cat-wellbeing", E(t["store_play"]),
         E(t["footer_studio"]), studio, E(t["footer_apps"]), apps,
         E(t["footer_support"]), E(t["footer_reply"]), extra, E(t["footer_rights"]),
         E(BY_CODE[code][1]), FOOTER_END)


# -------------------------------------------------------------------- pieces
def eyebrow(icon_cls, text):
    return ('<span class="badge bg-info-subtle text-info border border-info-subtle rounded-pill '
            'px-3 py-2 fw-semibold mb-3"><i class="bi %s me-1" aria-hidden="true"></i> %s</span>'
            % (icon_cls, E(text)))


def section_head(icon_cls, eb, h, sub, hid=None):
    return """      <div class="text-center mx-auto mb-5 root-narrow">
        %s
        <h2 class="display-6 fw-bold text-white"%s>%s</h2>
        %s
      </div>""" % (eyebrow(icon_cls, eb), ' id="%s"' % hid if hid else "", E(h),
                   '<p class="text-secondary fs-5 mb-0">%s</p>' % E(sub) if sub else "")


def price_label(app, t):
    return {"free": t["price_free"], "freemium": t["price_freemium"],
            "trial": t["price_trial"]}.get(app["price"])


def tile(app, code, t, heading="h3", counts=None):
    kind, blurb = t["apps"][app["key"]]
    en_kind, en_blurb = S["en"]["apps"][app["key"]]
    details = app_url(app, code)
    is_ms = app["os"] == "windows"
    store_name = t["store_ms"] if is_ms else t["store_play"]
    meta = ['<li><i class="bi %s" aria-hidden="true"></i>%s</li>'
            % ("bi-windows" if is_ms else "bi-android2",
               E(t["plat_windows"] if is_ms else t["plat_android"]))]
    p = price_label(app, t)
    if p:
        meta.append('<li class="is-price"><i class="bi bi-tag" aria-hidden="true"></i>%s</li>' % E(p))
    if app.get("no_ads"):
        meta.append('<li><i class="bi bi-slash-circle" aria-hidden="true"></i>%s</li>' % E(t["no_ads"]))
    n = (counts or {}).get(app["key"])
    if n and n > 1:
        meta.append('<li><i class="bi bi-translate" aria-hidden="true"></i>%s</li>' % E(fmt(t["langs_n"], n)))
    search = " ".join([app["name"], kind, blurb, en_kind, t["cat_" + app["cat"]],
                       S["en"]["cat_" + app["cat"]]]).lower()
    w, h = size(app["icon"] + ".webp")
    return """          <article class="app-tile" data-cat="%(cat)s" data-platform="%(os)s" data-search="%(search)s">
            <div class="app-tile-head">
              <img class="app-tile-icon" src="%(icon)s" alt="" width="%(w)d" height="%(h)d" loading="lazy" decoding="async">
              <div class="app-tile-title">
                <%(hx)s class="app-tile-name"><a href="%(details)s">%(name)s</a></%(hx)s>
                <p class="app-tile-kind">%(kind)s</p>
              </div>
            </div>
            <p class="app-tile-blurb">%(blurb)s</p>
            <ul class="app-tile-meta">%(meta)s</ul>
            <div class="app-tile-actions">
              <a class="btn btn-sm btn-dhin-outline rounded-pill px-3" href="%(details)s" aria-label="%(details_l)s: %(name)s">%(details_l)s<i class="bi bi-arrow-right ms-1 flip-rtl" aria-hidden="true"></i></a>
              <a class="btn btn-sm app-tile-store%(play)s" href="%(store)s" target="_blank" rel="noopener" aria-label="%(get_on)s %(store_name)s: %(name)s"><i class="bi %(store_icon)s me-1" aria-hidden="true"></i>%(get)s</a>
            </div>
          </article>""" % dict(
        cat=app["cat"], os=app["os"], search=E(search), icon=icon(app), w=w, h=h, hx=heading,
        details=details, name=E(app["name"]), kind=E(kind), blurb=E(blurb), meta="".join(meta),
        details_l=E(t["details"]), play="" if is_ms else " is-play", store=E(store_url(app, code)),
        get_on=E(t["get_on"]), store_name=E(store_name),
        store_icon="bi-microsoft" if is_ms else "bi-google-play", get=E(t["get"]))


def cta_band(code, t, h, p, primary_page, primary_label, secondary_page=None, secondary_label=None):
    sec = ""
    if secondary_page:
        sec = ('<a href="%s" class="btn btn-dhin-outline btn-lg rounded-pill px-4">%s</a>'
               % (page_url(code, secondary_page), E(secondary_label)))
    return """  <section class="py-5">
    <div class="container py-3">
      <div class="root-cta card-glass text-center mx-auto">
        <h2 class="display-6 fw-bold text-white mb-3">%s</h2>
        <p class="text-secondary fs-5 mb-4 root-narrow mx-auto">%s</p>
        <div class="d-flex flex-wrap justify-content-center gap-3">
          <a href="%s" class="btn btn-dhin-primary btn-lg rounded-pill px-4">%s</a>
          %s
        </div>
      </div>
    </div>
  </section>
""" % (E(h), E(p), page_url(code, primary_page) if not primary_page.startswith("mailto:") else primary_page,
       E(primary_label), sec)


def stores_section(code, t):
    ms_apps = [a for a in APPS if a["os"] == "windows"]
    play_apps = [a for a in APPS if a["os"] == "android"]

    def icons(apps):
        return "".join('<img src="%s" alt="%s" title="%s" width="40" height="40" loading="lazy" decoding="async">'
                       % (icon(a), E(a["name"]), E(a["name"])) for a in apps)
    return """  <section class="py-5 root-band">
    <div class="container py-4">
%s
      <div class="row g-4 justify-content-center">
        <div class="col-md-6 col-lg-5">
          <a class="store-card card-glass h-100" href="%s#cat-photos">
            <span class="store-card-logo"><i class="bi bi-microsoft" aria-hidden="true"></i></span>
            <span class="store-card-name">%s</span>
            <span class="store-card-count">%s · Windows 10 &amp; 11</span>
            <span class="store-card-desc">%s</span>
            <span class="store-card-icons">%s</span>
          </a>
        </div>
        <div class="col-md-6 col-lg-5">
          <a class="store-card card-glass h-100 is-play" href="%s#cat-wellbeing">
            <span class="store-card-logo"><i class="bi bi-google-play" aria-hidden="true"></i></span>
            <span class="store-card-name">%s</span>
            <span class="store-card-count">%s · Android</span>
            <span class="store-card-desc">%s</span>
            <span class="store-card-icons">%s</span>
          </a>
        </div>
      </div>
    </div>
  </section>
""" % (section_head("bi-patch-check", t["stores_eb"], t["stores_h"], t["stores_sub"]),
       page_url(code, "apps"), E(t["store_ms"]), E(fmt(t["n_apps"], len(ms_apps))), E(t["ms_d"]), icons(ms_apps),
       page_url(code, "apps"), E(t["store_play"]),
       E(fmt(t["n_apps"], len(play_apps)) if len(play_apps) != 1 else t["one_app"]), E(t["play_d"]),
       icons(play_apps))


# --------------------------------------------------------------------- pages
def body_home(code, t, counts):
    feat = "\n".join(tile(APP_BY_KEY[k], code, t, counts=counts) for k in FEATURED)
    cats = []
    for cat, ic in CATS:
        apps = [a for a in APPS if a["cat"] == cat]
        icons = "".join('<img src="%s" alt="" width="28" height="28" loading="lazy" decoding="async">' % icon(a)
                        for a in apps)
        cats.append("""        <div class="col-6 col-lg-4">
          <a class="cat-tile card-glass h-100" href="%s#cat-%s">
            <span class="cat-tile-icon"><i class="bi %s" aria-hidden="true"></i></span>
            <span class="cat-tile-name">%s</span>
            <span class="cat-tile-desc">%s</span>
            <span class="cat-tile-foot"><span class="cat-tile-icons">%s</span><span class="cat-tile-count">%s<i class="bi bi-arrow-right ms-1 flip-rtl" aria-hidden="true"></i></span></span>
          </a>
        </div>""" % (page_url(code, "apps"), cat, ic, E(t["cat_" + cat]), E(t["cat_%s_d" % cat]),
                     icons, E(fmt(t["n_apps"], len(apps)))))
    pillars = []
    for i, ic in ((1, "bi-shield-check"), (2, "bi-lightning-charge"), (3, "bi-bullseye")):
        pillars.append("""        <div class="col-md-4">
          <div class="card card-glass h-100 p-4">
            <div class="feature-icon-box"><i class="bi %s" aria-hidden="true"></i></div>
            <h3 class="h5 text-white fw-bold mb-2">%s</h3>
            <p class="text-secondary mb-0">%s</p>
          </div>
        </div>""" % (ic, E(t["p%d_t" % i]), E(t["p%d_d" % i])))
    n_langs = len(built_codes())
    hw, hh = size("dhinovatech-hero.webp", (1200, 670))
    return """  <section class="hero-section root-hero">
    <div class="container">
      <div class="row align-items-center gy-5">
        <div class="col-lg-6">
          %(badge)s
          <h1 class="hero-title mb-4">%(h1a)s <span class="text-gradient">%(h1b)s</span></h1>
          <p class="lead text-secondary mb-4 pe-lg-4 fs-5">%(lead)s</p>
          <div class="d-flex flex-wrap gap-3 align-items-center">
            <a href="%(apps)s" class="btn btn-dhin-primary btn-lg rounded-pill px-4"><i class="bi bi-grid-3x3-gap-fill me-2" aria-hidden="true"></i>%(cta_apps)s</a>
            <a href="%(about)s" class="btn btn-dhin-outline btn-lg rounded-pill px-4">%(cta_about)s</a>
          </div>
          <dl class="root-stats">
            <div><dt>%(stat_apps)s</dt><dd>%(n)d</dd></div>
            <div><dt>%(stat_stores)s</dt><dd>2</dd></div>
            <div><dt>%(stat_langs)s</dt><dd>%(nl)d+</dd></div>
            <div><dt>%(stat_offline)s</dt><dd><i class="bi bi-wifi-off" aria-hidden="true"></i></dd></div>
          </dl>
        </div>
        <div class="col-lg-6 text-center">
          <div class="position-relative d-inline-block">
            <div class="position-absolute top-50 start-50 translate-middle w-100 h-100 rounded-circle bg-info opacity-10 blur-3xl" aria-hidden="true"></div>
            <img src="/assets/images/dhinovatech-hero.webp" alt="%(hero_alt)s" class="img-fluid rounded-4 shadow-lg border border-secondary animated-float root-hero-img" decoding="async" fetchpriority="high" width="%(hw)d" height="%(hh)d">
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="py-5" id="featured">
    <div class="container py-4">
%(feat_head)s
      <div class="app-grid">
%(feat)s
      </div>
      <div class="text-center mt-5">
        <a href="%(apps)s" class="btn btn-dhin-primary btn-lg rounded-pill px-5">%(feat_all)s<i class="bi bi-arrow-right ms-2 flip-rtl" aria-hidden="true"></i></a>
      </div>
    </div>
  </section>

  <section class="py-5 root-band" id="categories">
    <div class="container py-4">
%(cats_head)s
      <div class="row g-3 g-lg-4">
%(cats)s
      </div>
    </div>
  </section>

  <section class="py-5" id="why">
    <div class="container py-4">
%(pillars_head)s
      <div class="row g-4">
%(pillars)s
      </div>
    </div>
  </section>

%(stores)s
%(cta)s""" % dict(
        badge=eyebrow("bi-stars", t["home_badge"]), h1a=E(t["home_h1_a"]), h1b=E(t["home_h1_b"]),
        lead=E(t["home_lead"]), apps=page_url(code, "apps"),
        cta_apps=E(fmt(t["home_cta_apps"], len(APPS))), about=page_url(code, "about"),
        cta_about=E(t["home_cta_about"]), stat_apps=E(t["stat_apps"]), n=len(APPS),
        stat_stores=E(t["stat_stores"]), stat_langs=E(t["stat_langs"]), nl=n_langs,
        stat_offline=E(t["stat_offline"]), hero_alt=E(t["home_h1_a"] + " " + t["home_h1_b"]),
        hw=hw, hh=hh,
        feat_head=section_head("bi-star-fill", t["feat_eb"], t["feat_h"], t["feat_sub"]), feat=feat,
        feat_all=E(t["feat_all"]),
        cats_head=section_head("bi-compass", t["cats_eb"], t["cats_h"], t["cats_sub"]),
        cats="\n".join(cats),
        pillars_head=section_head("bi-heart", t["pillars_eb"], t["pillars_h"], ""),
        pillars="\n".join(pillars), stores=stores_section(code, t),
        cta=cta_band(code, t, t["cta_h"], t["cta_p"], "contact", t["cta_btn"]))


def breadcrumb(code, t, label):
    return ("""          <nav aria-label="breadcrumb" class="root-crumbs">
            <ol class="breadcrumb justify-content-center mb-3">
              <li class="breadcrumb-item"><a href="%s">%s</a></li>
              <li class="breadcrumb-item active" aria-current="page">%s</li>
            </ol>
          </nav>""" % (page_url(code, "home"), E(t["nav_home"]), E(label)))


def body_apps(code, t, counts):
    win = sum(1 for a in APPS if a["os"] == "windows")
    chips = ['<button type="button" class="apps-chip" data-cat="all" aria-pressed="true">%s<span>%d</span></button>'
             % (E(t["filter_all"]), len(APPS))]
    sections = []
    for cat, ic in CATS:
        apps = [a for a in APPS if a["cat"] == cat]
        chips.append('<button type="button" class="apps-chip" data-cat="%s" aria-pressed="false">'
                     '<i class="bi %s" aria-hidden="true"></i>%s<span>%d</span></button>'
                     % (cat, ic, E(t["cat_" + cat]), len(apps)))
        sections.append("""    <section class="apps-cat" id="cat-%(cat)s" data-cat-section="%(cat)s" aria-labelledby="h-%(cat)s">
      <div class="apps-cat-head">
        <span class="apps-cat-icon"><i class="bi %(ic)s" aria-hidden="true"></i></span>
        <div class="flex-grow-1">
          <h2 class="h3 text-white fw-bold mb-1" id="h-%(cat)s">%(name)s</h2>
          <p class="text-secondary mb-0">%(desc)s</p>
        </div>
        <span class="apps-cat-count">%(count)s</span>
      </div>
      <div class="app-grid">
%(tiles)s
      </div>
    </section>""" % dict(cat=cat, ic=ic, name=E(t["cat_" + cat]), desc=E(t["cat_%s_d" % cat]),
                         count=E(fmt(t["n_apps"], len(apps))),
                         tiles="\n".join(tile(a, code, t, counts=counts) for a in apps)))
    faq = []
    for i, (q, a) in enumerate(t["faq"], 1):
        faq.append("""        <div class="accordion-item">
          <h3 class="accordion-header">
            <button class="accordion-button%s" type="button" data-bs-toggle="collapse" data-bs-target="#faq%d" aria-expanded="%s" aria-controls="faq%d">%s</button>
          </h3>
          <div id="faq%d" class="accordion-collapse collapse%s" data-bs-parent="#appsFaq">
            <div class="accordion-body text-secondary">%s</div>
          </div>
        </div>""" % ("" if i == 1 else " collapsed", i, "true" if i == 1 else "false", i, E(q),
                     i, " show" if i == 1 else "", E(a)))
    plat = "".join(
        '<button type="button" class="apps-seg-btn" data-platform="%s" aria-pressed="%s">%s%s</button>'
        % (p, "true" if p == "all" else "false",
           '<i class="bi %s me-1" aria-hidden="true"></i>' % ic if ic else "", E(label))
        for p, ic, label in (("all", "", t["filter_all"]), ("windows", "bi-windows", t["plat_windows"]),
                             ("android", "bi-android2", t["plat_android"])))
    return """  <section class="apps-hero">
    <div class="container text-center">
%(crumbs)s
      %(eb)s
      <h1 class="display-5 fw-bold text-white mb-3">%(h1)s</h1>
      <p class="lead text-secondary fs-5 mx-auto root-narrow mb-4">%(lead)s</p>
      <ul class="apps-hero-facts">
        <li><i class="bi bi-grid-3x3-gap-fill" aria-hidden="true"></i>%(n_all)s</li>
        <li><i class="bi bi-microsoft" aria-hidden="true"></i>%(n_ms)s</li>
        <li><i class="bi bi-google-play" aria-hidden="true"></i>%(n_play)s</li>
      </ul>
    </div>
  </section>

  <div class="apps-toolbar" id="appsToolbar" hidden data-shown-n="%(shown_n)s" data-shown-one="%(shown_one)s">
    <div class="container">
      <div class="apps-toolbar-row">
        <div class="apps-search">
          <i class="bi bi-search" aria-hidden="true"></i>
          <label class="visually-hidden" for="appSearch">%(search_label)s</label>
          <input type="search" id="appSearch" placeholder="%(search_ph)s" autocomplete="off" spellcheck="false" enterkeyhint="search">
          <kbd aria-hidden="true">/</kbd>
        </div>
        <div class="apps-seg" role="group" aria-label="%(filter_platform)s">%(plat)s</div>
      </div>
      <div class="apps-chips" role="group" aria-label="%(filter_cat)s">
        %(chips)s
      </div>
    </div>
  </div>

  <div class="container pb-4" id="catalog">
    <p class="apps-count" id="appsCount" aria-live="polite"></p>
%(sections)s
    <div class="apps-empty card-glass text-center" id="appsEmpty" hidden>
      <i class="bi bi-search fs-1 text-secondary d-block mb-3" aria-hidden="true"></i>
      <p class="fs-5 text-white mb-3">%(no_results)s</p>
      <button type="button" class="btn btn-dhin-outline rounded-pill px-4" id="appsReset">%(reset)s</button>
    </div>
  </div>

  <section class="py-5 root-band" id="faq">
    <div class="container py-4">
%(faq_head)s
      <div class="accordion accordion-flush root-faq mx-auto" id="appsFaq">
%(faq)s
      </div>
    </div>
  </section>

%(cta)s""" % dict(
        crumbs=breadcrumb(code, t, t["nav_apps"]), eb=eyebrow("bi-grid-3x3-gap", t["apps_eb"]),
        h1=E(t["apps_h1"]), lead=E(t["apps_lead"]),
        n_all=E(fmt(t["n_apps"], len(APPS))),
        n_ms=E("%s: %d" % (t["store_ms"], win)), n_play=E("%s: %d" % (t["store_play"], len(APPS) - win)),
        shown_n=E(t["shown_n"]), shown_one=E(t["shown_one"]),
        search_label=E(t["search_label"]), search_ph=E(t["search_ph"]),
        filter_platform=E(t["filter_platform"]), plat=plat, filter_cat=E(t["filter_cat"]),
        chips="\n        ".join(chips), sections="\n\n".join(sections),
        no_results=E(t["no_results"]), reset=E(t["reset"]),
        faq_head=section_head("bi-question-circle", t["faq_eb"], t["faq_h"], ""), faq="\n".join(faq),
        cta=cta_band(code, t, t["apps_cta_h"], t["apps_cta_p"], "contact", t["cta_btn"]))


def body_about(code, t, counts):
    why = []
    for i, ic in ((1, "bi-shield-lock"), (2, "bi-tag"), (3, "bi-translate")):
        why.append("""              <li class="d-flex align-items-start gap-3">
                <span class="about-why-icon"><i class="bi %s" aria-hidden="true"></i></span>
                <div>
                  <h3 class="h6 text-white fw-bold mb-1">%s</h3>
                  <p class="text-secondary small mb-0">%s</p>
                </div>
              </li>""" % (ic, E(t["why%d_t" % i]), E(t["why%d_d" % i])))
    lw, lh = size("BiggerLogo.webp", (900, 600))
    return """  <section class="hero-section text-center root-hero-sm">
    <div class="container">
%(crumbs)s
      %(badge)s
      <h1 class="display-5 fw-bold text-white mb-3">%(h1a)s <span class="text-gradient">%(h1b)s</span></h1>
      <p class="lead text-secondary root-narrow mx-auto fs-5 mb-4">%(lead)s</p>
      <img src="/assets/images/BiggerLogo.webp" alt="Dhinovatech" class="img-fluid rounded-4 shadow-lg border border-secondary about-logo" decoding="async" fetchpriority="high" width="%(lw)d" height="%(lh)d">
    </div>
  </section>

  <section class="py-5">
    <div class="container py-3">
      <div class="row align-items-start gy-5">
        <div class="col-lg-6">
          <h2 class="h1 text-white fw-bold mb-4">%(story_h)s</h2>
          <p class="text-light fs-5 mb-4">%(p1)s</p>
          <p class="text-secondary mb-4">%(p2)s</p>
          <p class="text-secondary mb-0">%(p3)s</p>
        </div>
        <div class="col-lg-6">
          <div class="card card-glass p-4 p-lg-5 border border-info-subtle shadow-lg">
            <h2 class="h4 text-white fw-bold mb-4"><i class="bi bi-lightbulb-fill text-warning me-2" aria-hidden="true"></i>%(why_h)s</h2>
            <ul class="list-unstyled d-flex flex-column gap-4 mb-0">
%(why)s
            </ul>
          </div>
        </div>
      </div>
    </div>
  </section>

%(stores)s
%(cta)s""" % dict(
        crumbs=breadcrumb(code, t, t["nav_about"]), badge=eyebrow("bi-award", t["about_badge"]),
        h1a=E(t["about_h1_a"]), h1b=E(t["about_h1_b"]), lead=E(t["about_lead"]), lw=lw, lh=lh,
        story_h=E(t["story_h"]), p1=E(t["story_p1"]), p2=E(t["story_p2"]), p3=E(t["story_p3"]),
        why_h=E(t["why_h"]), why="\n".join(why), stores=stores_section(code, t),
        cta=cta_band(code, t, t["about_cta_h"], t["about_cta_p"], "contact", t["cta_btn"],
                     "apps", fmt(t["home_cta_apps"], len(APPS))))


def body_contact(code, t, counts):
    tips = "\n".join('              <li><i class="bi bi-check2-circle" aria-hidden="true"></i><span>%s</span></li>'
                     % E(x) for x in t["tips"])
    strip = "\n".join(
        '          <a class="contact-app" href="%s"><img src="%s" alt="" width="44" height="44" loading="lazy" decoding="async"><span>%s</span></a>'
        % (app_url(a, code), icon(a), E(a["name"])) for a in APPS)
    anchor = "          <!-- Main Email Card -->\n" if code == "en" else ""
    return """  <section class="hero-section text-center root-hero-sm">
    <div class="container">
%(crumbs)s
      %(badge)s
      <h1 class="display-5 fw-bold text-white mb-3">%(h1a)s <span class="text-gradient">%(h1b)s</span></h1>
      <p class="lead text-secondary root-narrow mx-auto fs-5 mb-0">%(lead)s</p>
    </div>
  </section>

  <section class="py-5">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-lg-8">
%(anchor)s          <div class="card card-glass p-4 p-md-5 text-center border border-info-subtle shadow-lg mb-4">
            <div class="feature-icon-box mx-auto mb-3 contact-icon"><i class="bi bi-envelope-at-fill text-info" aria-hidden="true"></i></div>
            <h2 class="text-white fw-bold mb-3">%(mail_h)s</h2>
            <p class="text-secondary root-narrow mx-auto mb-4">%(mail_p)s</p>
            <div class="contact-addresses mb-4">
              <span class="contact-label">%(support_label)s</span>
              <a href="mailto:support@dhinovatech.com" class="contact-mail fs-3">support@dhinovatech.com</a>
              <span class="contact-label mt-4">%(business_label)s</span>
              <a href="mailto:contact@dhinovatech.com" class="contact-mail fs-5">contact@dhinovatech.com</a>
            </div>
            <a href="mailto:support@dhinovatech.com" class="btn btn-dhin-primary btn-lg rounded-pill px-5 fw-bold align-self-center"><i class="bi bi-envelope-fill me-2" aria-hidden="true"></i>%(mail_btn)s</a>
          </div>
          <div class="row g-4 mb-4">
            <div class="col-md-6">
              <div class="card card-glass p-4 h-100 d-flex flex-row align-items-start gap-3">
                <div class="feature-icon-box mb-0 flex-shrink-0"><i class="bi bi-clock-history text-success" aria-hidden="true"></i></div>
                <div><h3 class="h6 text-white fw-bold mb-1">%(i1t)s</h3><p class="text-secondary small mb-0">%(i1d)s</p></div>
              </div>
            </div>
            <div class="col-md-6">
              <div class="card card-glass p-4 h-100 d-flex flex-row align-items-start gap-3">
                <div class="feature-icon-box mb-0 flex-shrink-0"><i class="bi bi-patch-check text-warning" aria-hidden="true"></i></div>
                <div><h3 class="h6 text-white fw-bold mb-1">%(i2t)s</h3><p class="text-secondary small mb-0">%(i2d)s</p></div>
              </div>
            </div>
          </div>
          <div class="card card-glass p-4 p-md-5">
            <h2 class="h5 text-white fw-bold mb-3"><i class="bi bi-lightning-charge text-info me-2" aria-hidden="true"></i>%(tips_h)s</h2>
            <ul class="list-unstyled root-checks mb-0">
%(tips)s
            </ul>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="py-5 root-band">
    <div class="container py-3">
      <div class="text-center mx-auto mb-4 root-narrow">
        <h2 class="h3 text-white fw-bold mb-2">%(apps_h)s</h2>
        <p class="text-secondary mb-0">%(apps_p)s</p>
      </div>
      <div class="contact-apps">
%(strip)s
      </div>
      <div class="text-center mt-4">
        <a href="%(apps)s" class="btn btn-dhin-outline rounded-pill px-4">%(all)s<i class="bi bi-arrow-right ms-2 flip-rtl" aria-hidden="true"></i></a>
      </div>
    </div>
  </section>
""" % dict(
        crumbs=breadcrumb(code, t, t["nav_contact"]), badge=eyebrow("bi-envelope-heart", t["contact_badge"]),
        h1a=E(t["contact_h1_a"]), h1b=E(t["contact_h1_b"]), lead=E(t["contact_lead"]), anchor=anchor,
        mail_h=E(t["mail_h"]), mail_p=E(t["mail_p"]), support_label=E(t["support_label"]),
        business_label=E(t["business_label"]), mail_btn=E(t["mail_btn"]),
        i1t=E(t["info1_t"]), i1d=E(t["info1_d"]), i2t=E(t["info2_t"]), i2d=E(t["info2_d"]),
        tips_h=E(t["tips_h"]), tips=tips, apps_h=E(t["contact_apps_h"]), apps_p=E(t["contact_apps_p"]),
        strip=strip, apps=page_url(code, "apps"), all=E(fmt(t["home_cta_apps"], len(APPS))))


BODIES = {"home": body_home, "apps": body_apps, "about": body_about, "contact": body_contact}


# -------------------------------------------------------------------- schema
def org_node():
    return {"@type": "Organization", "@id": SITE + "/#organization", "name": "Dhinovatech",
            "url": SITE + "/", "email": "contact@dhinovatech.com",
            "logo": {"@type": "ImageObject", "url": SITE + "/assets/images/LogoWithText.png",
                     "width": 512, "height": 82},
            "description": S["en"]["footer_blurb"],
            "contactPoint": [{"@type": "ContactPoint", "contactType": "customer support",
                              "email": "support@dhinovatech.com",
                              "availableLanguage": [BY_CODE[c][3] for c in built_codes()]}]}


def schema(code, page, t, title, desc):
    hl = BY_CODE[code][3]
    url = abs_url(code, page)
    page_type = {"home": "WebPage", "apps": "CollectionPage", "about": "AboutPage",
                 "contact": "ContactPage"}[page]
    graph = [org_node(),
             {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Dhinovatech",
              "publisher": {"@id": SITE + "/#organization"},
              "inLanguage": [BY_CODE[c][3] for c in built_codes()]},
             {"@type": page_type, "@id": url + "#webpage", "url": url, "name": title,
              "description": desc, "inLanguage": hl, "dateModified": MODIFIED,
              "isPartOf": {"@id": SITE + "/#website"},
              "about": {"@id": SITE + "/#organization"},
              "primaryImageOfPage": SITE + "/assets/images/dhinovatech-hero.jpg"}]
    if page != "home":
        label = {"apps": t["nav_apps"], "about": t["nav_about"], "contact": t["nav_contact"]}[page]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t["nav_home"], "item": abs_url(code, "home")},
            {"@type": "ListItem", "position": 2, "name": label, "item": url}]})
    if page in ("apps", "home"):
        items = []
        for n, a in enumerate(APPS, 1):
            kind, blurb = t["apps"][a["key"]]
            node = {"@type": "SoftwareApplication", "name": a["name"],
                    "alternateName": "%s: %s" % (a["name"], kind), "description": blurb,
                    "url": SITE + app_url(a, code), "image": SITE + "/assets/images/%s.png" % a["icon"],
                    "applicationCategory": a["schema"],
                    "operatingSystem": "Windows 10, Windows 11" if a["os"] == "windows" else "Android",
                    "installUrl": a["store"],
                    "publisher": {"@id": SITE + "/#organization"}}
            if a["price"] in ("free", "freemium"):
                node["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "USD",
                                  "availability": "https://schema.org/InStock", "url": a["store"]}
            items.append({"@type": "ListItem", "position": n, "item": node} if page == "apps" else
                         {"@type": "ListItem", "position": n, "name": a["name"], "url": SITE + app_url(a, code)})
        graph.append({"@type": "ItemList", "@id": url + "#apps", "name": t["apps_h1"],
                      "numberOfItems": len(APPS), "itemListElement": items})
        graph[2]["mainEntity"] = {"@id": url + "#apps"}
    if page == "apps":
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "inLanguage": hl,
                      "mainEntity": [{"@type": "Question", "name": q,
                                      "acceptedAnswer": {"@type": "Answer", "text": a}}
                                     for q, a in t["faq"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def seo_block(code, page, t, title, desc):
    rows = ['  <link rel="canonical" href="%s">' % abs_url(code, page),
            '  <meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">',
            '  <link rel="alternate" hreflang="x-default" href="%s">' % abs_url("en", page)]
    for c in built_codes():
        rows.append('  <link rel="alternate" hreflang="%s" href="%s">' % (BY_CODE[c][3], abs_url(c, page)))
    og_alts = "\n".join('  <meta property="og:locale:alternate" content="%s">' % BY_CODE[c][4]
                        for c in built_codes() if c != code)
    ow, oh = size("dhinovatech-hero.jpg", (1376, 768))
    img = SITE + "/assets/images/dhinovatech-hero.jpg"
    return """  <!-- BEGIN SEO block (canonical/hreflang/social/schema) -->
%s
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Dhinovatech">
  <meta property="og:title" content="%s">
  <meta property="og:description" content="%s">
  <meta property="og:url" content="%s">
  <meta property="og:image" content="%s">
  <meta property="og:image:width" content="%d">
  <meta property="og:image:height" content="%d">
  <meta property="og:image:alt" content="%s">
  <meta property="og:locale" content="%s">
%s
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="%s">
  <meta name="twitter:description" content="%s">
  <meta name="twitter:image" content="%s">
  <script type="application/ld+json">
%s
  </script>
  <!-- END SEO block -->""" % ("\n".join(rows), E(title), E(desc), abs_url(code, page), img, ow, oh,
                               E(t["home_h1_a"] + " " + t["home_h1_b"]), BY_CODE[code][4], og_alts,
                               E(title), E(desc), img, schema(code, page, t, title, desc))


def lang_hints(page):
    """Per-language offer text for assets/js/root.js, each in its own language."""
    data = {}
    for c in built_codes():
        tc = tr(c)
        data[BY_CODE[c][3]] = [tc["lang_hint"], tc["lang_hint_btn"], tc["lang_hint_close"], page_url(c, page)]
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def build(code, page, counts):
    t = tr(code)
    _c, _label, direction, hl, _og = BY_CODE[code]
    title = {"home": t["home_title"], "apps": t["apps_title"], "about": t["about_title"],
             "contact": t["contact_title"]}[page]
    desc = {"home": t["home_desc"], "apps": t["apps_desc"], "about": t["about_desc"],
            "contact": t["contact_desc"]}[page]
    return """<!DOCTYPE html>
<html lang="%(hl)s" dir="%(dir)s" data-bs-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>%(title)s</title>
  <meta name="description" content="%(desc)s">
  %(bootstrap)s
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+" crossorigin="anonymous">
  <link rel="stylesheet" href="/assets/css/custom.css">
  <link rel="stylesheet" href="/assets/css/root.css">
  <link rel="icon" type="image/x-icon" href="/favicon.ico">
  <link rel="icon" type="image/png" href="/favicon.png">
  <link rel="apple-touch-icon" href="/favicon.png">
%(seo)s
  <!-- BEGIN resource hints -->
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap">
  <link rel="preconnect" href="https://www.googletagmanager.com">
  <link rel="manifest" href="/site.webmanifest">
  <meta name="theme-color" content="#080c14">
  <meta name="color-scheme" content="dark light">
  <!-- END resource hints -->
</head>
<body class="root-page root-%(page)s">
%(navbar)s

<main id="main">

%(body)s
</main>
%(footer)s
  <script type="application/json" id="langHints">%(hints)s</script>
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>
  <script src="/assets/js/root.js" defer></script>
</body>
</html>
""" % dict(hl=hl, dir=direction, title=E(title), desc=E(desc),
           bootstrap=BOOTSTRAP_RTL if direction == "rtl" else BOOTSTRAP_LTR,
           seo=seo_block(code, page, t, title, desc), page=page, navbar=navbar(code, page, t),
           body=BODIES[page](code, t, counts), footer=footer(code, t), hints=lang_hints(page))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "en" not in S:
        raise SystemExit("tools/root-strings/en.json is missing")
    counts = {a["key"]: app_lang_count(a) for a in APPS}
    n = 0
    for code in built_codes():
        check(code, S[code])
        for page in PAGES:
            path = page_file(code, page)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(build(code, page, counts))
            n += 1
    print("  root pages: %d languages x %d pages = %d files" % (len(built_codes()), len(PAGES), n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
