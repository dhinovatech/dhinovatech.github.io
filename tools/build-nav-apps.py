#!/usr/bin/env python3
"""
Give every page the same, localized top navigation: Home, Apps, About,
Contact - where "Apps" is one link to the catalog page, not a menu.

Until 2026-12 this pass grew an "Our Apps" dropdown instead: ten apps, each
with a submenu of every language it ships in, inserted into the dropdown each
generator and hand-written page already carried. That menu reached thousands
of links per page and was hard to use on a phone. The catalog is now a page
of its own (tools/build-root.py writes /apps/ and /<lang>/apps/), so this
pass:

  * replaces the whole `<li class="nav-item dropdown">` that holds
    id="appsDropdown" with a single "Apps" link (between BEGIN/END markers,
    so later runs replace it in place)
  * points Home, About and Contact at the studio pages in the page's own
    language and translates their labels, when that language has studio
    pages; English otherwise
  * marks Apps as the current section on every app page
  * repoints the old "/#apps-showcase" anchor links at the catalog

The page generators still write the old dropdown into their templates; this
runs after them (build-all.py's order) and swaps it out, so their output does
not need to change. Pages written by build-root.py carry their own nav and
are skipped.

Run:  python tools/build-nav-apps.py
Idempotent: a page already carrying the current link is not rewritten.
"""
import html
import importlib.util
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "tools", "_src"}


def _module(name, script):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tools", script))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = _module("build_root", "build-root.py")

LI_BLOCK = re.compile(r'[ \t]*' + re.escape(R.APPS_LI_BEGIN) + r'.*?' + re.escape(R.APPS_LI_END), re.S)
LI_TAG = re.compile(r'<li[\s>]|</li>', re.I)
NAV_LINK = re.compile(
    r'(<a\b[^>]*class="nav-link nav-link-custom)( active)?("[^>]*?href=")([^"]*)("[^>]*>)(\s*)(.*?)(\s*)(</a>)',
    re.S)


ROOT_FOOTER = re.compile(re.escape(R.FOOTER_BEGIN) + r".*?" + re.escape(R.FOOTER_END), re.S)

# A studio link whose text is still the English label the templates write.
FOOTER_LABEL = re.compile(
    r'(<a\b[^>]*href=")([^"]+)("[^>]*>)(Home|About Us|About|Contact Us|Contact)(</a>)')


def html_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            if fn.endswith(".html"):
                yield os.path.join(dirpath, fn)


def nav_targets():
    """href -> page kind, for every language's Home/About/Contact."""
    out = {"/index.html": "home"}
    for code in R.built_codes():
        for page in ("home", "about", "contact"):
            out[R.page_url(code, page)] = page
    return out


TARGETS = nav_targets()


def drop_dropdown(nav, li):
    """Swap the <li> that owns id="appsDropdown" for the Apps link."""
    at = nav.find('id="appsDropdown"')
    if at < 0:
        return nav
    start = nav.rfind("<li", 0, at)
    if start < 0:
        return nav
    depth = 0
    for m in LI_TAG.finditer(nav, start):
        depth += -1 if m.group(0).lower() == "</li>" else 1
        if depth == 0:
            line_start = nav.rfind("\n", 0, start) + 1
            indent = nav[line_start:start]
            if indent.strip():
                indent, line_start = "", start
            return nav[:line_start] + li(indent) + nav[m.end():]
    return nav


def process(path):
    with open(path, encoding="utf-8") as fh:
        doc = fh.read()
    if R.ROOT_NAV_MARK in doc:
        return False
    before = doc
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    m = re.search(r'<html[^>]*\slang="([^"]+)"', doc)
    code = R.root_locale(m.group(1) if m else "en")
    t = R.tr(code)
    on_app_page = rel.split("/")[0] in R.APP_DIRS

    n0 = doc.find("<nav")
    n1 = doc.find("</nav>", n0)
    if n0 >= 0 and n1 > n0:
        nav = doc[n0:n1]

        def li(indent):
            return indent + R.apps_nav_li(code, on_app_page, indent, current="true")

        if R.APPS_LI_BEGIN in nav:
            nav = LI_BLOCK.sub(lambda mm: li(re.match(r'[ \t]*', mm.group(0)).group(0)), nav)
        else:
            nav = drop_dropdown(nav, li)

        labels = {"home": t["nav_home"], "about": t["nav_about"], "contact": t["nav_contact"]}

        def link(mm):
            kind = TARGETS.get(mm.group(4))
            if not kind:
                return mm.group(0)
            return (mm.group(1) + (mm.group(2) or "") + mm.group(3) + R.page_url(code, kind)
                    + mm.group(5) + mm.group(6) + html.escape(labels[kind]) + mm.group(8) + mm.group(9))
        nav = NAV_LINK.sub(link, nav)
        doc = doc[:n0] + nav + doc[n1:]

    doc = doc.replace('href="/#apps-showcase"', 'href="%s"' % R.page_url(code, "apps"))

    # Everywhere else on the page - the logo in the navbar and footer, the
    # footer's Studio column, "back to home" links in the copy - the studio
    # pages are linked by their English URLs. Send readers to their own
    # language instead, and translate the footer labels the generators
    # still write in English.
    if code != "en":
        for href, kind in (("/", "home"), ("/index.html", "home"),
                           ("/about.html", "about"), ("/contact.html", "contact")):
            doc = doc.replace('href="%s"' % href, 'href="%s"' % R.page_url(code, kind))
        labels = {R.page_url(code, "home"): t["nav_home"], R.page_url(code, "about"): t["nav_about"],
                  R.page_url(code, "contact"): t["nav_contact"]}
        doc = FOOTER_LABEL.sub(
            lambda mm: (mm.group(1) + mm.group(2) + mm.group(3) + html.escape(labels[mm.group(2)]) + mm.group(5))
            if mm.group(2) in labels else mm.group(0), doc)

    # App pages get the same localized footer as the studio pages: every
    # link in the reader's language, the current app highlighted and that
    # app's own privacy policy kept. The generators' and hand-written
    # footers were English everywhere and linked the English app pages.
    top = rel.split("/")[0]
    if top in R.APP_DIRS:
        app = next(a for a in R.APPS if a["dir"] == top)
        priv_href = "/%s/privacy.html" % top
        privacy = None
        if os.path.exists(os.path.join(ROOT, top, "privacy.html")):
            privacy = (priv_href, "%s · %s" % (app["name"], t["footer_privacy"]))
        new_footer = R.footer(code, t, current=top, privacy=privacy)
        if R.FOOTER_BEGIN in doc:
            doc = ROOT_FOOTER.sub(lambda _m: new_footer, doc, count=1)
        else:
            f0 = doc.find("<footer")
            f1 = doc.find("</footer>", f0)
            if f0 >= 0 and f1 > f0:
                f0 = doc.rfind("\n", 0, f0) + 1
                doc = doc[:f0] + new_footer + doc[f1 + len("</footer>"):]

    if doc == before:
        return False
    for attempt in range(5):
        try:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(doc)
            return True
        except OSError:
            if attempt == 4:
                raise
            time.sleep(0.15)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    changed = 0
    left = []
    for path in html_files():
        if process(path):
            changed += 1
        with open(path, encoding="utf-8") as fh:
            if 'id="appsDropdown"' in fh.read():
                left.append(os.path.relpath(path, ROOT))
    print("Apps nav link: %d pages updated" % changed)
    if left:
        print("!! old apps dropdown still present on %d pages:" % len(left))
        for p in left[:20]:
            print("   " + p)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
