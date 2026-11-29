#!/usr/bin/env python3
"""
Put Smart Photos, KeepOne, Steptell, Sortwise, PubMaker, AES Vault, PlanTell, Blockzen, Crownwise and Mortgage EMI Pro, each with its
language submenu, at the top of the "Our Apps" menu on every page.

The navbar is written separately by each generator and by hand on the older
pages, so there is no single template to add a new app to. This pass inserts
one entry as the first item of every `aria-labelledby="appsDropdown"` menu:
the same "N Languages" submenu Stow and Nudge carry, listing every Smart
Photos locale from tools/build-smart-photos.py, so the list cannot drift
from the pages that actually exist. The Smart Photos tree writes its own
menu and is left alone.

KeepOne gets the same treatment, listed right after Smart Photos, from
tools/build-keepone.py, and Steptell after KeepOne, from
tools/build-steptell.py; each tree writes its own entry and is left alone.

Sortwise follows Steptell, from tools/build-sortwise.py; its /Sortwise/ tree
writes its own entry. PubMaker follows Sortwise, from tools/build-pubmaker.py;
its /pubmaker/ tree writes its own entry (the hand-written
/pubmaker/privacy.html has none). AES Vault follows PubMaker, from
tools/build-aes-vault.py, and replaces the plain link the older navbars and
other generators' templates carry; its /aes-vault/ tree writes its own entry.
PlanTell, Blockzen and Crownwise follow AES Vault, from tools/build-plantell.py,
tools/build-blockzen.py and tools/build-crownwise.py; their trees write their own entries (the
hand-written privacy pages have no "Our Apps" menu).
Mortgage EMI Pro comes last, from
tools/build-mortgage.py, and replaces
the plain link the older navbars carry; its tree writes its own entry too.

Each entry sits between BEGIN/END markers and is replaced wholesale on each
run, so adding a locale to any of the builders updates every menu.

Run it after the page generators - build-all.py does - or a regenerated page
loses the entry until the next run.

Run:  python tools/build-nav-apps.py
Idempotent: a menu that already carries the current entry is not rewritten.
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


SP = _module("build_smart_photos", "build-smart-photos.py")
KO = _module("build_keepone", "build-keepone.py")
ST = _module("build_steptell", "build-steptell.py")
SW = _module("build_sortwise", "build-sortwise.py")
MO = _module("build_mortgage", "build-mortgage.py")
PM = _module("build_pubmaker", "build-pubmaker.py")
AV = _module("build_aes_vault", "build-aes-vault.py")
PT = _module("build_plantell", "build-plantell.py")
BZ = _module("build_blockzen", "build-blockzen.py")
CW = _module("build_crownwise", "build-crownwise.py")

BEGIN = "<!-- BEGIN Smart Photos menu -->"
END = "<!-- END Smart Photos menu -->"
KO_BEGIN = "<!-- BEGIN KeepOne menu -->"
KO_END = "<!-- END KeepOne menu -->"
ST_BEGIN = "<!-- BEGIN Steptell menu -->"
ST_END = "<!-- END Steptell menu -->"
SW_BEGIN = "<!-- BEGIN Sortwise menu -->"
SW_END = "<!-- END Sortwise menu -->"
PM_BEGIN = "<!-- BEGIN PubMaker menu -->"
PM_END = "<!-- END PubMaker menu -->"
AV_BEGIN = "<!-- BEGIN AES Vault menu -->"
AV_END = "<!-- END AES Vault menu -->"
PT_BEGIN = "<!-- BEGIN PlanTell menu -->"
PT_END = "<!-- END PlanTell menu -->"
BZ_BEGIN = "<!-- BEGIN Blockzen menu -->"
BZ_END = "<!-- END Blockzen menu -->"
CW_BEGIN = "<!-- BEGIN Crownwise menu -->"
CW_END = "<!-- END Crownwise menu -->"
MO_BEGIN = "<!-- BEGIN Mortgage menu -->"
MO_END = "<!-- END Mortgage menu -->"

MENU_OPEN = re.compile(r'<ul[^>]*aria-labelledby="appsDropdown"[^>]*>')
BLOCK = re.compile(r'\n?[ \t]*' + re.escape(BEGIN) + r'.*?' + re.escape(END), re.S)
KO_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(KO_BEGIN) + r'.*?' + re.escape(KO_END), re.S)
ST_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(ST_BEGIN) + r'.*?' + re.escape(ST_END), re.S)
SW_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(SW_BEGIN) + r'.*?' + re.escape(SW_END), re.S)
PM_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(PM_BEGIN) + r'.*?' + re.escape(PM_END), re.S)
AV_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(AV_BEGIN) + r'.*?' + re.escape(AV_END), re.S)
PT_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(PT_BEGIN) + r'.*?' + re.escape(PT_END), re.S)
BZ_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(BZ_BEGIN) + r'.*?' + re.escape(BZ_END), re.S)
CW_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(CW_BEGIN) + r'.*?' + re.escape(CW_END), re.S)
MO_BLOCK = re.compile(r'\n?[ \t]*' + re.escape(MO_BEGIN) + r'.*?' + re.escape(MO_END), re.S)
# The plain one-line entry earlier versions of this script inserted.
LEGACY = re.compile(r'\n?[ \t]*<li><a class="dropdown-item py-2" href="/smart-photos/">.*?</a></li>')
# The plain Mortgage link the older navbars and other generators' templates carry.
MO_PLAIN = re.compile(r'\n?[ \t]*<li><a class="dropdown-item py-2" href="/mortgage-loan-emi-pro/">.*?</a></li>')
# The plain AES Vault link, likewise.
AV_PLAIN = re.compile(r'\n?[ \t]*<li><a class="dropdown-item py-2" href="/aes-vault/">.*?</a></li>')


def entry():
    langs = SP.built_langs()
    items = "\n".join(
        '                  <li><a class="dropdown-item py-1 small" href="%s">'
        '<i class="bi bi-globe text-success me-2" aria-hidden="true"></i>%s</a></li>'
        % (SP.url_for(code), html.escape(label))
        for code, label, _d, _hl, _og in langs)
    return """
              %s
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/smart-photos/">
                  <span><img src="/assets/images/smart-photos-icon.webp" alt="Smart Photos Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">Smart Photos</span>
                  <span class="badge bg-success-subtle text-success border border-success-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View %d Languages">%d Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
%s
                </ul>
              </li>
              %s""" % (BEGIN, len(langs), len(langs), items, END)


def keepone_entry():
    langs = KO.built_langs()
    items = "\n".join(
        '                  <li><a class="dropdown-item py-1 small" href="%s">'
        '<i class="bi bi-globe text-info me-2" aria-hidden="true"></i>%s</a></li>'
        % (KO.url_for(code), html.escape(label))
        for code, label, _d, _hl, _og in langs)
    return """
              %s
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/KeepOne/">
                  <span><img src="/assets/images/keepone-icon.webp" alt="KeepOne Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: cover;" class="me-2" decoding="async" width="256" height="256">KeepOne Duplicate Finder</span>
                  <span class="badge bg-info-subtle text-info border border-info-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View %d Languages">%d Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
%s
                </ul>
              </li>
              %s""" % (KO_BEGIN, len(langs), len(langs), items, KO_END)


def steptell_entry():
    langs = ST.built_langs()
    items = "\n".join(
        '                  <li><a class="dropdown-item py-1 small" href="%s">'
        '<i class="bi bi-globe text-warning me-2" aria-hidden="true"></i>%s</a></li>'
        % (ST.url_for(code), html.escape(label))
        for code, label, _d, _hl, _og in langs)
    return """
              %s
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/steptell/">
                  <span><img src="/assets/images/steptell-icon.webp" alt="Steptell Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">Steptell Steps Recorder</span>
                  <span class="badge bg-warning-subtle text-warning border border-warning-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View %d Languages">%d Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
%s
                </ul>
              </li>
              %s""" % (ST_BEGIN, len(langs), len(langs), items, ST_END)


def sortwise_entry():
    langs = SW.built_langs()
    items = "\n".join(
        '                  <li><a class="dropdown-item py-1 small" href="%s">'
        '<i class="bi bi-globe text-success me-2" aria-hidden="true"></i>%s</a></li>'
        % (SW.url_for(code), html.escape(label))
        for code, label, _d, _hl, _og in langs)
    return """
              %s
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/Sortwise/">
                  <span><img src="/assets/images/sortwise-icon.webp" alt="Sortwise Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">Sortwise File Organizer</span>
                  <span class="badge bg-success-subtle text-success border border-success-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View %d Languages">%d Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
%s
                </ul>
              </li>
              %s""" % (SW_BEGIN, len(langs), len(langs), items, SW_END)


def pubmaker_entry():
    langs = PM.built_langs()
    items = "\n".join(
        '                  <li><a class="dropdown-item py-1 small" href="%s">'
        '<i class="bi bi-globe text-info me-2" aria-hidden="true"></i>%s</a></li>'
        % (PM.url_for(code), html.escape(label))
        for code, label, _d, _hl, _og in langs)
    return """
              %s
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/pubmaker/">
                  <span><img src="/assets/images/pubmaker-icon.webp" alt="PubMaker Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">PubMaker Pub File Editor</span>
                  <span class="badge bg-info-subtle text-info border border-info-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View %d Languages">%d Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
%s
                </ul>
              </li>
              %s""" % (PM_BEGIN, len(langs), len(langs), items, PM_END)


def aes_vault_entry():
    langs = AV.built_langs()
    items = "\n".join(
        '                  <li><a class="dropdown-item py-1 small" href="%s">'
        '<i class="bi bi-globe text-warning me-2" aria-hidden="true"></i>%s</a></li>'
        % (AV.url_for(code), html.escape(label))
        for code, label, _d, _hl, _og in langs)
    return """
              %s
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/aes-vault/">
                  <span><img src="/assets/images/aes-vault-icon.webp" alt="AES Vault Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">AES Vault Encryption</span>
                  <span class="badge bg-warning-subtle text-warning border border-warning-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View %d Languages">%d Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
%s
                </ul>
              </li>
              %s""" % (AV_BEGIN, len(langs), len(langs), items, AV_END)


def _tree_entry(mod, begin, end, href, icon, alt, label, colour):
    langs = mod.built_langs()
    items = "\n".join(
        '                  <li><a class="dropdown-item py-1 small" href="%s">'
        '<i class="bi bi-globe text-%s me-2" aria-hidden="true"></i>%s</a></li>'
        % (mod.url_for(code), colour, html.escape(label_))
        for code, label_, _d, _hl, _og in langs)
    return """
              %s
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="%s">
                  <span><img src="%s" alt="%s" style="width: 20px; height: 20px; border-radius: 5px; object-fit: contain;" class="me-2" decoding="async" width="256" height="256">%s</span>
                  <span class="badge bg-%s-subtle text-%s border border-%s-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View %d Languages">%d Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
%s
                </ul>
              </li>
              %s""" % (begin, href, icon, alt, label, colour, colour, colour,
                       len(langs), len(langs), items, end)


def plantell_entry():
    return _tree_entry(PT, PT_BEGIN, PT_END, "/plantell/", "/assets/images/plantell-icon.webp",
                       "PlanTell Icon", "PlanTell MPP Viewer", "primary")


def blockzen_entry():
    return _tree_entry(BZ, BZ_BEGIN, BZ_END, "/blockzen/", "/assets/images/blockzen-icon.webp",
                       "Blockzen Icon", "Blockzen Block Puzzle", "info")


def crownwise_entry():
    return _tree_entry(CW, CW_BEGIN, CW_END, "/crownwise/", "/assets/images/crownwise-icon.webp",
                       "Crownwise Icon", "Crownwise Queens Puzzle", "warning")


def mortgage_entry():
    langs = MO.built_langs()
    items = "\n".join(
        '                  <li><a class="dropdown-item py-1 small" href="%s">'
        '<i class="bi bi-globe text-primary me-2" aria-hidden="true"></i>%s</a></li>'
        % (MO.url_for(code), html.escape(label))
        for code, label, _d, _hl, _og in langs)
    return """
              %s
              <li class="dropdown-submenu position-relative">
                <a class="dropdown-item py-2 d-flex align-items-center justify-content-between" href="/mortgage-loan-emi-pro/">
                  <span><img src="/assets/images/mortgage-emi-icon.webp" alt="Mortgage Loan EMI Pro Insights Icon" style="width: 20px; height: 20px; border-radius: 5px; object-fit: cover;" class="me-2" decoding="async" width="256" height="256">Mortgage EMI Pro</span>
                  <span class="badge bg-primary-subtle text-primary border border-primary-subtle rounded-pill ms-2 extra-small submenu-toggle-btn" role="button" title="View %d Languages">%d Languages <i class="bi bi-chevron-down ms-1" aria-hidden="true"></i></span>
                </a>
                <ul class="dropdown-menu dropdown-menu-dark border-secondary shadow-lg scrollable-menu" style="max-height: 360px; overflow-y: auto;">
%s
                </ul>
              </li>
              %s""" % (MO_BEGIN, len(langs), len(langs), items, MO_END)


def html_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            if fn.endswith(".html"):
                yield os.path.join(dirpath, fn)


def main():
    sp_entry, ko_entry, st_entry = entry(), keepone_entry(), steptell_entry()
    mo_entry, sw_entry, pm_entry = mortgage_entry(), sortwise_entry(), pubmaker_entry()
    av_entry = aes_vault_entry()
    pt_entry, bz_entry, cw_entry = plantell_entry(), blockzen_entry(), crownwise_entry()
    changed = 0
    for path in html_files():
        top = os.path.relpath(path, ROOT).replace(os.sep, "/").split("/")[0]
        with open(path, encoding="utf-8") as fh:
            doc = fh.read()
        m = MENU_OPEN.search(doc)
        if not m:
            continue
        head, rest = doc[:m.end()], doc[m.end():]
        rest = BLOCK.sub("", rest, count=1)
        rest = KO_BLOCK.sub("", rest, count=1)
        rest = ST_BLOCK.sub("", rest, count=1)
        rest = SW_BLOCK.sub("", rest, count=1)
        rest = PM_BLOCK.sub("", rest, count=1)
        rest = AV_BLOCK.sub("", rest, count=1)
        rest = PT_BLOCK.sub("", rest, count=1)
        rest = BZ_BLOCK.sub("", rest, count=1)
        rest = CW_BLOCK.sub("", rest, count=1)
        rest = MO_BLOCK.sub("", rest, count=1)
        rest = LEGACY.sub("", rest, count=1)
        rest = MO_PLAIN.sub("", rest, count=1)
        if top != "aes-vault":
            rest = AV_PLAIN.sub("", rest, count=1)
        # Each tree writes its own entry, with its own language submenu.
        new_entry = (("" if top == "smart-photos" else sp_entry) +
                     ("" if top == "KeepOne" else ko_entry) +
                     ("" if top == "steptell" else st_entry) +
                     ("" if top == "Sortwise" else sw_entry) +
                     ("" if top == "pubmaker" else pm_entry) +
                     ("" if top == "aes-vault" else av_entry) +
                     ("" if top == "plantell" else pt_entry) +
                     ("" if top == "blockzen" else bz_entry) +
                     ("" if top == "crownwise" else cw_entry) +
                     ("" if top == "mortgage-loan-emi-pro" else mo_entry))
        out = head + new_entry + rest
        if out != doc:
            # Windows can briefly lock a page a generator has just written
            # (Errno 22, usually a virus scan); retry like build-footer.py.
            for attempt in range(10):
                try:
                    with open(path, "w", encoding="utf-8", newline="") as fh:
                        fh.write(out)
                    break
                except OSError:
                    if attempt == 9:
                        raise
                    time.sleep(0.3)
            changed += 1
    print("Smart Photos, KeepOne, Steptell, Sortwise, PubMaker, AES Vault, PlanTell, Blockzen, Crownwise and Mortgage menus written on %d pages" % changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
