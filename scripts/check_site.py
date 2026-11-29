"""Checks for the site's design-system port (stage 3).

Usage:  py -I scripts/check_site.py [--port 4325] [--urls FILE] [--no-serve] [--skip-sloplint]

Serves dist/ with `npm run preview` (build first with `npm run build`), then runs the generic web
assertions of system/scripts/check.py over a list of routes at eight viewports. The routes come from
--urls (one path per line) or, by default, from every page in dist/.
The browser-side JavaScript lives in scripts/checks/*.js.
Also checks: the sticky menu row on every route (check_bar), the lever index and where a lever lands (check_lever_index), copy verbatim against the masters in content/pages, the forms' hooks and endpoints, the Functions byte-identical
to main, the schema JSON-LD, the US-spelling gate, the lever gate (scripts/check_levers.mjs) and llms.txt against its master.
Prints one PASS/FAIL line per assertion. Exit code 1 if any FAIL.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKS = ROOT / "scripts" / "checks"
DIST = ROOT / "dist"
PRIVATE_NAMES = Path(r"C:\Claude\RMA\Site\redesign\system\scripts\private-names.txt")  # read from here, never copied into the repo
SLOPLINT = Path.home() / ".claude" / "skills" / "hallmark" / "scripts" / "sloplint.mjs"

VIEWPORTS = ((320, 700), (390, 844), (768, 1024), (900, 800), (1100, 800), (1280, 720), (1366, 768), (1440, 900))
FORBIDDEN = [
    ("data-count", r"data-count"),
    (".mk class", r"(?<![\w-])\.mk(?![\w-])|class=\"[^\"]*\bmk\b"),
    ("a Switch email address", r"@switch\.com\.mt"),
    ("the pitch line", r"never pitch Switch"),
    ("the cloud-AI line", r"no cloud AI"),
]
# Essays and playbooks may quote money in an example; prices are checked on every other route.
PRICE_EXEMPT = ("/writing/", "/resources/")
# Gate 58 (word density) is accepted by ruling on text-heavy routes only.
# Text pages whose words are the content (essays, the indexes with their descriptions, Now, About, the long landing pages).
GATE58_ACCEPTED = ("/writing", "/resources", "/research", "/now", "/cannabis", "/work-with-me", "/growth-levers", "/about")
# Home only (an exact match, since every route starts with "/"): home: the lever bar is an interactive data component whose ten labels count as words; accepted by ruling.
GATE58_ACCEPTED_EXACT = ("/",)

# Routes whose copy and composition are final (Task 5). Every other route gets its Reflex (page-composition) gates as
# warnings; add a route here when it is done. Essays and playbooks are done by prefix.
COMPOSITION_DONE = ("/", "/growth-levers", "/work-with-me", "/about", "/contact", "/now", "/cannabis", "/writing", "/resources", "/404")
COMPOSITION_DONE_PREFIXES = ("/writing/", "/resources/", "/research/")


def composition_done(route):
    return route in COMPOSITION_DONE or route.startswith(COMPOSITION_DONE_PREFIXES)

results = []
sys.stdout.reconfigure(encoding="utf-8")

PAPER = "rgb(248, 247, 242)"
# The menu row after a scroll: still at the top, sticky, on paper, no shadow, in front of the page, and html's
# scroll-padding-top is at least as tall as everything that sticks (the row, and the lever index where there is one).
BAR_JS = """() => { const b = document.querySelector('[data-site-bar]'); if (!b) return null;
  const r = b.getBoundingClientRect(), cs = getComputedStyle(b), g = document.querySelector('.rh-ground');
  const ix = document.querySelector('[data-lever-index]'); const ir = ix ? ix.getBoundingClientRect() : null;
  const hit = document.elementFromPoint(Math.round(r.left + 40), Math.round(r.height / 2));
  return { y: scrollY, top: r.top, h: r.height, pos: cs.position, shadow: cs.boxShadow,
    ground: g ? [getComputedStyle(g).backgroundColor, g.getBoundingClientRect().top, getComputedStyle(g).position] : [cs.backgroundColor, r.top, cs.position],
    front: !!(hit && hit.closest('[data-site-bar]')), pad: parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0,
    stuck: ir ? ir.bottom : r.bottom, idxTop: ir ? ir.top : null }; }"""


def check_bar(pg, tag, vw):
    pg.evaluate("window.scrollTo(0, Math.round((document.documentElement.scrollHeight - innerHeight) * 0.6))"); pg.wait_for_timeout(150)
    st = pg.evaluate(BAR_JS)
    ok = bool(st) and st["top"] == 0 and st["pos"] == "sticky" and st["shadow"] == "none" and st["front"] and st["ground"][:2] == [PAPER, 0] and st["ground"][2] in ("sticky", "fixed") \
        and 44 <= st["h"] <= (56 if vw < 760 else 80) and st["pad"] >= st["stuck"] and (st["idxTop"] is None or st["idxTop"] == st["h"])
    record("menu", f"{tag} at {vw}: after a scroll the menu row is still at the top, on paper, with no shadow, and scroll-padding-top clears it", ok, str(st))



def record(check, label, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {check}: {label}" + (f"  ({detail})" if detail and not ok else ""))


def js(name):
    return (CHECKS / name).read_text(encoding="utf-8").split("\n", 1)[1]  # drop the comment line


def routes_from_dist():
    out = []
    for f in sorted(DIST.rglob("*.html")):
        rel = f.relative_to(DIST).as_posix()
        if rel == "index.html":
            out.append("/")
        elif rel == "404.html":
            out.append("/404")
        elif rel.endswith("/index.html"):
            out.append("/" + rel[: -len("/index.html")])
    return out


def wait_for(url, seconds=40):
    end = time.time() + seconds
    while time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=2)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def private_names():
    if not PRIVATE_NAMES.exists():
        return None
    names = [n.strip() for n in PRIVATE_NAMES.read_text(encoding="utf-8").splitlines() if n.strip() and not n.startswith("#")]
    return re.compile("|".join(re.escape(n) for n in names), re.I) if names else None


def slice_worst(pg, vh):
    btns, total = pg.evaluate(js("buttons.js"))
    worst = 0
    for y in range(0, max(1, total - vh) + 1, 10):
        worst = max(worst, sum(1 for t, bt in btns if t < y + vh and bt > y))
    return worst, len(btns)


def check_route(b, base, route):
    url = base + route
    tag = route
    # layout at every viewport: overflow, one filled button per screen
    for vw, vh in VIEWPORTS:
        pg = b.new_page(viewport={"width": vw, "height": vh})
        pg.goto(url); pg.wait_for_timeout(250)
        sw = pg.evaluate("document.documentElement.scrollWidth")
        record("overflow", f"{tag} at {vw}: scrollWidth equals {vw}", sw == vw, str(sw))
        bad = pg.evaluate(js("overflow.js"), vw)
        record("overflow", f"{tag} at {vw}: no element outside the viewport", not bad, "; ".join(bad))
        worst, n = slice_worst(pg, vh)
        record("buttons", f"{tag} at {vw}x{vh}: at most one filled button in any viewport slice", worst <= 1, f"{worst} of {n}")
        pg.close()
    # type: stretch by size, only Archivo and Newsreader, one heavy rule
    for vw, vh in ((1440, 900), (390, 844)):
        pg = b.new_page(viewport={"width": vw, "height": vh})
        pg.goto(url); pg.wait_for_timeout(250)
        bad = pg.evaluate(js("type.js"))
        record("type", f"{tag} at {vw}: stretch matches size and only Archivo and Newsreader are used", not bad, "; ".join(bad))
        heavy = pg.evaluate(js("heavy.js"))
        record("rules", f"{tag} at {vw}: at most one 6px rule", heavy[0] <= 1, str(heavy))
        check_bar(pg, tag, vw)
        pg.close()
    # fonts
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(url); pg.wait_for_timeout(300)
    f = pg.evaluate(js("fonts.js"))
    record("fonts", f"{tag}: Archivo and Newsreader are loaded", bool(f["archivo"] and f["newsreader"] and "Archivo" in f["loaded"] and "Newsreader" in f["loaded"]), str(f))
    has_tally = pg.evaluate("!!document.querySelector('.tally--banner')")
    # forbidden strings and names in what a reader sees, and in the raw HTML
    seen = pg.evaluate(js("visible.js"))
    html = pg.content()
    for label, rx in FORBIDDEN:
        m = re.search(rx, html)
        record("forbidden", f"{tag} has no {label}", m is None, m.group(0) if m else "")
    names = private_names()
    if names is None:
        record("forbidden", f"{tag} client-name check (private-names.txt exists)", False, f"missing {PRIVATE_NAMES}")
    else:
        m = names.search(html) or names.search(seen)
        record("forbidden", f"{tag} has no client name", m is None, "a name from private-names.txt" if m else "")
    if not route.startswith(PRICE_EXEMPT):
        m = re.search("[€$£]", seen)
        record("forbidden", f"{tag} shows no price symbol", m is None, m.group(0) if m else "")
    if has_tally:
        pg.wait_for_timeout(2300)
        mo = pg.evaluate(js("motion.js"))
        record("motion", f"{tag}: after the draw all 10 strokes end at offset 0 and nothing is still running", len(mo["offsets"]) % 10 == 0 and len(mo["offsets"]) > 0 and all(o == 0 for o in mo["offsets"]), str(mo))
    pg.close()
    # reduced motion: the end state at once
    ctx = b.new_context(reduced_motion="reduce", viewport={"width": 1440, "height": 900})
    pg = ctx.new_page(); pg.goto(url); pg.wait_for_timeout(400)
    mo = pg.evaluate(js("motion.js"))
    ok = all(o == 0 for o in mo["offsets"]) and mo["running"] == 0 and not pg.evaluate("document.documentElement.classList.contains('anim')")
    record("motion", f"{tag}: with reduced motion every stroke is drawn, html.anim is off and no animation runs", ok, str(mo))
    ctx.close()
    # no JS: every stroke drawn, the dateline reads Gozo alone
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 1440, "height": 900})
    pg = ctx.new_page(); pg.goto(url)
    mo = pg.evaluate(js("motion.js"))
    record("no-js", f"{tag}: with JavaScript off every tally stroke is drawn", all(o == 0 for o in mo["offsets"]), str(mo["offsets"]))
    dl = pg.evaluate(js("dateline.js"))
    if dl is not None:
        record("no-js", f"{tag}: with JavaScript off the dateline reads Gozo alone", dl[0] == "none" and dl[1] == "Gozo", str(dl))
    ctx.close()

PICK_LINE = "Pick a lever to read what it means."
LEVER4_PART = "puts their own name behind an introduction"
YELLOW = "rgb(254, 222, 35)"


def bar_state(pg):
    """Which levers are pressed, which banner blocks show, the live region text and its aria-live."""
    return pg.evaluate("""() => {
      const bar = document.querySelector('.lb');
      const live = bar && bar.querySelector('[aria-live]');
      const bg = (n) => { const b = document.querySelector('.lb button[data-lever="' + n + '"]'); return b ? getComputedStyle(b).backgroundColor : null; };
      return {
        pressed: [...document.querySelectorAll('.lb button[aria-pressed="true"]')].map(b => +b.dataset.lever),
        blocks: [...document.querySelectorAll('.tally--banner .blk')].filter(r => parseFloat(getComputedStyle(r).opacity) > 0.5).map(r => +r.dataset.block),
        live: live ? live.textContent.trim().replace(/\\s+/g, ' ') : null,
        aria: live ? live.getAttribute('aria-live') : null,
        focus: document.activeElement && document.activeElement.dataset ? +document.activeElement.dataset.lever || 0 : 0,
        bg4: bg(4),
        more: (() => { const a = bar && bar.querySelector('.lb-more'); const n = bar && bar.querySelector('.lb-nav'); return a && n && getComputedStyle(n).visibility === 'visible' ? [a.textContent.trim(), a.getAttribute('href')] : null; })(),
      };
    }""")


def check_leverbar(b, base):
    url = base + "/"
    # desktop, mouse and keyboard
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(url); pg.wait_for_timeout(2400)  # let the tally draw end
    st = bar_state(pg)
    sent = pg.evaluate("(window.dataLayer || []).filter((e) => e.event === 'lever_select').length")
    record("leverbar", "the page opens with Account growth selected, its block lit and its line shown, and reports no lever_select", st["pressed"] == [1] and st["blocks"] == [1] and (st["live"] or "").startswith("Account growth.") and st["more"] == ["More on Account growth", "/growth-levers#account-growth"] and sent == 0, str(st) + str(sent))
    hov = pg.evaluate("""(async () => { const b = document.querySelector('.lb button[data-lever="6"]'); const before = getComputedStyle(b).borderBottomColor; return before; })()""")
    pg.hover('.lb button[data-lever="6"]'); pg.wait_for_timeout(200)
    hov2 = pg.evaluate("""(() => { const b = document.querySelector('.lb button[data-lever="6"]'); return [getComputedStyle(b).borderBottomColor, getComputedStyle(b.querySelector('.nm')).textDecorationLine]; })()""")
    record("leverbar", "under the pointer a lever shows an ink line and an underlined name", hov != hov2[0] and hov2 == ["rgb(13, 15, 21)", "underline"], str(hov) + str(hov2))
    pg.mouse.move(5, 5)
    pg.click('.lb .lb-step[data-step="1"]'); pg.wait_for_timeout(200)
    st = bar_state(pg)
    record("leverbar", "Next lever moves from 1 to 2 and the link follows it", st["pressed"] == [2] and st["more"] == ["More on Pricing and packaging", "/growth-levers#pricing-and-packaging"], str(st))
    pg.click('.lb .lb-step[data-step="-1"]'); pg.click('.lb .lb-step[data-step="-1"]'); pg.wait_for_timeout(200)
    st = bar_state(pg)
    record("leverbar", "Previous lever goes back to 1, then wraps round to 10", st["pressed"] == [10] and st["blocks"] == [10], str(st))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    st = bar_state(pg)
    record("leverbar", "cleared, nothing is selected, the line is the prompt and the row of links is out of sight", st["pressed"] == [] and st["blocks"] == [] and st["live"] == PICK_LINE and st["more"] is None, str(st))
    n = pg.evaluate("document.querySelectorAll('.lb button[data-lever]').length")
    groups = pg.evaluate("[...document.querySelectorAll('.lb .grp')].map(g => [g.querySelector('h2').textContent.trim(), g.querySelectorAll('button').length])")
    record("leverbar", "ten lever buttons in three groups, 3-5-2, Deepen Widen Transform", n == 10 and groups == [["Deepen", 3], ["Widen", 5], ["Transform", 2]], str(groups))
    link = pg.evaluate("""(() => { const a = document.querySelector('.lb a[href="/growth-levers"]'); return a ? [a.textContent.trim(), a.parentElement.textContent.trim()] : null; })()""")
    record("leverbar", "the sentence under the bar links to /growth-levers", link == ["all ten on one page", "Read all ten on one page."], str(link))
    pg.click('.lb button[data-lever="4"]'); pg.wait_for_timeout(250)
    st = bar_state(pg)
    record("leverbar", "a click on lever 4 presses cell 4, shows block 4 only and its line", st["pressed"] == [4] and st["blocks"] == [4] and st["bg4"] == YELLOW and LEVER4_PART in (st["live"] or ""), str(st))
    record("leverbar", "the live region is aria-live polite", st["aria"] == "polite", str(st["aria"]))
    ground = pg.evaluate("""(() => { const r = document.querySelector('.tally--banner .blk[data-block="4"]'); return [getComputedStyle(r).fill, getComputedStyle(document.querySelector('.banner')).backgroundColor, getComputedStyle(document.querySelector('.tally--banner path[data-lever="4"]')).stroke]; })()""")
    record("leverbar", "on the yellow banner block 4 is paper and the stroke stays ink", ground == ["rgb(248, 247, 242)", YELLOW, "rgb(13, 15, 21)"], str(ground))
    pg.click('.lb button[data-lever="4"]'); pg.wait_for_timeout(250)
    st = bar_state(pg)
    record("leverbar", "a second click clears the selection, the block and the line", st["pressed"] == [] and st["blocks"] == [] and st["live"] == PICK_LINE and st["bg4"] != YELLOW, str(st))
    pg.click('.lb button[data-lever="4"]'); pg.click('.lb button[data-lever="7"]'); pg.wait_for_timeout(250)
    st = bar_state(pg)
    record("leverbar", "a click on another lever moves the selection", st["pressed"] == [7] and st["blocks"] == [7], str(st))
    pg.click('.lb button[data-lever="4"]'); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(250)
    st = bar_state(pg)
    record("leverbar", "ArrowRight moves focus and selection from 4 to 5", st["pressed"] == [5] and st["blocks"] == [5] and st["focus"] == 5, str(st))
    pg.keyboard.press("ArrowLeft"); pg.keyboard.press("ArrowLeft"); pg.wait_for_timeout(250)
    st = bar_state(pg)
    record("leverbar", "ArrowLeft moves back to 3", st["pressed"] == [3] and st["focus"] == 3, str(st))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(250)
    st = bar_state(pg)
    record("leverbar", "Escape clears the selection", st["pressed"] == [] and st["blocks"] == [] and st["live"] == PICK_LINE, str(st))
    pg.keyboard.press("Enter"); pg.wait_for_timeout(200)
    st = bar_state(pg)
    record("leverbar", "Enter on a focused lever selects it", len(st["pressed"]) == 1 and len(st["blocks"]) == 1, str(st))
    pg.keyboard.press("Escape")
    small = pg.evaluate("[...document.querySelectorAll('.lb button')].filter(b => b.getBoundingClientRect().height < 44 || b.getBoundingClientRect().width < 44).length")
    record("leverbar", "every lever control is at least 44px by 44px at 1440", small == 0, str(small))
    tr = pg.evaluate("(() => { const s = getComputedStyle(document.querySelector('.lb button')); return [s.transitionProperty, s.transitionDuration, s.transitionTimingFunction]; })()")
    record("leverbar", "motion is 120ms linear on background only", tr[1] == "0.12s" and tr[2] == "linear" and tr[0] == "background-color", str(tr))
    pg.close()
    # reduced motion: instant, and live at once
    ctx = b.new_context(reduced_motion="reduce", viewport={"width": 1440, "height": 900})
    pg = ctx.new_page(); pg.goto(url); pg.wait_for_timeout(300)
    pg.click('.lb button[data-lever="4"]')
    st = bar_state(pg)
    tr = pg.evaluate("[getComputedStyle(document.querySelector('.lb button')).transitionDuration, getComputedStyle(document.querySelector('.tally--banner .blk')).transitionDuration]")
    record("leverbar", "with reduced motion the selection is instant and takes hold at once", st["pressed"] == [4] and st["blocks"] == [4] and all(t in ("0s", "") for t in tr), str(st) + str(tr))
    ctx.close()
    # no JS: ten lines, all visible
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 1440, "height": 900})
    pg = ctx.new_page(); pg.goto(url)
    vis = pg.evaluate("[...document.querySelectorAll('.lb .lv-line')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility === 'visible'; }).length")
    prompt_hidden = pg.evaluate("(() => { const l = document.querySelector('.lb [aria-live]'); return !l || l.getBoundingClientRect().height === 0; })()")
    record("leverbar", "with JavaScript off all ten lines are visible, without the prompt", vis == 10 and prompt_hidden, f"{vis} lines, prompt hidden {prompt_hidden}")
    ctx.close()
    # phone: touch, no horizontal scroll, a tap never scrolls, the line stays in view
    ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); pg.goto(url); pg.wait_for_timeout(2400)
    sw = pg.evaluate("document.documentElement.scrollWidth")
    record("leverbar", "at 390 there is no horizontal scroll", sw == 390, str(sw))
    pg.evaluate("window.scrollTo(0, document.querySelector('.lb').getBoundingClientRect().top + scrollY - 80)"); pg.wait_for_timeout(200)  # clear of the sticky menu row
    pg.tap('.lb button[data-lever="5"]'); pg.wait_for_timeout(300)  # a lever in the same group, so the line is already under it
    y0 = pg.evaluate("scrollY"); h0 = pg.evaluate("document.documentElement.scrollHeight")
    pg.tap('.lb button[data-lever="4"]'); pg.wait_for_timeout(300)
    st = bar_state(pg)
    y1 = pg.evaluate("scrollY"); h1 = pg.evaluate("document.documentElement.scrollHeight")
    record("leverbar", "at 390 a tap on lever 4 lights cell 4 and block 4 and shows the line", st["pressed"] == [4] and st["blocks"] == [4] and st["bg4"] == YELLOW and LEVER4_PART in (st["live"] or ""), str(st))
    record("leverbar", "at 390 a tap does not scroll the page or change its height", y0 == y1 and h0 == h1, f"scrollY {y0} to {y1}, height {h0} to {h1}")
    box = pg.evaluate("(() => { const r = document.querySelector('.lb [aria-live]').getBoundingClientRect(); return [r.top, r.bottom, innerHeight]; })()")
    record("leverbar", "at 390 the line is in view with the bar", box[0] >= 0 and box[1] <= box[2], str(box))
    pg.tap('.lb button[data-lever="4"]'); pg.wait_for_timeout(300)
    st = bar_state(pg)
    record("leverbar", "at 390 a second tap clears it without scrolling", st["pressed"] == [] and pg.evaluate("scrollY") == y0, str(st))
    trunc = pg.evaluate("[...document.querySelectorAll('.lb button .nm')].filter(e => e.scrollWidth > e.clientWidth + 1).length")
    small = pg.evaluate("[...document.querySelectorAll('.lb button')].filter(b => b.getBoundingClientRect().height < 44).length")
    record("leverbar", "at 390 no lever name is truncated and every control is 44px tall", trunc == 0 and small == 0, f"{trunc} truncated, {small} short")
    pg.tap('.lb button[data-lever="1"]'); pg.keyboard.press("ArrowDown"); pg.wait_for_timeout(200)
    st = bar_state(pg)
    record("leverbar", "at 390 ArrowDown moves down the two-column grid (1 to 3)", st["pressed"] == [3], str(st))
    pg.keyboard.press("ArrowUp"); pg.wait_for_timeout(200)
    st = bar_state(pg)
    record("leverbar", "at 390 ArrowUp moves back up (3 to 1)", st["pressed"] == [1], str(st))
    ctx.close()


# ---------------------------------------------------------------- Task 5 checks
MASTERS = ROOT / "content" / "pages"
FUNCTION_FILES = ("functions/api/subscribe.ts", "functions/api/contact.ts", "lib/turnstile.ts")


def norm(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u00a0", " ")
    return re.sub(r"\s+", " ", t).strip()


def md_plain(t):
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    return t.replace("**", "").replace("*", "")


def master_units(name):
    """The paragraphs a page must show, from its master in content/pages: prose and headings, not the notes to Claude."""
    raw = (MASTERS / name).read_text(encoding="utf-8")
    body = raw.split("\n---\n", 1)[1]
    units = []
    for ln in body.splitlines():
        ln = ln.strip()
        if not ln or ln.startswith(("[", "Form fields", "Success message:", "Exhibit", "Closing paragraph", "Section:", "Mark:", "Nav ")):
            continue
        if ln.startswith("#"):
            ln = md_plain(ln.lstrip("# ").strip())
            if name == "about.md" and ln == "About me":
                units.append(ln)
            elif name in ("contact.md", "now.md"):
                units.append(ln)
            elif name == "about.md":
                units.append(ln)
            continue
        ln = re.sub(r"^(Dateline|Heading|Method line \(keep, small\)|Under the form): ", "", ln)
        ln = re.sub(r" \u2192 #talk$", " \u2192", ln)
        ln = re.sub(r"^Ask for a 30-minute call \u2192$", "Ask for a 30-minute call \u2192", ln)
        units.append(md_plain(re.sub(r"\s*\[[^\]]*\](?!\()", "", ln)))
    return [u for u in units if u]


def check_copy(b, base):
    """Every visible string on a page appears verbatim in its master (the master's strings appear on the page)."""
    pages = {"/about": "about.md", "/contact": "contact.md", "/now": "now.md", "/cannabis": "cannabis.md"}
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    for route, master in pages.items():
        pg.goto(base + route); pg.wait_for_timeout(250)
        text = norm(pg.evaluate("document.body.innerText"))
        missing = []
        for u in master_units(master):
            if master == "cannabis.md" and (u.startswith(("Name and title", "Line above")) or u in ("Richard Muscat Azzopardi", "Fractional Chief Growth Officer")):
                continue
            # a name-and-title line pair, labels of fields and the "Form fields" row are checked by the page's own strings
            if norm(u) not in text:
                missing.append(norm(u)[:70])
        record("copy", f"{route}: every paragraph and heading of {master} appears verbatim", not missing, "; ".join(missing[:4]))
        if route == "/cannabis":
            for label in ("Your name", "Work email", "Your company", "What growth are you after? (optional)", "Ask for a call", "Ask for a 30-minute call", "For suppliers to the cannabis industry.", "Find out if AI tools name your company"):
                record("copy", f"/cannabis shows \"{label}\"", norm(label) in text, label)
    # site.md: 404, newsletter, footer
    pg.goto(base + "/missing-page-for-the-404-check"); pg.wait_for_timeout(250)
    t404 = norm(pg.evaluate("document.body.innerText"))
    record("copy", "404 shows the site.md heading and body", "Nothing here." in t404 and norm("The page you were after has moved, or never existed. Start again from the home page.") in t404, t404[:80])
    pg.goto(base + "/about"); pg.wait_for_timeout(250)
    foot = norm(pg.evaluate("document.querySelector('footer').innerText"))
    need = ["New essays by email.", "I send one when I've written something worth your time.", "Subscribe", "Richard Muscat Azzopardi", "Fractional Chief Growth Officer", "Work with me", "Contact", "Now", "Resources", "Tools", "LinkedIn"]
    record("copy", "the footer shows the site.md newsletter and links", all(n in foot for n in need), "; ".join(n for n in need if n not in foot))
    record("copy", "the footer has no Gozo line and no email address", "Gozo" not in foot and "@" not in foot, foot[:120])
    nav = pg.evaluate("[...document.querySelectorAll('#primaryNav a')].map(a => a.textContent.trim())")
    record("copy", "the nav reads Home, Work with me, Growth Levers, Tools, Writing, About, Contact", nav == ["Home", "Work with me", "Growth Levers", "Tools", "Writing", "About", "Contact"], str(nav))
    pg.close()
    # llms.txt is its master, word for word
    raw = (MASTERS / "llms.md").read_text(encoding="utf-8").split("\n---\n", 1)[1].lstrip("\n")
    live = (ROOT / "public" / "llms.txt").read_text(encoding="utf-8")
    record("copy", "public/llms.txt equals the body of content/pages/llms.md", live.replace("\r\n", "\n") == raw.replace("\r\n", "\n"))
    record("copy", "llms.txt leaves /cannabis out", "cannabis" not in live.lower())


def check_forms(b, base):
    """The forms keep their Turnstile hook and post to the same endpoints."""
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(base + "/contact"); pg.wait_for_timeout(250)
    c = pg.evaluate("""() => { const f = document.querySelector('#contactForm'); return f ? [f.getAttribute('action'), f.getAttribute('method'), !!document.querySelector('#contactTurnstile'), !!f.querySelector('input[name=company]')] : null; }""")
    record("forms", "/contact form posts to /api/contact with its Turnstile container and honeypot", c == ["/api/contact", "post", True, True], str(c))
    n = pg.evaluate("""() => { const f = document.querySelector('#newsletter-form'); return f ? [f.getAttribute('action'), f.getAttribute('method'), !!document.querySelector('#nl-turnstile'), !!f.querySelector('input[name=company]')] : null; }""")
    record("forms", "the footer newsletter posts to /api/subscribe with its Turnstile container and honeypot", n == ["/api/subscribe", "post", True, True], str(n))
    pg.goto(base + "/cannabis"); pg.wait_for_timeout(250)
    c = pg.evaluate("""() => { const f = document.querySelector('#noteForm'); return f ? [f.getAttribute('action'), !!document.querySelector('#noteTurnstile')] : null; }""")
    record("forms", "/cannabis form posts to /api/contact with its Turnstile container", c == ["/api/contact", True], str(c))
    pg.close()
    src = (ROOT / "src" / "scripts" / "turnstile.ts").read_text(encoding="utf-8")
    record("forms", "turnstile.ts renders the widget in the light theme", "theme: 'light'" in src and "data-theme" not in src)


SURVEY_Q = [
    ("Where did most of your new business come from this year?", ["Existing customers buying more", "Referrals and introductions", "Trade shows like this one", "Our own outreach", "Marketing and online", "Something else"]),
    ("After this show, how many times will your team follow up with a lead before moving on?", ["Once", "Twice", "Three times", "Four times or more", "We don't have a plan yet"]),
    ("Have you asked ChatGPT or another AI tool about your own company?", ["Yes, and it described us well", "Yes, and it got us wrong or refused to answer", "No, not yet"]),
]
TURNSTILE_STUB = """(() => { let n = 0, tok, cb; window.turnstile = {
  render: (el, o) => { cb = o.callback; setTimeout(() => { tok = 't' + (++n); cb(tok); }, 20); return 'w1'; },
  reset: () => { tok = undefined; setTimeout(() => { tok = 't' + (++n); cb(tok); }, 50); },
  getResponse: () => tok }; })();"""
CONTROLS_JS = """() => [...document.querySelectorAll('main input, main button, main a')].filter((e) => {
  const r = e.getBoundingClientRect(); return r.width > 0 && getComputedStyle(e).display !== 'none' && !e.closest('[hidden]'); })
  .map((e) => [e.tagName + (e.name ? '[' + e.name + ']' : '') + (e.textContent || '').trim().slice(0, 18), Math.round(e.getBoundingClientRect().height * 10) / 10])"""


def check_mjbizcon(b, base):
    """/mjbizcon: the survey page, its form, its offline queue and its Functions and docs hooks."""
    url = base + "/mjbizcon"
    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.goto(url); pg.wait_for_timeout(250)
    robots = pg.evaluate("document.querySelector('meta[name=robots]')?.content || ''")
    headers = (ROOT / "public" / "_headers").read_text(encoding="utf-8")
    sitemap = (DIST / "sitemap-0.xml").read_text(encoding="utf-8")
    llms = (ROOT / "public" / "llms.txt").read_text(encoding="utf-8")
    record("mjbizcon", "/mjbizcon is noindex, in _headers, and out of the sitemap and llms.txt",
           "noindex" in robots and "/mjbizcon" in headers and "mjbizcon" not in sitemap and "mjbizcon" not in llms, robots)
    record("mjbizcon", "/mjbizcon is the bare layout (wordmark only: no nav, no newsletter)", pg.evaluate("!document.querySelector('#primaryNav') && !document.querySelector('#newsletter-form')"))
    text = norm(pg.evaluate("document.body.innerText"))
    for need in ("Three questions for suppliers at MJBizCon.", "Tap an answer to each. It takes about twenty seconds. After the show I'll publish what everyone said, with no names attached.",
                 "Your email, if you'd like the results (optional)", "I'll send you the results and add you to my newsletter, and I may write to you myself. You can unsubscribe any time.", "Send my answers"):
        record("mjbizcon", f"/mjbizcon shows \"{need[:48]}\"", norm(need) in text, need)
    got = pg.evaluate("""() => [...document.querySelectorAll('#surveyForm fieldset')].map((f) => [f.querySelector('legend').textContent.trim(), [...f.querySelectorAll('label.choice span')].map((s) => s.textContent.trim())])""")
    want = [[norm(q), [norm(a) for a in answers]] for q, answers in SURVEY_Q]
    record("mjbizcon", "/mjbizcon shows all three questions with their answers, in order", [[norm(q), [norm(a) for a in an]] for q, an in got] == want, str(got)[:200])
    shape = pg.evaluate("""() => { const e = document.querySelector('#sv-email'); return [e.required, e.type, document.querySelectorAll('#surveyForm input[type=radio]').length]; }""")
    record("mjbizcon", "the email field is optional (type email, not required)", shape[0] is False and shape[1] == "email", str(shape))
    record("mjbizcon", "the answers are 14 radio inputs", shape[2] == 14, str(shape))
    filled = pg.evaluate("document.querySelectorAll('.btn:not(.alt), button[type=submit]:not(.txtlink)').length")
    record("mjbizcon", "/mjbizcon has one filled button", filled == 1, str(filled))
    pg.close()
    # every control is at least 48px tall, and nothing overflows from 320 to 1440
    for vw, vh in VIEWPORTS:
        pg = b.new_page(viewport={"width": vw, "height": vh})
        pg.goto(url); pg.wait_for_timeout(200)
        small = [c for c in pg.evaluate(CONTROLS_JS) if c[1] < 47.5]
        record("mjbizcon", f"at {vw}: every control is at least 48px tall", not small, str(small))
        record("mjbizcon", f"at {vw}: no horizontal overflow", pg.evaluate("document.documentElement.scrollWidth") == vw)
        pg.close()
    # no JavaScript: the line shows, the form does not
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
    pg = ctx.new_page(); pg.goto(url)
    nojs = norm(pg.evaluate("document.body.innerText"))
    record("mjbizcon", "without JavaScript the page says \"You need JavaScript switched on to send this.\" and shows no form",
           "You need JavaScript switched on to send this." in nojs and not pg.evaluate("document.querySelector('#surveyForm').getBoundingClientRect().height > 0"))
    ctx.close()
    # behaviour with the Turnstile script and the endpoint stubbed
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    posts = []

    net = {"down": False}

    def api(route):
        if net["down"]:
            route.abort("internetdisconnected")
            return
        posts.append(route.request.post_data_json)
        route.fulfill(status=200, content_type="application/json", body='{"ok":true}')
    ctx.route("**/challenges.cloudflare.com/**", lambda r: r.fulfill(status=200, content_type="text/javascript", body=TURNSTILE_STUB))
    ctx.route("**/api/survey", api)
    pg = ctx.new_page(); pg.goto(url); pg.wait_for_timeout(250)
    pg.click("#surveySubmit"); pg.wait_for_timeout(200)
    record("mjbizcon", "sending with a question unanswered posts nothing and says so", not posts and "no answer yet" in pg.inner_text("#surveyStatus"), str(posts))
    for q, v in (("q1", "referrals"), ("q2", "fourplus"), ("q3", "wrong")):
        pg.click(f'label.choice:has(input[name={q}][value={v}])')
    sel = pg.evaluate("""() => [...document.querySelectorAll('.choice input:checked + span')].map((s) => getComputedStyle(s).backgroundColor)""")
    record("mjbizcon", "a chosen answer sits on yellow, one per question", sel == [YELLOW] * 3, str(sel))
    pg.evaluate("() => { window.dataLayer.length = 0; }")
    pg.click("#surveySubmit"); pg.wait_for_timeout(500)
    ev = pg.evaluate("() => dataLayer.filter((e) => e.event === 'survey_submit').map(({event, survey, ...rest}) => ({event, survey, extra: Object.keys(rest).filter((k) => !k.startsWith('gtm.'))}))")
    done = norm(pg.inner_text("#surveyDone"))
    p0 = posts[0] if posts else {}
    record("mjbizcon", "a send posts the three codes, no email and a token, and thanks the person",
           len(posts) == 1 and p0.get("q1") == "referrals" and p0.get("q2") == "fourplus" and p0.get("q3") == "wrong" and p0.get("email") is None and bool(p0.get("token")) and "Thank you. I'll publish everyone's answers after the show." in done, str(posts))
    record("mjbizcon", "survey_submit reaches dataLayer with the survey name and no answers", ev == [{"event": "survey_submit", "survey": "mjbizcon-2026", "extra": []}], str(ev))
    link = pg.evaluate("document.querySelector('#surveyAi').getAttribute('href')")
    record("mjbizcon", "after a send the /cannabis text link and \"Next person\" show", link == "/cannabis" and "See what I found when I asked AI tools about suppliers" in done and "Next person" in done, done)
    small = [c for c in pg.evaluate(CONTROLS_JS) if c[1] < 47.5]
    record("mjbizcon", "after a send every control is at least 48px tall", not small, str(small))
    record("mjbizcon", "after a send nothing overflows at 390", pg.evaluate("document.documentElement.scrollWidth") == 390)
    pg.click("#surveyNext"); pg.wait_for_timeout(100)
    reset = pg.evaluate("[document.querySelectorAll('#surveyForm input:checked').length, !document.querySelector('#surveyForm').hidden, document.querySelector('#surveyDone').hidden]")
    record("mjbizcon", "\"Next person\" clears the answers and shows the form again", reset == [0, True, True], str(reset))
    # email: a bad one is stopped, a good one goes out
    for q, v in (("q1", "shows"), ("q2", "once"), ("q3", "notyet")):
        pg.click(f'label.choice:has(input[name={q}][value={v}])')
    pg.fill("#sv-email", "not-an-email")
    n = len(posts)
    pg.click("#surveySubmit"); pg.wait_for_timeout(200)
    record("mjbizcon", "a badly shaped email posts nothing", len(posts) == n)
    pg.fill("#sv-email", "buyer@example.com")
    pg.click("#surveySubmit"); pg.wait_for_timeout(500)
    record("mjbizcon", "a good email goes out with the answers", len(posts) == n + 1 and posts[-1].get("email") == "buyer@example.com", str(posts[-1:]))
    pg.click("#surveyNext")
    # offline: the answers wait in localStorage and go out on the online event, each with a fresh token
    for q, v in (("q1", "outreach"), ("q2", "twice"), ("q3", "described")):
        pg.click(f'label.choice:has(input[name={q}][value={v}])')
    pg.wait_for_timeout(200)
    ctx.set_offline(True)
    net["down"] = True
    n = len(posts)
    pg.click("#surveySubmit"); pg.wait_for_timeout(600)
    saved = pg.evaluate("JSON.parse(localStorage.getItem('mjbizcon-2026-queue') || '[]')")
    msg = norm(pg.inner_text("#surveyDone"))
    record("mjbizcon", "offline: the answers are kept in localStorage and the page says so",
           len(saved) == 1 and saved[0]["q1"] == "outreach" and len(posts) == n and "Saved on this phone. It'll send when you're back online." in msg, f"{saved} {msg}")
    record("mjbizcon", "offline: \"Next person\" shows and the page does not overflow", "Next person" in msg and pg.evaluate("document.documentElement.scrollWidth") == 390)
    ctx.set_offline(False)
    net["down"] = False
    pg.evaluate("window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(900)
    left = pg.evaluate("JSON.parse(localStorage.getItem('mjbizcon-2026-queue') || '[]').length")
    record("mjbizcon", "back online: the queued answers are sent with a token and the queue empties",
           left == 0 and len(posts) == n + 1 and posts[-1].get("q1") == "outreach" and bool(posts[-1].get("token")), str(posts[-1:]))
    pg.close(); ctx.close()
    # source and config hooks
    fsrc = (ROOT / "functions" / "api" / "survey.ts").read_text(encoding="utf-8")
    record("mjbizcon", "survey.ts verifies Turnstile (action survey) before it validates or writes, and stores no IP and no user agent",
           "verifyTurnstile(body.token, 'survey'" in fsrc and fsrc.index("verifyTurnstile(body") < fsrc.index("invalid_answer") < fsrc.index("`${SURVEY}:")
           and "User-Agent" not in fsrc.split("export const onRequestPost")[1])
    wr = (ROOT / "wrangler.toml").read_text(encoding="utf-8")
    record("mjbizcon", "wrangler.toml binds SURVEYS to its namespace", 'binding = "SURVEYS"' in wr and "053c24075c774c9eacdb928ddbed93d8" in wr)
    record("mjbizcon", ".gitignore blocks the survey CSV", "survey-*.csv" in (ROOT / ".gitignore").read_text(encoding="utf-8"))
    ssrc = (ROOT / "src" / "scripts" / "survey.ts").read_text(encoding="utf-8")
    record("mjbizcon", "survey.ts pushes survey_submit without answers", "event: 'survey_submit', survey: SURVEY" in ssrc)


def check_functions_bytes():
    r = subprocess.run(["git", "diff", "--quiet", "main", "--"] + list(FUNCTION_FILES), cwd=ROOT)
    record("bytes", "functions/api/subscribe.ts, contact.ts and lib/turnstile.ts are byte-identical to main", r.returncode == 0)


def check_schema(b, base):
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(base + "/"); pg.wait_for_timeout(250)
    blocks = pg.evaluate("[...document.querySelectorAll('script[type=\"application/ld+json\"]')].map(s => s.textContent)")
    person, ok = None, True
    for blk in blocks:
        try:
            data = json.loads(blk)
        except Exception:
            ok = False
            continue
        for d in (data if isinstance(data, list) else data.get("@graph", [data])):
            if d.get("@type") == "Person":
                person = d
    record("schema", "the home page's JSON-LD parses", ok and bool(blocks), f"{len(blocks)} blocks")
    record("schema", "it holds a Person with jobTitle Fractional Chief Growth Officer", bool(person) and person.get("jobTitle") == "Fractional Chief Growth Officer", str(person and person.get("jobTitle")))
    same = (person or {}).get("sameAs") or []
    record("schema", "the Person keeps its sameAs links", len(same) >= 1 and all(u.startswith("http") for u in same), str(same))
    pg.goto(base + "/writing/kindness"); pg.wait_for_timeout(250)
    art = pg.evaluate("[...document.querySelectorAll('script[type=\"application/ld+json\"]')].map(s => { try { return JSON.parse(s.textContent); } catch (e) { return {'@type': 'bad'}; } })")
    post = next((d for d in art if d.get("@type") == "BlogPosting"), {})
    record("schema", "an essay carries the Person (@id #richard) and a BlogPosting whose author points at it", [d.get("@type") for d in art] == ["Person", "BlogPosting"] and art[0].get("@id") == "https://muscatazzopardi.com/#richard" and post.get("author") == {"@id": "https://muscatazzopardi.com/#richard"} and bool(post.get("datePublished") and post.get("dateModified") and post.get("image", "").endswith("-v2.png") and post.get("mainEntityOfPage")), str(art))
    record("schema", "the essay shows its byline and a <time datetime>", pg.evaluate("() => { const m = document.querySelector('.article .meta'); const t = m && m.querySelector('time'); return !!t && /^\\d{4}-\\d{2}-\\d{2}$/.test(t.getAttribute('datetime')) && m.textContent.includes('Richard Muscat Azzopardi'); }"))

    pg.close()


# US spelling: stems that are British, and -ise verbs. Proper names and quotations are the only reason to allow a hit (see SPELLING_OK).
SPELLING_STEMS = r"commoditis|organis|recognis|summaris|behaviour|colour|favour|centre\b|programme|specialis|optimis|prioritis|realis|minimis|maximis|utilis|standardis|categoris|monetis|licence|whilst|catalogue|analyse|analysing|emphasis(?:e|ed|ing)\b|apologis|characteris(?:e|ed|ing|ation)|criticis|customis|finalis|generalis|harmonis|personalis|rationalis|sceptic|labour|honour|neighbour|defence|judgement|ageing|visualis|stabilis|capitalis|authoris|memoris|mobilis|modernis|normalis|penalis|publicis|synchronis|jeopardis|digitis|itemis|institutionalis|productis|systematis|incentivis|scrutinis|sensitis|socialis|tokenis"
SPELLING_RX = re.compile(r"\b\w*(?:" + SPELLING_STEMS + r")\w*", re.I)
# -ise words that are spelled the same in US English. Anything else ending -ise/-ised/-ising/-isation is flagged.
ISE_OK = {"advise", "advised", "advising", "otherwise", "promise", "promised", "promises", "promising", "rise", "rises", "rising", "raise", "raised", "raises", "raising",
          "exercise", "exercised", "exercises", "surprise", "surprised", "surprises", "surprising", "surprisingly", "premise", "premises", "expertise", "precise", "precisely",
          "wise", "wiser", "noise", "revise", "revised", "revising", "compromise", "compromised", "enterprise", "enterprises", "franchise", "disguise", "disguised", "disguising", "disguises", "revises", "advises", "supervises", "praises",
          "supervise", "supervised", "comprise", "comprised", "comprises", "likewise", "concise", "merchandise", "paradise", "treatise", "arise", "arises", "arising", "arisen",
          "demise", "devise", "devised", "devises", "despise", "excise", "improvise", "praise", "praised", "praises", "poise", "poised", "cruise", "bruise", "guise", "chastise", "televise",
          "apprise", "reprise", "anise", "tortoise", "turquoise", "porpoise", "mortise", "expertises", "raiser", "fundraising", "fundraiser", "rising", "enterprising", "uprising", "uprisings",
          "sunrise", "midrise", "highrise", "lowrise", "advertise", "advertised", "advertises", "advertising", "advertiser", "advertisers", "advertisement", "advertisements"}
ISE_RX = re.compile(r"\b[a-z]+is(?:e|es|ed|ing|ation|ations)\b", re.I)
SPELLING_FILES_EXT = {".astro", ".ts", ".md", ".mdx", ".txt", ".json", ".css", ".js", ".mjs", ".html", ".py"}


def check_spelling():
    hits = []
    files = []
    for d in ("src", "content"):
        files += [f for f in (ROOT / d).rglob("*") if f.is_file() and f.suffix in SPELLING_FILES_EXT]
    files.append(ROOT / "public" / "llms.txt")
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        for i, ln in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in SPELLING_RX.finditer(ln):
                hits.append(f"{rel}:{i} {m.group(0)}")
            for m in ISE_RX.finditer(ln):
                if m.group(0).lower() not in ISE_OK and not SPELLING_RX.fullmatch(m.group(0)):
                    hits.append(f"{rel}:{i} {m.group(0)}")
    record("spelling", f"US spelling in src/, content/ and public/llms.txt ({len(files)} files)", not hits, "; ".join(hits[:12]) + (f" (+{len(hits) - 12} more)" if len(hits) > 12 else ""))


def check_lever_gate():
    r = subprocess.run(["node", str(ROOT / "scripts" / "check_levers.mjs")], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    fails = [ln for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
    record("levers", "scripts/check_levers.mjs passes (no stale count, no Marketing highlight, no 'brand and reputation')", r.returncode == 0, " | ".join(fails[:3]) or r.stderr[:160])


def check_consent(b, base):
    """The consent defaults are in the head before any tag; with no GTM_ID no tag loads and no banner shows."""
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(base + "/"); pg.wait_for_timeout(250)
    # Read the served source: GTM inserts its own script ahead of the first script at run time, so the live DOM order is not the source order.
    src = urllib.request.urlopen(base + "/").read().decode("utf-8")
    head = src[:src.find("</head>")]
    i_def = head.find("'consent', 'default'")
    i_tag = head.find("googletagmanager")
    record("consent", "Consent Mode v2 defaults come first, all denied", i_def >= 0 and all(f"{k}: 'denied'" in head for k in ("ad_storage", "ad_user_data", "ad_personalization", "analytics_storage")) and (i_tag < 0 or i_def < i_tag))
    gtm = (ROOT / "src" / "data" / "analytics.ts").read_text(encoding="utf-8")
    empty = re.search(r"GTM_ID\s*=\s*''", gtm) is not None
    if empty:
        record("consent", "with GTM_ID empty no tag loads and no banner renders", i_tag < 0 and pg.evaluate("!document.querySelector('#consent')"))
    else:
        pg.wait_for_timeout(300)
        record("consent", "the banner shows its one line and two buttons, and Accept and No thanks are the same size",
               pg.evaluate("""() => { const b = document.querySelector('#consent'); if (!b || b.hidden) return false; const k = [...b.querySelectorAll('button')]; return k.length === 2 && k[0].getBoundingClientRect().width === k[1].getBoundingClientRect().width && k[0].getBoundingClientRect().height === k[1].getBoundingClientRect().height; }"""))
    pg.close()


def check_tracking(b, base):
    """lever_select and cta_click reach dataLayer with the right params; the form events sit in their success branches."""
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(base + "/"); pg.wait_for_timeout(2400)
    pg.evaluate("() => { window.dataLayer.length = 0; document.addEventListener('click', (e) => e.preventDefault()); }")  # runs after track.ts, so links do not navigate
    sel = '.lb button[data-lever="3"]'
    name = pg.evaluate("(s) => document.querySelector(s + ' .nm').textContent.trim()", sel)
    pg.evaluate("(s) => document.querySelector(s).scrollIntoView({block: 'center'})", sel)
    pg.click(sel); pg.wait_for_timeout(150)
    ev = pg.evaluate("() => dataLayer.filter((e) => e.event === 'lever_select').map(({event, lever_number, lever_name}) => ({event, lever_number, lever_name}))")
    record("tracking", "selecting a lever pushes lever_select with its number and name", ev == [{"event": "lever_select", "lever_number": 3, "lever_name": name}], str(ev))
    pg.click(sel); pg.wait_for_timeout(150)
    n = pg.evaluate("() => dataLayer.filter((e) => e.event === 'lever_select').length")
    record("tracking", "deselecting a lever pushes nothing", n == 1, str(n))
    pg.evaluate("() => { window.dataLayer.length = 0; }")
    pg.click(".banner .btn"); pg.wait_for_timeout(100)
    ev = pg.evaluate("() => dataLayer.filter((e) => e.event === 'cta_click').map(({event, cta_text, cta_location}) => ({event, cta_text, cta_location}))")
    record("tracking", "the banner button pushes cta_click with its text and location", ev == [{"event": "cta_click", "cta_text": "Write to me", "cta_location": "home-banner"}], str(ev))
    pg.goto(base + "/work-with-me"); pg.wait_for_timeout(250)
    pg.evaluate("() => { window.dataLayer.length = 0; document.addEventListener('click', (e) => e.preventDefault()); }")
    pg.click("main .btn"); pg.wait_for_timeout(100)
    ev = pg.evaluate("() => dataLayer.filter((e) => e.event === 'cta_click')")
    record("tracking", "a page's button pushes cta_click with that page's location", len(ev) == 1 and ev[0]["cta_location"] == "work-with-me" and ev[0]["cta_text"], str(ev))
    pg.close()
    for path, needle in (("src/pages/contact.astro", "form: 'contact'"), ("src/pages/cannabis.astro", "form: 'cannabis'"), ("src/components/Newsletter.astro", "method: 'newsletter'")):
        s = (ROOT / path).read_text(encoding="utf-8")
        i = s.find(needle)
        before = s[:i]
        ok = i > 0 and "if (res.ok) {" in before[-400:] and "catch" not in before[before.rfind("if (res.ok) {"):]
        record("tracking", f"{path} pushes its event inside the res.ok branch", ok)


def check_tools(b, base):
    """The five owner tools: the example each opens on and the way out of it, the sums, the zero states, the summary an owner
    can copy, the link to /contact, tool_use and cta_click, the no-JS sum, and where the tools are linked."""
    def events(pg, name="tool_use"):
        return pg.evaluate("(n) => dataLayer.filter((e) => e.event === n).map(({tool, step, cta_location}) => [tool, step, cta_location].filter(Boolean).join(':'))", name)

    def set_range(pg, sel, v):
        pg.evaluate("([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [sel, v])

    def text(pg, sel):
        return norm(pg.evaluate("(s) => { const e = document.querySelector(s); return e && !e.hidden ? e.innerText : ''; }", sel))

    def example(pg, name, fig_sel, fig, prompt):
        """A tool opens on a labelled example with its result and reports nothing; Clear empties it back to the prompt."""
        eg = text(pg, "[data-eg]")
        record("tools", f"{name} opens on a labelled example that reads {fig}, with nothing sent", eg.startswith("A worked example.") and "Clear and use my numbers" in eg and fig in text(pg, fig_sel) and events(pg) == [] and text(pg, "[data-acts]").startswith("Copy a summary"), eg + " | " + text(pg, fig_sel) + str(events(pg)))
        pg.click("[data-clear]"); pg.wait_for_timeout(100)
        record("tools", f"{name}: Clear and use my numbers empties the tool, and the note and the actions go", text(pg, "[data-say]") == prompt and text(pg, "[data-eg]") == "" and text(pg, "[data-acts]") == "" and events(pg) == [], text(pg, "[data-say]") + str(events(pg)))

    pg = b.new_page(viewport={"width": 390, "height": 844})
    # money on the table: the example, then 250,000 at a 40% share leaves 375,000 with competitors
    pg.goto(base + "/tools/money-on-the-table"); pg.wait_for_timeout(300)
    away = norm(pg.evaluate("[...document.querySelectorAll('[data-away]')].slice(0, 3).map(e => e.textContent).join(' | ')"))
    record("tools", "money on the table keeps a running total row by row, and says how it counts", "That's 4,600,000 so far" in away and "That's 7,300,000 so far" in away and "so far" not in away.split(" | ")[0] and text(pg, ".how").startswith("How I count it."), away)
    example(pg, "money on the table", "[data-fig]", "7,300,000", "Fill in one client and you'll see the figure.")
    pg.fill("#spend-0", "250k"); pg.wait_for_timeout(100)
    record("tools", "one field of a row is not a result", text(pg, "[data-fig]") == "" and events(pg) == ["money-on-the-table:start"], str(events(pg)))
    pg.fill("#share-0", "40"); pg.wait_for_timeout(100)
    record("tools", "250k at a 40% share reads 375,000, and tool_use complete is sent once", text(pg, "[data-fig]") == "375,000" and events(pg) == ["money-on-the-table:start", "money-on-the-table:complete"], text(pg, "[data-fig]") + str(events(pg)))
    sq = pg.evaluate("[document.querySelectorAll('[data-row] [data-marks]')[0].querySelectorAll('.sq-ink').length, document.querySelectorAll('[data-row] [data-marks]')[0].querySelectorAll('.sq-gap').length]")
    record("tools", "the row is drawn as 5 ink squares and 8 yellow ones, at 50,000 a square", sq == [5, 8] and text(pg, "[data-unit]") == "One square is about 50,000", str(sq))
    pg.fill("#share-0", "140"); pg.wait_for_timeout(100)
    record("tools", "a share over 100 is marked invalid, with a message, and the figure goes", pg.evaluate("document.querySelector('#share-0').getAttribute('aria-invalid')") == "true" and "1 to 100" in text(pg, "#err-0") and text(pg, "[data-fig]") == "", text(pg, "#err-0"))
    pg.fill("#share-0", "40"); pg.fill("#spend-1", "100000"); pg.fill("#share-1", "100"); pg.wait_for_timeout(100)
    record("tools", "a client at 100% adds nothing to the figure", text(pg, "[data-fig]") == "375,000" and "These 2 clients" in text(pg, "[data-say]"), text(pg, "[data-say]"))
    pg.evaluate("""() => { window.__copied = null; Object.defineProperty(navigator, 'clipboard', { value: { writeText: (t) => { window.__copied = t; return Promise.resolve(); } }, configurable: true }); }""")
    pg.click("[data-copy]"); pg.wait_for_timeout(100)
    copied = pg.evaluate("window.__copied") or ""
    record("tools", "Copy a summary puts the result on the clipboard as plain text, with the page's address", "Client 1: 250,000 with us at a 40% share" in copied and "375,000" in copied and copied.endswith("https://muscatazzopardi.com/tools/money-on-the-table/") and "<" not in copied and "Copied" in text(pg, "[data-copied]") and events(pg)[-1] == "money-on-the-table:copy", copied[:160])
    n0 = pg.evaluate("document.querySelectorAll('[data-row]:not([hidden])').length")
    pg.click("[data-add]")
    record("tools", "Add another client opens one more row", n0 == 3 and pg.evaluate("document.querySelectorAll('[data-row]:not([hidden])').length") == 4)

    # price rise and discount: 40% margin and 10% is 33% more and 20%
    pg.goto(base + "/tools/price-rise-and-discount"); pg.wait_for_timeout(300)
    record("tools", "price rise and discount opens on a labelled worked example (33% more, 20%, 7 more, 3 of 20)", text(pg, "[data-eg]").startswith("A worked example.") and text(pg, "[data-d-fig]") == "33% more" and text(pg, "[data-r-fig]") == "20%" and "work of 7 more" in text(pg, "[data-d-post]") and "lose 3 of your 20 clients" in text(pg, "[data-r-post]") and events(pg) == [], text(pg, "[data-d-post]") + text(pg, "[data-r-post]"))
    set_range(pg, "#pr-m", "50"); pg.wait_for_timeout(100)
    record("tools", "one slider is a start, not a completion", events(pg) == ["price-rise-and-discount:start"], str(events(pg)))
    set_range(pg, "#pr-c", "25"); pg.wait_for_timeout(100)
    record("tools", "50% margin and 25% reads 100% more and 33%, and tool_use complete is sent", text(pg, "[data-d-fig]") == "100% more" and text(pg, "[data-r-fig]") == "33%" and events(pg) == ["price-rise-and-discount:start", "price-rise-and-discount:complete"], text(pg, "[data-d-fig]") + str(events(pg)))
    sq = pg.evaluate("[document.querySelectorAll('[data-d-marks] .sq-ink').length, document.querySelectorAll('[data-d-marks] .sq-gap').length, document.querySelectorAll('[data-r-marks] .sq-ink').length, document.querySelectorAll('[data-r-marks] .sq-empty').length]")
    record("tools", "the marks show 20 clients and 20 more, then 14 kept and 6 an owner could lose", sq == [20, 20, 14, 6], str(sq))
    set_range(pg, "#pr-m", "20"); pg.wait_for_timeout(100)
    record("tools", "a discount bigger than the margin gets its own answer and no marks", "more than your 20% margin" in text(pg, "[data-d-post]") and pg.evaluate("document.querySelectorAll('[data-d-marks] .sq').length") == 0, text(pg, "[data-d-post]"))
    pg.fill("#pr-n", ""); pg.wait_for_timeout(100)
    record("tools", "without a number of clients the answers stay as shares", "clients" not in text(pg, "[data-r-post]") and pg.evaluate("document.querySelector('#pr-n').getAttribute('aria-invalid')") == "false", text(pg, "[data-r-post]"))

    # owner dependence: tenths in ink, the rest in grey, and no score
    pg.goto(base + "/tools/owner-dependence"); pg.wait_for_timeout(300)
    on = pg.evaluate("[...document.querySelectorAll('[data-num]')].map(r => r.querySelectorAll('.strokes path.on').length)")
    record("tools", "owner dependence's example draws 2, 1 and 3 ink strokes of ten", on == [2, 1, 3], str(on))
    example(pg, "owner dependence", "[data-say]", "depends on you most for closing", "Move all three sliders to your best guess.")
    record("tools", "after Clear no stroke is counted", pg.evaluate("document.querySelectorAll('.strokes path.on, [data-num][data-set]').length") == 0)
    set_range(pg, "#od-start", "40"); set_range(pg, "#od-close", "20"); pg.wait_for_timeout(100)
    record("tools", "two sliders are not a result", text(pg, "[data-say]") == "Move all three sliders to your best guess." and events(pg) == ["owner-dependence:start"], str(events(pg)))
    set_range(pg, "#od-call", "60"); pg.wait_for_timeout(100)
    on = pg.evaluate("[...document.querySelectorAll('[data-num]')].map(r => r.querySelectorAll('.strokes path.on').length)")
    record("tools", "40, 20 and 60 draw 4, 2 and 6 ink strokes of ten and name closing", on == [4, 2, 6] and text(pg, "[data-say]") == "By your count, the firm depends on you most for closing." and events(pg) == ["owner-dependence:start", "owner-dependence:complete"], str(on) + text(pg, "[data-say]"))
    colors = pg.evaluate("(() => { const p = document.querySelector('#od-start').closest('[data-num]').querySelectorAll('.strokes path'); return [getComputedStyle(p[0]).stroke, getComputedStyle(p[9]).stroke]; })()")
    record("tools", "the firm's strokes are ink and the owner's are grey", colors == ["rgb(13, 15, 21)", "rgb(136, 134, 126)"], str(colors))
    pg.focus("#od-close"); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(100)
    record("tools", "the arrow keys move a slider by a tenth", text(pg, "[data-num='close'] output") == "30%", text(pg, "[data-num='close'] output"))
    record("tools", "no tool shows a score", not re.search(r"\bscore|out of (?:5|30|100)\b", norm(pg.evaluate("document.querySelector('main').innerText")), re.I))

    # client concentration: 400k of 1.2m at a 40% margin and 40k of overhead a month
    pg.goto(base + "/tools/client-concentration"); pg.wait_for_timeout(300)
    record("tools", "client concentration's example (3m, 1.8m and 1.2m of 18m, 40%, 550k a month) reads 33% together, 11 months and 600,000 short", "33%" in text(pg, "[data-say]") and "about 11 months" in text(pg, "[data-months]") and "600,000 short" in text(pg, "[data-months]"), text(pg, "[data-months]"))
    example(pg, "client concentration", "[data-fig]", "17%", "Fill in your biggest client, your total revenue and your gross margin and you'll see it.")
    record("tools", "after Clear there is no figure and no drawing", text(pg, "[data-fig]") == "" and text(pg, "[data-shares]") == "")
    pg.fill("#cc-c1", "400k"); pg.fill("#cc-total", "1200000"); pg.wait_for_timeout(100)
    record("tools", "two fields are a start, not a result", text(pg, "[data-fig]") == "" and events(pg) == ["client-concentration:start"], str(events(pg)))
    pg.fill("#cc-margin", "40"); pg.wait_for_timeout(100)
    record("tools", "400k of 1.2m at a 40% margin reads 33%, 160,000 of gross profit, and tool_use complete is sent once", text(pg, "[data-fig]") == "33%" and "160,000" in text(pg, "[data-gp]") and events(pg) == ["client-concentration:start", "client-concentration:complete"] and text(pg, "[data-months-wrap]") == "", text(pg, "[data-fig]") + text(pg, "[data-gp]") + str(events(pg)))
    pg.fill("#cc-c2", "150k"); pg.fill("#cc-c3", "100k"); pg.fill("#cc-over", "40000"); pg.wait_for_timeout(100)
    sq = pg.evaluate("[...document.querySelectorAll('[data-share-marks]')].map(m => m.querySelectorAll('.sq-ink').length).concat([document.querySelectorAll('[data-months-marks] .sq-ink').length, document.querySelectorAll('[data-months-marks] .sq-empty').length])")
    record("tools", "the clients are drawn as 7, 3 and 2 twentieths, and the months as 8 paid and 4 not", sq == [7, 3, 2, 8, 4] and "54%" in text(pg, "[data-say]") and "8 months" in text(pg, "[data-months]") and "160,000 short" in text(pg, "[data-months]"), str(sq) + text(pg, "[data-months]"))
    pg.fill("#cc-c2", "900k"); pg.wait_for_timeout(100)
    record("tools", "clients that come to more than the total are marked invalid and the figure goes", pg.evaluate("document.querySelector('#cc-total').getAttribute('aria-invalid')") == "true" and "more than your total" in text(pg, "#cc-err-c") and text(pg, "[data-fig]") == "", text(pg, "#cc-err-c"))
    pg.fill("#cc-c2", "150k"); pg.fill("#cc-margin", "140"); pg.wait_for_timeout(100)
    record("tools", "a gross margin over 100 is marked invalid and the figure goes", pg.evaluate("document.querySelector('#cc-margin').getAttribute('aria-invalid')") == "true" and text(pg, "[data-fig]") == "", text(pg, "#cc-err-m"))

    # quotes gone quiet: 40 proposals, 25% won, 20k a deal, 60% of the rest never chased
    pg.goto(base + "/tools/quotes-gone-quiet"); pg.wait_for_timeout(300)
    record("tools", "quotes gone quiet's example (120 proposals, 30% won, 150k a deal, 50% unchased) reads about 42 quotes and 1,890,000 back", "about 42 quotes" in text(pg, "[data-say]") and "1,890,000" in text(pg, "[data-rest]"), text(pg, "[data-say]") + text(pg, "[data-rest]"))
    example(pg, "quotes gone quiet", "[data-fig]", "6,300,000", "Fill in all four and you'll see it.")
    pg.fill("#qq-n", "40"); pg.fill("#qq-w", "25"); pg.fill("#qq-d", "20k"); pg.wait_for_timeout(100)
    record("tools", "three of four fields are not a result", text(pg, "[data-fig]") == "" and events(pg) == ["quotes-gone-quiet:start"], str(events(pg)))
    pg.fill("#qq-q", "60"); pg.wait_for_timeout(100)
    record("tools", "40 proposals, 25% won, 20k a deal and 60% unchased reads 360,000 in about 18 quotes, 90,000 back, and tool_use complete is sent", text(pg, "[data-fig]") == "360,000" and "about 18 quotes" in text(pg, "[data-say]") and "90,000" in text(pg, "[data-rest]") and events(pg) == ["quotes-gone-quiet:start", "quotes-gone-quiet:complete"], text(pg, "[data-fig]") + text(pg, "[data-say]") + str(events(pg)))
    sq = pg.evaluate("['ink', 'gap', 'empty'].map(k => document.querySelectorAll('[data-marks] .sq-' + k).length)")
    record("tools", "the proposals are drawn as 10 won, 18 nobody chased and 12 chased and lost, one square each", sq == [10, 18, 12] and text(pg, "[data-unit]") == "One square is one proposal", str(sq))
    pg.fill("#qq-w", "140"); pg.wait_for_timeout(100)
    record("tools", "a win rate over 100 is marked invalid, with a message, and the figure goes", pg.evaluate("document.querySelector('#qq-w').getAttribute('aria-invalid')") == "true" and "1 to 100" in text(pg, "#qq-err-w") and text(pg, "[data-fig]") == "", text(pg, "#qq-err-w"))
    pg.fill("#qq-w", "100"); pg.wait_for_timeout(100)
    record("tools", "a 100% win rate leaves nothing quiet and says so", text(pg, "[data-fig]") == "" and "nothing is sitting quiet" in text(pg, "[data-say]"), text(pg, "[data-say]"))
    pg.fill("#qq-w", "25"); pg.fill("#qq-n", "100"); pg.wait_for_timeout(100)
    record("tools", "past 40 proposals a square stands for several", text(pg, "[data-unit]") == "One square is about 3 proposals" and pg.evaluate("document.querySelectorAll('[data-marks] .sq').length") == 40, text(pg, "[data-unit]"))
    pg.evaluate("() => { window.dataLayer.length = 0; document.addEventListener('click', (e) => e.preventDefault()); }")
    pg.click('main a[href="/growth-levers#reactivation"]'); pg.wait_for_timeout(100)
    record("tools", "/tools/quotes-gone-quiet links to the Reactivation lever and the link pushes cta_click with its location", events(pg, "cta_click") == ["tool-quotes-gone-quiet-lever"], str(events(pg, "cta_click")))

    for slug in ("money-on-the-table", "price-rise-and-discount", "owner-dependence", "client-concentration", "quotes-gone-quiet"):
        pg.goto(f"{base}/tools/{slug}"); pg.wait_for_timeout(250)
        st = pg.evaluate("""() => { const m = document.querySelector('main'); const a = [...m.querySelectorAll('a[href="/work-with-me"]')];
            const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => { try { return JSON.parse(s.textContent)['@type']; } catch (e) { return 'bad'; } });
            return { h2: [...m.querySelectorAll('h2')].map(h => h.innerText.trim()).pop(), links: a.length, filled: [...m.querySelectorAll('.btn:not(.alt)')].filter(e => !e.closest('[data-bench]')).length, forms: m.querySelectorAll('form, input[type=email]').length, ld,
              small: [...m.querySelectorAll('input, button, a.txtlink, a.more')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 44).length, labels: [...m.querySelectorAll('input')].filter(i => !i.labels || !i.labels.length).length,
              discuss: [...m.querySelectorAll('[data-acts] a')].map(a => [a.getAttribute('href'), a.textContent.trim(), a.dataset.ctaLocation, !!a.offsetParent]), copy: [...m.querySelectorAll('[data-acts] [data-copy]')].map(k => [k.textContent.trim(), !!k.offsetParent]) }; }""")
        record("tools", f"/tools/{slug} offers Copy a summary and Discuss these numbers, which links to /contact?from={slug}", st["discuss"] == [[f"/contact?from={slug}", "Discuss these numbers", f"tool-{slug}-discuss", True]] and st["copy"] == [["Copy a summary", True]], str(st["discuss"]) + str(st["copy"]))
        record("tools", f"/tools/{slug} ends with what the numbers can't see and one link to /work-with-me, with no button, form or email field", norm(st["h2"]) == "What these numbers can't see" and st["links"] == 1 and st["filled"] == 0 and st["forms"] == 0, str(st))
        record("tools", f"/tools/{slug} carries the Person and a WebApplication, every input has a label and every control is 44px tall", st["ld"] == ["Person", "WebApplication"] and st["small"] == 0 and st["labels"] == 0, str(st))
        pg.evaluate("() => { window.dataLayer.length = 0; document.addEventListener('click', (e) => e.preventDefault()); }")
        pg.click('main a[href="/work-with-me"]'); pg.wait_for_timeout(100)
        record("tools", f"/tools/{slug}: the link pushes cta_click with its location", events(pg, "cta_click") == [f"tool-{slug}"], str(events(pg, "cta_click")))
    foot = pg.evaluate("""[!!document.querySelector('footer a[href="/tools"]'), !!document.querySelector('#primaryNav a[href="/tools"]')]""")
    record("tools", "Tools is linked in the footer and in the main nav", foot == [True, True], str(foot))
    pg.goto(base + "/tools"); pg.wait_for_timeout(250)
    idx = pg.evaluate("""[...document.querySelectorAll('main .item')].map(li => [li.querySelector('h2 a').getAttribute('href'), getComputedStyle(li.querySelector('h2 a')).textDecorationLine, (li.querySelector('.go a') || {}).textContent, li.querySelector('a.pic').getAttribute('href')])""")
    record("tools", "on /tools every entry is an underlined name, a link that says what it finds out (Play the game for the game) and a drawing that all open the tool", len(idx) == 6 and all(i[0] == i[3] and i[0].startswith("/tools/") and i[1] == "underline" and i[2] and i[2].strip() not in ("", "Open the tool") for i in idx) and idx[-1][2].strip() == "Play the game", str(idx))
    # /contact?from=<tool>: one line in the message, and only for a tool the site has
    for q, want in (("?from=money-on-the-table", "I used your money on the table calculator, and I'd like to talk through my numbers."), ("?from=quotes-gone-quiet", "I estimated what's in the quotes nobody chased at my firm, and I'd like to talk through the numbers."), ("?from=%3Cscript%3E", ""), ("?from=constructor", ""), ("", "")):
        pg.goto(base + "/contact" + q); pg.wait_for_timeout(250)
        got = norm(pg.evaluate("document.querySelector('#message').value"))
        record("tools", f"/contact{q} starts the message with {'one line about the tool' if want else 'nothing'}", got == want, got)
    pg.close()
    # no JS: the tool is hidden and the sum is on the page
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
    pg = ctx.new_page()
    for slug in ("money-on-the-table", "price-rise-and-discount", "owner-dependence", "client-concentration", "quotes-gone-quiet"):
        pg.goto(f"{base}/tools/{slug}")
        st = pg.evaluate("[getComputedStyle(document.querySelector('.tool .app')).display, (document.querySelector('.tool .nojs') || {innerText: ''}).innerText]")
        record("tools", f"/tools/{slug}: with JavaScript off the inputs are hidden and the sum is written out", st[0] == "none" and "\u00f7" in st[1] and "JavaScript" in st[1], st[0] + " " + st[1][:60])
    ctx.close()
    # reduced motion: the squares are there at once
    ctx = b.new_context(reduced_motion="reduce", viewport={"width": 390, "height": 844})
    pg = ctx.new_page(); pg.goto(base + "/tools/money-on-the-table"); pg.wait_for_timeout(250)
    pg.fill("#spend-0", "250000"); pg.fill("#share-0", "40")
    st = pg.evaluate("[document.getAnimations().filter(a => a.playState === 'running').length, [...document.querySelectorAll('[data-marks] .sq-ink, [data-marks] .sq-gap')].every(s => getComputedStyle(s).opacity === '1')]")
    record("tools", "with reduced motion the squares are drawn at once", st == [0, True], str(st))
    ctx.close()
    sm = "".join(f.read_text(encoding="utf-8") for f in DIST.glob("sitemap-*.xml"))
    record("tools", "the sitemap lists /tools and the five tools", all(f"/tools/{s}" in sm for s in ("", "money-on-the-table/", "price-rise-and-discount/", "owner-dependence/", "client-concentration/", "quotes-gone-quiet/")))
    live = (ROOT / "public" / "llms.txt").read_text(encoding="utf-8")
    record("tools", "llms.txt lists /tools and the five tools", all(f"https://muscatazzopardi.com/tools/{s}" in live for s in ("", "money-on-the-table/", "price-rise-and-discount/", "owner-dependence/", "client-concentration/", "quotes-gone-quiet/")))


def check_benchmark(b, base):
    """The opt-in benchmark on owner dependence and quotes gone quiet, with /api/benchmark stubbed as /api/survey is: the link, the panel that
    shows the payload before anything is sent, bands only in the payload, the thank-you with n, and the comparison only from 50 owners."""
    import json as _json
    state = {"n": 12, "posts": [], "gets": 0}
    BANDS = {"owner-dependence": {"start": {"0": 2, "20": 5, "40": 20, "60": 13, "100": 10}, "close": {"10": 8, "20": 22, "50": 20}, "call": {"30": 10, "60": 30, "90": 10}},
             "quotes-gone-quiet": {"unchased": {"30": 10, "60": 25, "90": 15}, "win": {"15": 10, "25": 25, "35": 15}}}

    def api(route):
        req = route.request
        if req.method == "POST":
            state["posts"].append(req.post_data_json)
            route.fulfill(status=200, content_type="application/json", body=_json.dumps({"ok": True, "n": state["n"]}))
        else:
            state["gets"] += 1
            tool = req.url.split("tool=")[-1]
            route.fulfill(status=200, content_type="application/json", body=_json.dumps({"n": state["n"], "bands": BANDS[tool]}))

    def text(pg, sel):
        return norm(pg.evaluate("(s) => { const e = document.querySelector(s); return e && !e.closest('[hidden]') ? e.innerText : ''; }", sel))

    def set_range(pg, sel, v):
        pg.evaluate("([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", [sel, v])

    def fill_od(pg):
        set_range(pg, "#od-start", "40"); set_range(pg, "#od-close", "20"); set_range(pg, "#od-call", "60"); pg.wait_for_timeout(100)

    def fill_qq(pg):
        pg.fill("#qq-n", "43"); pg.fill("#qq-w", "27"); pg.fill("#qq-d", "21500"); pg.fill("#qq-q", "63"); pg.wait_for_timeout(100)

    def visible_filled(pg):
        return pg.evaluate("[...document.querySelectorAll('main .btn:not(.alt)')].filter(e => e.getBoundingClientRect().width > 0 && !e.closest('[hidden]')).length")

    cases = (("owner-dependence", fill_od, {"start": 40, "close": 20, "call": 60}, [("Someone else starts the conversation: 40% (rounded to the nearest 10%)")], set()),
             ("quotes-gone-quiet", fill_qq, {"unchased": 60, "win": 25}, ["Lost quotes nobody chased: 60% (rounded to the nearest 10%)", "Win rate: 25% (rounded to the nearest 5%)"], {43, 27, 63, 21500}))
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    ctx.route("**/challenges.cloudflare.com/**", lambda r: r.fulfill(status=200, content_type="text/javascript", body=TURNSTILE_STUB))
    ctx.route(re.compile(r".*/api/benchmark(\?.*)?$"), api)
    pg = ctx.new_page()
    for slug, fill, want_bands, want_lines, raw in cases:
        state.update(n=12, posts=[], gets=0)
        pg.goto(f"{base}/tools/{slug}"); pg.wait_for_timeout(300)
        link = pg.locator("[data-bench-open]")
        record("benchmark", f"/tools/{slug}: the example shows no benchmark link, since it is a made-up firm's result", not link.is_visible())
        fill(pg)
        shown = pg.evaluate("(() => { const a = document.querySelector('[data-bench-open]'); return [a && !a.hidden && a.getBoundingClientRect().width > 0, a && a.textContent.trim(), [...document.querySelectorAll('[data-acts] > *')].filter(e => e.getBoundingClientRect().width > 0).map(e => e.textContent.trim())]; })()")
        invite = text(pg, "[data-bench-invite]")
        record("benchmark", f"/tools/{slug}: under Copy a summary and Discuss these numbers, an invitation explains the benchmark and offers the outline button \"Add my result to the benchmark\"",
               shown[0] and shown[1] == "Add my result to the benchmark" and shown[2][:2] == ["Copy a summary", "Discuss these numbers"] and "Once 50 owners have added theirs" in invite
               and pg.evaluate("document.querySelector('[data-bench-open]').classList.contains('alt')"), str(shown) + invite)
        record("benchmark", f"/tools/{slug}: the panel is closed and nothing is sent until the owner asks", text(pg, "[data-bench]") == "" and not state["posts"] and visible_filled(pg) == 0)
        link.click(); pg.wait_for_timeout(150)
        panel = text(pg, "[data-bench-what]")
        record("benchmark", f"/tools/{slug}: the panel opens inline and lists the tool, the bands and the revenue band as plain text before anything is sent",
               f"Tool: {slug}" in panel and all(l in panel for l in want_lines) and "Revenue band: Rather not say" in panel and "Country:" in panel and not state["posts"], panel)
        small = text(pg, "[data-bench]")
        record("benchmark", f"/tools/{slug}: the panel says what I'd receive, that figures become bands before they leave, what happens at 50 owners, and it has Send it",
               "Here's exactly what I'd receive." in small and "I round your figures into bands" in small and "Once 50 owners have added theirs" in small and "Send it" in small, small)
        st = pg.evaluate("(() => { const p = document.querySelector('[data-bench]'); const bad = [...p.querySelectorAll('*')].filter(e => { const c = getComputedStyle(e); return (c.boxShadow !== 'none') || (e.tagName !== 'INPUT' && parseFloat(c.borderTopLeftRadius) > 0) || e.tagName === 'svg' || e.tagName === 'FORM'; }).length; return [bad, document.documentElement.scrollWidth, [...p.querySelectorAll('button, select')].filter(e => e.getBoundingClientRect().height < 44).length]; })()")
        record("benchmark", f"/tools/{slug}: with the panel open there is one filled button, no shadow or rounded corner, nothing overflows at 390 and every control is 44px tall",
               visible_filled(pg) == 1 and st == [0, 390, 0], str(st) + str(visible_filled(pg)))
        pg.select_option("[data-bench-rev]", "5-10"); pg.wait_for_timeout(100)
        record("benchmark", f"/tools/{slug}: picking a revenue band changes the lines before anything is sent", "Revenue band: 5 to 10 million" in text(pg, "[data-bench-what]") and not state["posts"])
        pg.evaluate("() => { window.dataLayer.length = 0; }")
        pg.click("[data-bench-send]"); pg.wait_for_timeout(600)
        p0 = state["posts"][0] if state["posts"] else {}
        flat = _json.dumps(p0)
        vals = set(p0.get("bands", {}).values())
        record("benchmark", f"/tools/{slug}: a send posts the tool, the bands, the revenue band and a token, and nothing else",
               len(state["posts"]) == 1 and sorted(p0) == ["bands", "revenue", "token", "tool"] and p0["tool"] == slug and p0["bands"] == want_bands and p0["revenue"] == "5-10" and bool(p0["token"]), flat)
        record("benchmark", f"/tools/{slug}: the payload holds bands only, with no raw figure that the owner typed",
               not (vals & raw) and not any(r in re.findall(r"\d+", flat.replace(p0.get("token", ""), "")) for r in map(str, raw)) and "21,500" not in flat, flat)
        thanks = text(pg, "[data-bench-thanks]")
        record("benchmark", f"/tools/{slug}: the thank-you shows n and nothing else follows below 50 owners",
               thanks == "Thank you. You're one of 12 owners in this benchmark so far. Once 50 owners have added theirs, run the tool again and you'll see how you compare." and text(pg, "[data-bench-cmp]") == "" and state["gets"] == 0 and visible_filled(pg) == 0 and not pg.locator("[data-bench-open]").is_visible(), thanks + str(state["gets"]))
        ev = pg.evaluate("() => dataLayer.filter((e) => e.event === 'tool_use' && e.step === 'benchmark').map(({event, tool, step, ...rest}) => [tool, Object.keys(rest).filter((k) => !k.startsWith('gtm.'))])")
        record("benchmark", f"/tools/{slug}: tool_use step benchmark reaches dataLayer with no figures", ev == [[slug, []]], str(ev))
        # from 50 owners: the comparison is fetched and drawn
        state.update(n=50, posts=[], gets=0)
        pg.goto(f"{base}/tools/{slug}"); pg.wait_for_timeout(300)
        fill(pg)
        pg.locator("[data-bench-open]").click(); pg.click("[data-bench-send]"); pg.wait_for_timeout(700)
        cmp_text = text(pg, "[data-bench-cmp]")
        d = pg.evaluate("(() => { const c = document.querySelector('[data-bench-cmp]'); return [c.querySelectorAll('.bfield').length, [...c.querySelectorAll('.bfield')].map(f => f.querySelectorAll('.sq-ink').length), c.querySelectorAll('.bgrid').length && [...c.querySelectorAll('.bgrid')].map(g => g.children.length), document.documentElement.scrollWidth]; })()")
        record("benchmark", f"/tools/{slug}: at 50 owners the thank-you stays and \"You against 50 owners\" shows, fetched once, one row of eleven tenth-columns per number",
               state["gets"] == 1 and cmp_text.startswith("You against 50 owners") and d[0] == len(want_bands) and all(x == 11 for x in d[2]) and "one thank" not in cmp_text and text(pg, "[data-bench-thanks]") == "Thank you. You're one of 50 owners in this benchmark so far.", cmp_text[:80] + str(d) + str(state["gets"]))
        record("benchmark", f"/tools/{slug}: the owner's band is drawn in ink, one band per number, in the same squares as the tool, and nothing overflows",
               all(x >= 1 for x in d[1]) and d[3] == 390 and pg.evaluate("document.querySelectorAll('[data-bench-cmp] .sq-empty').length") > 0, str(d))
        pg.wait_for_timeout(100)
    pg.close(); ctx.close()
    # a refused send keeps the result and says so
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    ctx.route("**/challenges.cloudflare.com/**", lambda r: r.fulfill(status=200, content_type="text/javascript", body=TURNSTILE_STUB))
    ctx.route(re.compile(r".*/api/benchmark(\?.*)?$"), lambda r: r.fulfill(status=403, content_type="application/json", body='{"error":"verification_failed"}'))
    pg = ctx.new_page(); pg.goto(base + "/tools/owner-dependence"); pg.wait_for_timeout(300)
    fill_od(pg); pg.locator("[data-bench-open]").click(); pg.click("[data-bench-send]"); pg.wait_for_timeout(500)
    record("benchmark", "a refused send says so, keeps the panel open and lets the owner try again", "Try again in a minute." in text(pg, "[data-bench-status]") and text(pg, "[data-bench-thanks]") == "" and pg.evaluate("!document.querySelector('[data-bench-send]').disabled"), text(pg, "[data-bench-status]"))
    pg.close(); ctx.close()
    # the other three tools do not carry it
    pg = b.new_page(viewport={"width": 390, "height": 844})
    others = []
    for slug in ("money-on-the-table", "price-rise-and-discount", "client-concentration"):
        pg.goto(f"{base}/tools/{slug}"); pg.wait_for_timeout(200)
        others.append(pg.evaluate("document.querySelectorAll('[data-bench], [data-bench-open]').length"))
    record("benchmark", "money on the table, price rise and client concentration carry no benchmark", others == [0, 0, 0], str(others))
    pg.close()
    # source and config
    fsrc = (ROOT / "functions" / "api" / "benchmark.ts").read_text(encoding="utf-8")
    record("benchmark", "benchmark.ts verifies Turnstile (action benchmark) before it validates or writes, returns 400 and 501, and stores no IP and no user agent",
           "verifyTurnstile(body.token, 'benchmark'" in fsrc and fsrc.index("verifyTurnstile(body") < fsrc.index("invalid_tool") < fsrc.index("INSERT INTO results") and "status: 400" not in fsrc and "400)" in fsrc and "501)" in fsrc
           and "User-Agent" not in fsrc and "user-agent" not in fsrc.lower().replace("no user agent", "") and "CF-Connecting-IP')" in fsrc and fsrc.count("CF-Connecting-IP") == 1)
    record("benchmark", "GET returns {n} alone below 50 and bands from 50, never rows", "n < MIN_N ? json({ n }" in fsrc and "MIN_N = 50" in fsrc and "SELECT band_json, COUNT(*)" in fsrc)
    toml = (ROOT / "wrangler.toml").read_text(encoding="utf-8")
    mig = (ROOT / "migrations" / "0001_benchmarks.sql").read_text(encoding="utf-8")
    record("benchmark", "wrangler.toml binds D1 tool_benchmarks to tool-benchmarks, and the migration makes one table, results",
           'binding = "tool_benchmarks"' in toml and 'database_name = "tool-benchmarks"' in toml and "6b7f2fdf-dbf4-4b20-aa3c-4ea3a1b76c28" in toml and mig.count("CREATE TABLE") == 1 and "results" in mig)


def check_game(b, base):
    """/tools/pull-one-lever: a whole year by keyboard, tool_use, the year's page, the challenge link that carries the same year, the result card, the replay, no-JS and reduced motion."""
    url = base + "/tools/pull-one-lever"
    def events(pg, name="tool_use"):
        return pg.evaluate("(n) => (window.dataLayer || []).filter(e => e && e.event === n).map(e => e.step || e.cta_location)", name)
    def text(pg, sel):
        return norm(pg.evaluate("(s) => { const e = document.querySelector(s); return e && !e.closest('[hidden]') ? e.innerText : ''; }", sel))
    def filled(pg):
        return pg.evaluate("[...document.querySelectorAll('main .btn')].filter(e => e.getBoundingClientRect().width > 0).length")
    def play(pg, levers):
        seen = []
        for n in levers:
            pg.click(f'[data-lever="{n}"] .lv-b'); pg.click(f'[data-pull="{n}"]'); pg.wait_for_timeout(60)
            seen.append(pg.evaluate("document.querySelector('[data-event]:not([hidden])').dataset.event"))
            pg.locator("[data-event]:not([hidden]) [data-option]:not([disabled])").last.click(); pg.click("[data-next]"); pg.wait_for_timeout(80)
        return seen
    ctx = b.new_context(viewport={"width": 390, "height": 844}, permissions=["clipboard-read", "clipboard-write"], accept_downloads=True)
    pg = ctx.new_page(); pg.goto(url); pg.wait_for_timeout(300)
    st = pg.evaluate("""() => ({ start: document.querySelector('[data-start]').disabled, goals: document.querySelectorAll('input[name="pol-goal"]').length,
        play: document.querySelector('[data-screen="play"]').hidden, end: document.querySelector('[data-screen="end"]').hidden, dare: document.querySelector('[data-dare]').hidden })""")
    record("game", "the game opens on the firm and the four choices, with Start off until one is chosen and nothing sent", st == {"start": True, "goals": 4, "play": True, "end": True, "dare": True} and events(pg) == [] and "made-up firm" in text(pg, "main"), str(st))
    bars = pg.evaluate("[...document.querySelectorAll('.ch-bar')].map(e => e.innerText.trim())")
    record("game", "every choice shows its target on the first screen", len(bars) == 4 and all(x.startswith("To win,") for x in bars) and "1.5 million of revenue" in bars[1] and "27.5%" in bars[2], str(bars)[:160])
    # the whole year by keyboard: a choice, then for each quarter open the first lever, pull it, answer the event, go on
    pg.focus('input[name="pol-goal"]'); pg.keyboard.press("ArrowDown"); pg.keyboard.press("Tab"); pg.keyboard.press("Enter"); pg.wait_for_timeout(150)
    record("game", "a choice and Start by keyboard open quarter 1 with ten levers and no filled button until one is open", text(pg, "[data-qn]") == "Quarter 1 of 4" and pg.evaluate("document.querySelectorAll('[data-lever]').length") == 10 and filled(pg) == 0 and events(pg) == ["start"] and text(pg, "[data-goal]") == "A bigger firm", text(pg, "[data-qn]") + str(events(pg)))
    record("game", "the dashboard shows the target and how far the owner is", text(pg, "[data-target]") == "+1.5 million of revenue a year. So far: +0." and "for each extra one" in text(pg, ".over"), text(pg, "[data-target]"))
    record("game", "focus moves to the quarter's heading", pg.evaluate("document.activeElement === document.querySelector('[data-qn]')"))
    seen_events, one_button = [], True
    for q in range(1, 5):
        pg.keyboard.press("Tab"); pg.keyboard.press("Enter"); pg.wait_for_timeout(80)   # open the first lever
        one_button = one_button and filled(pg) == 1
        if q == 2:
            record("game", "a second pull of a lever costs half the hours and says the team runs more of it", text(pg, '[data-lever="1"] [data-cost]').startswith("15 hours") and "your team runs more of it" in text(pg, '[data-lever="1"] [data-warn]') and text(pg, '[data-lever="3"] [data-cost]').startswith("35 hours"), text(pg, '[data-lever="1"] [data-warn]'))
        pg.keyboard.press("Tab"); pg.keyboard.press("Enter"); pg.wait_for_timeout(80)   # pull it
        ev = pg.evaluate("(document.querySelector('[data-event]:not([hidden])') || {dataset: {}}).dataset.event")
        seen_events.append(ev)
        if ev == "retention":
            record("game", "the retention event says whether the account leads have plans", "Account plans: your account leads" in text(pg, '[data-event="retention"] [data-ev-state]'), text(pg, '[data-event="retention"] [data-ev-state]'))
        one_button = one_button and filled(pg) == 0
        pg.keyboard.press("Tab"); pg.keyboard.press("Enter"); pg.wait_for_timeout(80)   # the first answer
        if q == 1:
            said, why, bar = text(pg, "[data-said]"), text(pg, "[data-why-h]") + " " + text(pg, "[data-why]"), text(pg, "[data-bar]")
            record("game", "after the lever and the event the quarter says what happened and gives each change its cause", text(pg, "[data-report-h]") == "What happened in quarter 1" and "You pulled Account growth." in said and "What moved it:" in why and "Account growth, pulled in quarter 1: +140,000." in why, why[:160])
            record("game", "the recap keeps quarter 1 in the heading and reports the figure the owner chose", text(pg, "[data-qn]") == "Quarter 1 of 4" and "of revenue a year. Your target is to add 1.5 million." in bar and "gross profit" not in bar, text(pg, "[data-qn]") + " | " + bar)
        one_button = one_button and filled(pg) == 1
        pg.keyboard.press("Tab"); pg.keyboard.press("Enter"); pg.wait_for_timeout(120)  # go on
    record("game", "the four events are the four cross-cutters, one a quarter, and neither a hire nor a rebrand comes in quarter four", sorted(seen_events) == ["delivery", "position", "retention", "selling"] and seen_events[3] in ("retention", "selling"), str(seen_events))
    record("game", "never more than one filled button on a screen of the game", one_button)
    record("game", "tool_use is sent for start, each quarter and complete, once each and in order", events(pg) == ["start", "quarter-1", "quarter-2", "quarter-3", "quarter-4", "complete"], str(events(pg)))
    st = pg.evaluate("""() => { const e = document.querySelector('[data-screen="end"]'); const vis = (x) => x.offsetParent !== null;
        const pc = (t) => +t.trim().match(/(\d+)%(?:, as before)?$/)[1];
        return { shown: !e.hidden, fig: e.querySelector('[data-fig]').innerText.trim(), rows: e.querySelectorAll('[data-bridge] .rowm').length,
        strokes: e.querySelectorAll('.strokes path').length, dep: [0, 1, 2].map(i => [pc(e.querySelector(`[data-dep-n="${i}"]`).innerText), e.querySelectorAll(`[data-dep="${i}"] path.on`).length]),
        conc: e.querySelectorAll('[data-conc-marks] .sq').length, concInk: e.querySelectorAll('[data-conc-marks] .sq-ink').length, concText: e.querySelector('[data-conc]').innerText,
        h3: [...e.querySelectorAll('h3')].filter(vis).map(h => h.innerText.trim()), style: e.querySelector('[data-style]').innerText.trim(), bridge: e.querySelector('[data-bridge]').innerText,
        small: [...document.querySelectorAll('main button, main a.txtlink, main a.btn')].filter(x => x.offsetParent && x.getBoundingClientRect().height < 44).length }; }""")
    record("game", "the year shows the figure, the bridge, gross profit, the three numbers as sixty strokes and the biggest client as a hundred squares", st["shown"] and bool(re.match(r"^[+−]", st["fig"])) and st["rows"] >= 1 and st["strokes"] == 60 and st["conc"] == 100 and st["h3"] == ["The same year with one lever", "The revenue bridge", "Gross profit", "How much the firm depends on you", "Your biggest client"] and st["small"] == 0, str(st)[:300])
    record("game", "each of the three numbers draws one ink stroke for every 5%, so no two percentages look alike", all(on == round(v / 5) for v, on in st["dep"]) and len({on for _, on in st["dep"]}) == len({v for v, _ in st["dep"]}), str(st["dep"]))
    conc_to = float(re.search(r"to ([\d.]+)%", st["concText"]).group(1))
    record("game", "the biggest client's squares follow its share, one square for 1%", st["concInk"] == int(conc_to + 0.5) and st["concInk"] != 30, f"{st['concText']} {st['concInk']}")
    record("game", "the bridge names the quarters of each lever and the cause of lost revenue", "Account growth, quarters 1, 2, 3 and 4:" in norm(st["bridge"]) and "The 3% you took off for your biggest client" in norm(st["bridge"]) and "left or bought less" not in st["bridge"], norm(st["bridge"])[:200])
    record("game", "the year gives the owner a dry label for how they played", st["style"] == "You pulled one lever and saw it through.", st["style"])
    verdict = text(pg, "[data-verdict]")
    record("game", "the verdict is against the choice the owner made", verdict.startswith('You chose "A bigger firm".') and "Account growth, then Account growth" in text(pg, "[data-pattern]"), verdict)
    main_text = norm(pg.evaluate("document.querySelector('main').innerText"))
    record("game", "the page says it is a game with invented numbers, and shows no score and no currency sign", "It's a game." in main_text and "I made up every number." in main_text and not re.search(r"\bscore|[€$£]", main_text, re.I))
    # the replay: the same events and answers with one plain lever the owner left alone
    offer = text(pg, "[data-ghost-line]")
    pg.click("[data-replay]"); pg.wait_for_timeout(120)
    ghost = text(pg, "[data-ghost-fig]") + " | " + text(pg, "[data-ghost-say]")
    record("game", "one click replays the year with a plain lever the owner never pulled and says how far apart the two years finish", offer.startswith("You never pulled ") and " with only " in ghost and "of revenue a year." in ghost and ("the year you played" in ghost or "where you did" in ghost) and bool(re.search(r"You spent \d+\.", ghost)) and events(pg)[-1] == "replay" and filled(pg) == 1, ghost[:200])
    # copy, the result card and the challenge: nothing leaves but what the owner sends
    pg.click("[data-copy]"); pg.wait_for_timeout(150)
    clip = pg.evaluate("navigator.clipboard.readText()")
    r_link = re.search(r"(/tools/pull-one-lever/?#r=[0-9a-l]{7})$", clip)
    record("game", "Copy my result puts the year and its link on the clipboard", clip.startswith("Pull one lever: my year at Tarrow & Finch") and "Levers: Account growth" in clip and bool(r_link) and text(pg, "[data-done]").startswith("Copied."), clip[:80])
    pg.evaluate("navigator.share = undefined; navigator.canShare = undefined;")
    with pg.expect_download() as dl:
        pg.click("[data-image]")
    px = pg.evaluate("""() => { const c = document.querySelector('[data-card]'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let ink = 0, yellow = 0;
        for (let i = 0; i < d.length; i += 4) { if (d[i] < 40 && d[i + 1] < 40 && d[i + 2] < 50) ink++; else if (d[i] > 240 && d[i + 1] > 200 && d[i + 2] < 90) yellow++; }
        return [c.width, c.height, ink, yellow]; }""")
    record("game", "Save my result as an image draws the card on a canvas (ink, and yellow behind the label) and hands it over as a PNG", dl.value.suggested_filename == "pull-one-lever.png" and px[:2] == [1080, 1080] and px[2] > 20000 and 5000 < px[3] < 0.05 * 1080 * 1080 and events(pg)[-1] == "share", str(px))
    pg.click("[data-share]"); pg.wait_for_timeout(150)
    clip = pg.evaluate("navigator.clipboard.readText()")
    m = re.search(r"(/tools/pull-one-lever/?#c=[0-9a-z]{5})$", clip)
    record("game", "Challenge another owner copies a message that names the game, hides the levers and ends with the link to the same year", bool(m) and "Can you beat it?" in clip and "in Pull one lever" in clip and "made-up" not in clip and "Account growth" not in clip and events(pg).count("share") == 1, clip[-90:])
    fig = st["fig"]
    net = []
    # the challenge link: the same choice and the same events, the first owner's levers out of sight until the end
    pg2 = ctx.new_page(); pg2.on("request", lambda r: net.append(r.url) if r.method != "GET" else None)
    pg2.goto(base + (m.group(1) if m else "/tools/pull-one-lever#c=x")); pg2.wait_for_timeout(300)
    st2 = pg2.evaluate("""() => ({ setup: !document.querySelector('[data-screen="setup"]').hidden, dare: !document.querySelector('[data-dare]').hidden,
        goals: [...document.querySelectorAll('input[name="pol-goal"]')].map(r => [r.checked, r.disabled]), start: document.querySelector('[data-start]').disabled })""")
    dare = text(pg2, "[data-dare]")
    record("game", "a challenge link opens on the choice, locked to the challenger's, and shows their figure and none of their levers", st2 == {"setup": True, "dare": True, "goals": [[False, True], [True, False], [False, True], [False, True]], "start": False} and 'They chose "A bigger firm"' in dare and fig.lstrip("+") in dare and "Account growth" not in dare and events(pg2) == [] and filled(pg2) == 1, str(st2) + dare[:120])
    pg2.click("[data-start]"); pg2.wait_for_timeout(120)
    seen2 = play(pg2, (1, 1, 3, 4))
    record("game", "the challenged owner gets the same four events in the same order", seen2 == seen_events, f"{seen2} {seen_events}")
    vs = pg2.evaluate("""() => { const v = document.querySelector('[data-versus]'); return { shown: !v.hidden, rows: [...v.querySelectorAll('tbody tr')].map(r => [...r.children].map(c => c.innerText.trim())), line: v.querySelector('[data-vs-line]').innerText.trim(), btn: document.querySelector('[data-share]').innerText.trim() }; }""")
    rows = {r[0]: r[1:] for r in vs["rows"]}
    record("game", "when they finish, the two years show side by side with both owners' levers", vs["shown"] and len(vs["rows"]) == 8 and rows.get("Revenue added", ["", ""])[1] == fig and rows.get("Quarter 4") == ["Referrals", "Account growth"] and bool(re.match(r"^(You beat them by|They beat you by|You finished level)", vs["line"])) and vs["btn"] == "Challenge them back" and filled(pg2) == 1, str(vs)[:260])
    record("game", "a lever pulled in quarter four stays in the bridge with what is on its way", bool(re.search(r"Referrals, quarter 4: \+0 this year, \+[\d,.]+( million)? on its way", text(pg2, "[data-bridge]"))), text(pg2, "[data-bridge]")[:200])
    record("game", "the challenged owner's year sends tool_use like any other, and no request leaves the page", events(pg2) == ["start", "quarter-1", "quarter-2", "quarter-3", "quarter-4", "complete"] and net == [], str(events(pg2)) + str(net))
    pg2.click("[data-again]"); pg2.wait_for_timeout(150)
    record("game", "Play again after a challenge frees the choice and clears the link", pg2.evaluate("[!document.querySelector('[data-screen=\"setup\"]').hidden, location.hash, document.querySelector('[data-start]').disabled, document.querySelector('[data-dare]').hidden, [...document.querySelectorAll('input[name=\"pol-goal\"]')].some(r => r.disabled || r.checked)]") == [True, "", True, True, False])
    # a link with a result opens on the same year, told about someone else, and counts nothing
    pg2.goto(base + "/tools/"); pg2.goto(base + (r_link.group(1) if r_link else "/tools/pull-one-lever#r=x")); pg2.wait_for_timeout(300)
    st2 = pg2.evaluate("""() => { const e = document.querySelector('[data-screen="end"]'); return [!e.hidden, e.querySelector('[data-fig]').innerText.trim(), document.querySelector('[data-screen="setup"]').hidden,
        [...document.querySelectorAll('[data-own]')].every(x => x.hidden), !document.querySelector('[data-theirs]').hidden, document.querySelector('[data-ghost]').hidden, document.querySelector('[data-versus]').hidden]; }""")
    record("game", "a link with a result opens on that year, with Play it yourself in place of the owner's own buttons", st2 == [True, fig, True, True, True, True, True] and text(pg2, "[data-verdict]").startswith('They chose "A bigger firm".') and text(pg2, "[data-style]") == "They pulled one lever and saw it through." and "Another owner sent you" in text(pg2, "[data-shared]") and events(pg2) == [] and filled(pg2) == 1, str(st2) + text(pg2, "[data-verdict]"))
    pg2.click("[data-again-shared]"); pg2.wait_for_timeout(150)
    record("game", "Play it yourself goes back to the choice and clears the link", pg2.evaluate("[!document.querySelector('[data-screen=\"setup\"]').hidden, location.hash, document.querySelector('[data-start]').disabled]") == [True, "", True])
    for bad in ("#r=9zzzzzz", "#c=zzzzz", "#c=12"):
        pg2.goto(base + "/tools/"); pg2.goto(base + "/tools/pull-one-lever" + bad); pg2.wait_for_timeout(250)
        record("game", f"a link that is no game ({bad}) opens on the free choice", pg2.evaluate("[!document.querySelector('[data-screen=\"setup\"]').hidden, document.querySelector('[data-screen=\"end\"]').hidden, document.querySelector('[data-dare]').hidden, document.querySelector('[data-start]').disabled]") == [True, True, True, True])
    pg2.close()
    pg.click("[data-again]"); pg.wait_for_timeout(150)
    record("game", "Play again goes back to the choice", pg.evaluate("[!document.querySelector('[data-screen=\"setup\"]').hidden, document.querySelector('[data-start]').disabled]") == [True, True])
    # the page's own furniture
    st = pg.evaluate("""() => { const m = document.querySelector('main'); return { h2: [...m.querySelectorAll('h2')].map(h => h.innerText.trim()).pop(), links: m.querySelectorAll('a[href="/work-with-me"]').length, levers: m.querySelectorAll('.cant a[href="/growth-levers"]').length,
        forms: m.querySelectorAll('form, input[type=email]').length, ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => { try { return JSON.parse(s.textContent)['@type']; } catch (e) { return 'bad'; } }) }; }""")
    record("game", "the page ends with one link to /work-with-me and one to the Growth Levers page, has no form, and carries the Person and a WebApplication", norm(st["h2"]) == "What these numbers can't see" and st["links"] == 1 and st["levers"] == 1 and st["forms"] == 0 and st["ld"] == ["Person", "WebApplication"], str(st))
    pg.evaluate("() => { window.dataLayer.length = 0; document.addEventListener('click', (e) => e.preventDefault()); }")
    pg.click('main a[href="/work-with-me"]'); pg.wait_for_timeout(100)
    record("game", "the link pushes cta_click with its location", events(pg, "cta_click") == ["tool-pull-one-lever"], str(events(pg, "cta_click")))
    ctx.close()
    # a lever the cash doesn't allow can't be pulled: New markets twice leaves 140,000, and a third costs 180,000
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page(); pg.goto(url); pg.wait_for_timeout(250)
    pg.locator('input[name="pol-goal"]').first.check(force=True); pg.click("[data-start]")
    play(pg, (10, 10))
    pg.click('[data-lever="10"] .lv-b'); pg.wait_for_timeout(80)
    record("game", "a lever the cash doesn't cover says so and can't be pulled", pg.evaluate("document.querySelector('[data-pull=\"10\"]').disabled") and "this lever costs 180,000" in text(pg, '[data-lever="10"] [data-warn]'), text(pg, '[data-lever="10"] [data-warn]'))
    pg.click('[data-lever="7"] .lv-b'); pg.wait_for_timeout(80)
    warn = text(pg, '[data-lever="7"] [data-warn]')
    record("game", "a lever the hours don't cover says what the overtime costs before the owner pulls it", bool(re.search(r"You're \d+ hours short\. You'd take them from running the firm, and you'd lose [\d,.]+( million)? of revenue a year\.", warn)) and "15 of the 105 hours to start it" in warn, warn)
    pg.focus('[data-lever="1"] .lv-b'); pg.keyboard.press("ArrowDown")
    record("game", "the arrow keys walk the list of levers", pg.evaluate("document.activeElement.closest('[data-lever]').dataset.lever") == "2")
    ctx.close()
    # no JS: the game is hidden, and the page describes it and links to the tools
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
    pg = ctx.new_page(); pg.goto(url)
    st = pg.evaluate("[getComputedStyle(document.querySelector('.tool .app')).display, (document.querySelector('.tool .nojs') || {innerText: ''}).innerText, !!document.querySelector('.tool .nojs a[href=\"/tools\"]')]")
    record("game", "with JavaScript off the game is hidden and the page describes it, with a link to the tools", st[0] == "none" and "JavaScript" in st[1] and "four quarters" in st[1] and st[2], st[0] + " " + st[1][:60])
    ctx.close()
    # reduced motion: a new screen is there at once
    ctx = b.new_context(reduced_motion="reduce", viewport={"width": 390, "height": 844})
    pg = ctx.new_page(); pg.goto(url); pg.wait_for_timeout(250)
    pg.locator('input[name="pol-goal"]').first.check(force=True); pg.click("[data-start]")
    st = pg.evaluate("[document.getAnimations().filter(a => a.playState === 'running').length, getComputedStyle(document.querySelector('[data-screen=\"play\"]')).opacity]")
    record("game", "with reduced motion a new screen is there at once", st == [0, "1"], str(st))
    ctx.close()
    sm = "".join(f.read_text(encoding="utf-8") for f in DIST.glob("sitemap-*.xml"))
    live = (ROOT / "public" / "llms.txt").read_text(encoding="utf-8")
    record("game", "the sitemap, llms.txt and the /tools index list the game", "/tools/pull-one-lever/" in sm and "https://muscatazzopardi.com/tools/pull-one-lever/" in live and 'href="/tools/pull-one-lever"' in (DIST / "tools" / "index.html").read_text(encoding="utf-8"))
    r = subprocess.run(["node", "--input-type=module", "-e", GAME_SUMS], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    record("game", "the sums: a code plays back to the same year, the bridge adds up, a seed opens to its code, no hire or rebrand comes in quarter four, a second pull costs half, the replay keeps the events, and marketing every quarter tops no choice", r.stdout.strip() == "ok", (r.stdout + r.stderr)[:200])


# Node reads the game's TypeScript as it is (Node 23.6 or later).
GAME_SUMS = """
import * as G from './src/scripts/tools/lever-game.ts';
const bad = [];
const need = (ok, what) => { if (!ok) bad.push(what); };
const a = G.result(G.replay('11834a2')), b = G.result(G.replay('11834a2'));
need(a && b && a.code === '11834a2' && a.rev === b.rev && a.levers.join() === '1,8,3,4', 'a code plays back');
need(G.replay('1183') === null && G.replay('40000a0') === null && G.replay('11834m2') === null, 'a broken code');
// the bridge: last year, every lever, the pitches and every loss add up to this year
for (const code of ['11834a2', '02244c5', '39710bf', '26655f3', '11134a0']) {
  const r = G.result(G.replay(code));
  need(r && Math.abs(r.bridge.reduce((s, x) => s + x.v, G.START_REV * 4) + r.losses.reduce((s, x) => s + x.v, 0) - r.rev) < 5, 'the bridge of ' + code);
}
// a lever pulled in quarter four stays in the bridge with what is on its way
const late = G.result(G.replay('11134a0')).bridge.find((x) => x.n === 4);
need(late && late.v < 1 && late.way > 100 && late.qs.join() === '4', 'the quarter-four lever');
// the challenge seed
need(G.ORDER_COUNT === 12, 'twelve orders');
for (const code of ['11834a2', '39710b0', '00000l0', '31111af']) need(G.unseal(G.seal(code)) === (G.replay(code) ? code : null) && !G.seal(code).includes(code.slice(1, 5)), 'the seed of ' + code);
need(G.unseal('zzzzz') === null && G.unseal('abc') === null, 'a broken seed');
// fair events: neither the hire nor the rebrand in quarter four
for (let o = 0; o < G.ORDER_COUNT; o++) { const e = G.newGame(0, o).events; need(e[3] === 'retention' || e[3] === 'selling', 'order ' + o); }
// one lever at a time: a second pull costs half the hours and hands a number to the team; a new lever costs the switch
const g = G.newGame(1, 0);
need(G.leverCost(g, 1).hours === 30, 'first pull');
G.pull(g, 1); G.choose(g, 1);
need(G.leverCost(g, 1).hours === 15 && G.leverCost(g, 3).hours === 20 + G.SWITCH, 'second pull and switch');
const call = g.dep.call; G.pull(g, 1); G.choose(g, 1);
need(g.dep.call >= call + 15, 'the team takes the first call');
// a price rise reaches a quarter of the clients a quarter, from the quarter after the notice
const p = G.newGame(0, 0); G.pull(p, 2); const q1 = G.choose(p, 1); G.pull(p, 2); const q2 = G.choose(p, 1);
const price = (q) => q.parts.filter((x) => x.n === 2).reduce((s, x) => s + x.v, 0);
need(price(q1) === 0 && price(q2) > 0 && price(q2) < G.START.oth * 0.04 * 0.3, 'the price rise at renewal');
// the replay: the same choice, events and answers, one plain lever all year
for (const code of ['17906a2', '11834a2', '12340b3', '21111c9']) {
  const game = G.replay(code), gh = G.ghost(game);
  need(gh && G.PLAIN.includes(gh.lever) && gh.result.code === code[0] + String(gh.lever).repeat(4) + code.slice(5) && gh.result.events.join() === G.result(game).events.join(), 'the replay of ' + code);
}
need(!G.result(G.replay('17906a2')).levers.includes(G.ghost(G.replay('17906a2')).lever), 'the replay pulls a lever the owner left alone');
// the Safer bar is a real cut: at least two and a half points
need(G.BARS[2][0] >= 2.5, 'the Safer bar');
for (let goal = 0; goal < 4; goal++) for (let o = 0; o < G.ORDER_COUNT; o++) for (let x = 0; x < 16; x++) {
  const m = G.replay(`${goal}6666${String.fromCharCode(97 + o)}${x.toString(16)}`);
  if (m && G.result(m).tier === 2) bad.push('marketing every quarter wins');
}
console.log(bad.length ? 'not ok: ' + [...new Set(bad)].join('; ') : 'ok');
"""


# Where a lever's title sits against the two sticky bars, and what the index says.
LAND_JS = """(id) => { const d = document.getElementById(id); const h = d.querySelector('.nm').getBoundingClientRect(); const ix = document.querySelector('[data-lever-index]');
  const i = ix.getBoundingClientRect(); const b = document.querySelector('[data-site-bar]').getBoundingClientRect(); const cur = ix.querySelector('a[aria-current]'); const c = cur ? cur.getBoundingClientRect() : null;
  return { bar: [b.top, b.bottom], idx: [i.top, i.bottom], title: [h.top, h.bottom], vh: innerHeight, vw: innerWidth, open: d.open, hash: location.hash,
    cur: cur ? cur.dataset.to : null, curIn: !!c && c.left >= 0 && c.right <= innerWidth }; }"""


def landed(st, lever_id):
    """The title is fully below the menu and the index and on the screen, the lever is open and the index marks it."""
    return (st["bar"][0] == 0 and st["idx"][0] == st["bar"][1] and st["title"][0] >= st["idx"][1] and st["title"][0] <= st["idx"][1] + 60
            and st["title"][1] <= st["vh"] and st["open"] and st["cur"] == lever_id and st["curIn"])


def check_lever_index(b, base):
    """The index of the ten on /growth-levers: on the first screen under the menu at 1440 and 390, sticky all the way down,
    names from levers.ts, and every way of reaching a lever lands with its title below the two bars. No stock photos."""
    for vw, vh in ((1440, 900), (390, 844)):
        reqs = []
        pg = b.new_page(viewport={"width": vw, "height": vh})
        pg.on("request", lambda r: reqs.append(r.url))
        pg.goto(base + "/growth-levers"); pg.wait_for_timeout(500)
        st = pg.evaluate("""() => { const all = document.querySelectorAll('[data-lever-index]'); const ix = all[0]; const r = ix.getBoundingClientRect(); const b = document.querySelector('[data-site-bar]').getBoundingClientRect();
            const row = ix.querySelector('[data-swipe]'); const t = (e) => e.textContent.trim().replace(/\\s+/g, ' '); const first = ix.querySelector('a').getBoundingClientRect(); const cs = getComputedStyle(ix);
            return { n: all.length, old: document.querySelectorAll('.idx').length, y: scrollY, top: r.top, bottom: r.bottom, h: r.height, barBottom: b.bottom, vh: innerHeight, pos: cs.position, shadow: cs.boxShadow, radius: cs.borderRadius,
              groups: [...ix.querySelectorAll('.grp')].map(g => [t(g.querySelector('.gn')), g.querySelectorAll('a').length]), links: [...ix.querySelectorAll('a')].map(a => [a.getAttribute('href'), t(a)]),
              names: [...document.querySelectorAll('main details[data-lever-section]')].map(d => ['#' + d.id, t(d.querySelector('.nm'))]), marked: ix.querySelectorAll('a[aria-current]').length,
              firstIn: first.left >= 0 && first.right <= innerWidth && first.top >= b.bottom && first.bottom <= innerHeight, swipes: row.scrollWidth > row.clientWidth, rows: new Set([...ix.querySelectorAll('a')].map(a => Math.round(a.getBoundingClientRect().top))).size,
              sw: document.documentElement.scrollWidth, small: [...ix.querySelectorAll('a')].filter(a => a.getBoundingClientRect().height < 44).length }; }""")
        record("levers-page", f"at {vw} the index of the ten is on the first screen, straight under the menu, before any scroll", st["n"] == 1 and st["y"] == 0 and st["top"] == st["barBottom"] and st["bottom"] <= st["vh"] / 4 and st["firstIn"] and st["pos"] == "sticky", str(st))
        record("levers-page", f"at {vw} the index is the only one, and it lists the ten in three groups (3-5-2) with the names the page shows", st["old"] == 0 and st["groups"] == [["Deepen", 3], ["Widen", 5], ["Transform", 2]] and len(st["links"]) == 10 and st["links"] == st["names"], str(st["groups"]) + str(st["links"][:3]))
        record("levers-page", f"at {vw} the index has no shadow and no rounded corner, every link is 44px tall, and no lever is marked above the list", st["shadow"] == "none" and st["radius"] == "0px" and st["small"] == 0 and st["marked"] == 0, str(st))
        if vw < 760:
            record("levers-page", f"at {vw} the index is one row about 44px tall that a reader swipes, and the page does not scroll sideways", st["h"] <= 46 and st["rows"] == 1 and st["swipes"] and st["sw"] == vw, str(st))
        else:
            record("levers-page", f"at {vw} the index is a compact strip, 72px tall at most", st["h"] <= 72 and not st["swipes"], str(st["h"]))
        ids = [h[1:] for h, _ in st["links"]]
        # every lever from the index, starting at the top of the page (before the reader has reached the list)
        bad = []
        for lever_id in ids:
            pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(80)
            a = pg.locator(f'[data-lever-index] a[data-to="{lever_id}"]')
            a.scroll_into_view_if_needed(); a.click(); pg.wait_for_timeout(300)
            s = pg.evaluate(LAND_JS, lever_id)
            if not (landed(s, lever_id) and s["hash"] == "#" + lever_id):
                bad.append(f"{lever_id} {s}")
        record("levers-page", f"at {vw} a click on each of the ten in the index opens the lever, writes its address and lands with its title fully below the menu and the index", not bad, " | ".join(bad[:2]))
        # the index stays put all the way down
        tops = []
        for f in (0.3, 0.6, 0.97):
            pg.evaluate("(f) => window.scrollTo(0, Math.round((document.documentElement.scrollHeight - innerHeight) * f))", f); pg.wait_for_timeout(120)
            tops.append(pg.evaluate("[document.querySelector('[data-site-bar]').getBoundingClientRect().top, document.querySelector('[data-lever-index]').getBoundingClientRect().top - document.querySelector('[data-site-bar]').getBoundingClientRect().bottom]"))
        record("levers-page", f"at {vw} the index stays under the menu a third of the way, past the middle and at the foot of the page", tops == [[0, 0]] * 3, str(tops))
        html = pg.content()
        pics = pg.evaluate("[document.querySelectorAll('main .shot').length, [...document.querySelectorAll('main img')].map(i => i.getAttribute('src'))]")
        record("levers-page", f"at {vw} the page has no stock photo: no /images/levers/ request or markup, and the portrait in the close is its only picture", not [u for u in reqs if "/images/levers/" in u] and "/images/levers/" not in html and pics == [0, ["/images/portrait-cutout.png"]], str(pics) + str([u for u in reqs if "/images/levers/" in u]))
        pg.close()
        # every lever from its own address
        bad = []
        for lever_id in ids:
            pg = b.new_page(viewport={"width": vw, "height": vh})
            pg.goto(f"{base}/growth-levers#{lever_id}"); pg.wait_for_timeout(700)
            s = pg.evaluate(LAND_JS, lever_id)
            if not landed(s, lever_id):
                bad.append(f"{lever_id} {s}")
            pg.close()
        record("levers-page", f"at {vw} each of the ten addresses (/growth-levers#account-growth and the rest) loads with the lever open and its title below the two bars", not bad, " | ".join(bad[:2]))
        # from Home's lever bar
        pg = b.new_page(viewport={"width": vw, "height": vh})
        pg.goto(base + "/"); pg.wait_for_timeout(2400)
        more = pg.locator(".lb .lb-more"); more.scroll_into_view_if_needed(); more.click(); pg.wait_for_url("**/growth-levers#account-growth"); pg.wait_for_timeout(900)
        s = pg.evaluate(LAND_JS, "account-growth")
        record("levers-page", f"at {vw} Home's \"More on Account growth\" lands on the lever with its title below the two bars", landed(s, "account-growth"), str(s))
        pg.close()
    # without JavaScript the index is still there and its links still land below the bars (the CSS heights stand in)
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 1440, "height": 900})
    pg = ctx.new_page(); pg.goto(base + "/growth-levers#in-person"); pg.wait_for_timeout(300)
    s = pg.evaluate("""() => { const h = document.querySelector('#in-person .nm').getBoundingClientRect(); const i = document.querySelector('[data-lever-index]').getBoundingClientRect(); return [i.top, i.bottom, h.top, h.bottom, innerHeight]; }""")
    record("levers-page", "with JavaScript off an address still lands with the lever's title below the menu and the index", s[2] >= s[1] and s[3] <= s[4], str(s))
    ctx.close()


def check_levers_page(b, base):
    """/growth-levers, second pass: the embedded calculator, the ten levers as details with their addresses, the asks, and the page without JavaScript."""
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(base + "/growth-levers"); pg.wait_for_timeout(300)
    h = pg.evaluate("document.documentElement.scrollHeight")
    record("levers-page", "the page is under half the first pass's 26,122px at 1440", h < 13061, str(h))
    st = pg.evaluate("""() => { const d = [...document.querySelectorAll('main details[data-lever-section]')];
        return { n: d.length, ids: d.map(x => x.id).slice(0, 2), open: d.filter(x => x.open).map(x => x.id), imgs: document.querySelectorAll('main .shot img').length,
          asks: [...document.querySelectorAll('main [data-cta-location]')].map(a => a.dataset.ctaLocation), stories: document.querySelectorAll('main .proof li').length,
          proofBeforeLevers: !!(document.querySelector('main .proof').compareDocumentPosition(document.querySelector('main .ten')) & 4) }; }""")
    record("levers-page", "ten levers, each a details with its own address, Account growth open", st["n"] == 10 and st["ids"] == ["account-growth", "pricing-and-packaging"] and st["open"] == ["account-growth"], str(st))
    record("levers-page", "three proof stories come before the ten levers", st["stories"] == 3 and st["proofBeforeLevers"], str(st))
    record("levers-page", "an ask at the top, after the calculator (with its link to discuss the numbers), after the proof and at the close", st["asks"] == ["growth-levers-top", "tool-money-on-the-table-discuss", "growth-levers-table", "growth-levers-proof", "growth-levers"], str(st["asks"]))
    one = pg.evaluate("""() => { const m = document.querySelector('main'); const idx = document.querySelector('[data-lever-index]'); const wk = [...document.querySelectorAll('.cross .wk')].map(b => Math.round(b.getBoundingClientRect().top));
        return { ranges: m.querySelectorAll('input[type=range]').length, kind: /kindness/i.test(m.innerText), depths: /About three weeks/.test(m.innerText),
          idx: idx ? [...idx.querySelectorAll('a')].map(a => a.getAttribute('href')) : [], sticky: idx ? getComputedStyle(idx).position : '',
          wk: [wk.length, new Set(wk).size, wk[0] === wk[1], wk[2] === wk[3]],
          kinds: [...document.querySelectorAll('main .proof .kind')].map(k => k.textContent.trim()), full: !!document.querySelector('main .proof a[href="/work-with-me#stories"]'),
          bodies: document.querySelectorAll('main .proof .copy, main .proof .para').length,
          step: [...document.querySelectorAll('#pricing-and-packaging .step a')].map(a => a.getAttribute('href')) }; }""")
    record("levers-page", "the page teaches: no sliders (they are on /tools), no kindness section (it is on About) and no list of the audit's depths (Work with me)", one["ranges"] == 0 and not one["kind"] and not one["depths"], str(one))
    record("levers-page", "a sticky index of the ten jumps to every lever", one["sticky"] == "sticky" and len(one["idx"]) == 10 and one["idx"][:2] == ["#account-growth", "#pricing-and-packaging"], str(one["idx"]) + one["sticky"])
    record("levers-page", "the index is outside <main>, so it sticks for the whole page", pg.evaluate("!document.querySelector('main [data-lever-index]') && document.querySelector('[data-lever-index]').parentElement === document.body"))
    record("levers-page", "the four toggles sit two by two, so none wraps alone", one["wk"] == [4, 2, True, True], str(one["wk"]))
    record("levers-page", "the proof is a compact strip: three numbers, each with its kind of proof, and a link to the stories in full", one["kinds"] == ["A client’s result, anonymized", "Switch, my own firm", "A client, anonymized: meetings booked at one event"] and one["full"] and one["bodies"] == 0, str(one["kinds"]))
    record("levers-page", "an open lever ends with the previous lever, the next one and a link to itself", one["step"] == ["#account-growth", "#reactivation", "#pricing-and-packaging"], str(one["step"]))
    pg.click("#partnerships summary"); pg.wait_for_timeout(200)
    record("levers-page", "a lever opened by hand puts its address in the address bar", pg.evaluate("location.hash") == "#partnerships" and pg.evaluate("document.querySelector('#partnerships').open") is True, pg.evaluate("location.hash"))
    pg.click('#partnerships .step a[data-step][href="#marketing"]'); pg.wait_for_timeout(300)
    nx = pg.evaluate("""[document.querySelector('#partnerships').open, document.querySelector('#marketing').open, (document.querySelector('[data-lever-index] a[aria-current]') || {textContent: ''}).textContent.trim().replace(/\\s+/g, ' ')]""")
    record("levers-page", "Next closes the lever, opens the next one and the index marks it", nx == [False, True, "6 Marketing"], str(nx))
    pg.hover("#referrals summary"); pg.wait_for_timeout(150)
    record("levers-page", "under the pointer a lever's name takes the yellow ground", pg.evaluate("getComputedStyle(document.querySelector('#referrals summary .nm')).backgroundColor") == YELLOW)
    pg.mouse.move(5, 5)
    record("levers-page", "no photograph slots are left on the page", st["imgs"] == 0, str(st["imgs"]))
    pg.click('main .br a[href="#reactivation"]'); pg.wait_for_timeout(150)
    record("levers-page", "a link to a lever opens it", pg.evaluate("document.querySelector('#reactivation').open") is True)
    record("levers-page", "the embedded calculator opens on its labelled example", pg.evaluate("[document.querySelector('.calc [data-eg]').textContent.trim().startsWith('A worked example.'), document.querySelector('[data-fig]').textContent]") == [True, "7,300,000"])
    pg.click(".calc [data-clear]"); pg.fill("#spend-0", "250000"); pg.fill("#share-0", "40"); pg.wait_for_timeout(100)
    calc = pg.evaluate("""[document.querySelector('[data-fig]').textContent, document.querySelector('[data-send]').hidden, document.querySelector('[data-send-btn]').getBoundingClientRect().height >= 44, document.querySelector('main').querySelectorAll('form, input[type=email]').length]""")
    record("levers-page", "the embedded calculator reads 375,000 for 250k at a 40% share, offers to send the figure, and asks for no email", calc == ["375,000", False, True, 0], str(calc))
    pg.evaluate("""() => { window.__copied = null; Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); Object.defineProperty(navigator, 'clipboard', { value: { writeText: (t) => { window.__copied = t; return Promise.resolve(); } }, configurable: true }); }""")
    pg.click("[data-send-btn]"); pg.wait_for_timeout(100)
    copied = pg.evaluate("window.__copied") or ""
    record("levers-page", "without a share sheet the sentence and the page's address are copied", "375,000" in copied and copied.endswith("https://muscatazzopardi.com/growth-levers") and "Copied" in pg.evaluate("document.querySelector('[data-send-done]').textContent"), copied[:120])
    pg.close()
    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.goto(base + "/growth-levers"); pg.wait_for_timeout(300)
    record("levers-page", "on a phone the list starts closed", pg.evaluate("document.querySelectorAll('main details[data-lever-section][open]').length") == 0)
    pg.goto(base + "/growth-levers#account-growth"); pg.wait_for_timeout(300)
    record("levers-page", "an address with #account-growth opens that lever on a phone", pg.evaluate("document.querySelector('#account-growth').open") is True)
    pg.close()
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
    pg = ctx.new_page(); pg.goto(base + "/growth-levers")
    st = pg.evaluate("""[getComputedStyle(document.querySelector('.calc')).display, document.querySelector('main').innerText.includes('\u00f7'), document.querySelector('#account-growth').open, getComputedStyle(document.querySelector('.weak')).display]""")
    record("levers-page", "with JavaScript off the calculator gives way to the paper sum, Account growth is open and the toggles are hidden", st == ["none", True, True, "none"], str(st))
    ctx.close()


def check_one_job(b, base):
    """Each page has one job: the stories in full on Work with me only, kindness in full on About only, the broken drawings mended, and every essay linked to its tool once."""
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(base + "/"); pg.wait_for_timeout(400)
    st = pg.evaluate("""() => { const p = document.querySelector('main .proof'); const bar = document.querySelector('.problem .bar').getBoundingClientRect(); const h = document.querySelector('.problem h2').getBoundingClientRect();
        return { kinds: [...p.querySelectorAll('.kind')].map(k => k.textContent.trim()).length, full: !!p.querySelector('a[href="/work-with-me#stories"]'), bodies: p.querySelectorAll('.copy, .para, .pic').length,
          barRight: Math.round(bar.right), barLeft: Math.round(bar.left), headLeft: Math.round(h.left), vw: innerWidth }; }""")
    record("one-job", "Home shows the compact proof strip, with a link to the stories in full", st["kinds"] == 3 and st["full"] and st["bodies"] == 0, str(st))
    record("one-job", "Home's yellow bar ends inside the page, on the same margins as the heading", st["barLeft"] == st["headLeft"] and st["barRight"] == st["vw"] - st["headLeft"], str(st))
    pg.goto(base + "/work-with-me"); pg.wait_for_timeout(300)
    st = pg.evaluate("""() => { const p = document.querySelector('#stories'); return p ? [p.querySelectorAll('.st').length, p.querySelectorAll('.kind').length, p.querySelectorAll('.para').length] : null; }""")
    record("one-job", "Work with me tells the three stories in full at #stories, each with its kind of proof", bool(st) and st[0] == 3 and st[1] == 3 and st[2] >= 7, str(st))
    pg.goto(base + "/about"); pg.wait_for_timeout(300)
    st = pg.evaluate("""() => { const p = document.querySelector('.path').getBoundingClientRect(); const lines = [...document.querySelectorAll('.path .ln')].map(l => Math.round(l.getBoundingClientRect().right));
        return { belief: document.querySelector('.belief h2').innerText.replace(/\\s+/g, ' ').trim(), ticks: [...document.querySelectorAll('.path .axis .tick b')].map(t => t.textContent), right: Math.round(document.querySelector('.path .axis').getBoundingClientRect().right), lines, vw: innerWidth }; }""")
    record("one-job", "About keeps the kindness line", st["belief"] == "Growth and kindness are not a trade-off.", st["belief"])
    record("one-job", "About's path has a labelled axis (2016 to Today) and every line ends on it, inside the page", st["ticks"] == ["2016", "2018", "2020", "2022", "2024", "2026", "Today"] and st["right"] < st["vw"] and all(abs(x - st["right"]) <= 2 for x in st["lines"]), str(st))
    want = {"how-much-of-your-clients-spend-goes-to-your-competitors": "/tools/money-on-the-table", "why-does-a-busy-b2b-firm-swing-between-feast-and-famine": "/tools/owner-dependence", "commodities": "/tools/price-rise-and-discount", "which-growth-lever-is-holding-back-your-b2b-firm": "/tools", "kindness": "/tools", "four-day-week": "/tools"}
    got = {}
    for slug in want:
        pg.goto(f"{base}/writing/{slug}"); pg.wait_for_timeout(200)
        got[slug] = pg.evaluate("""() => { const a = [...document.querySelectorAll('.article header .tool a')]; const first = document.querySelector('.article .body p'); return [a.length, a[0] && a[0].getAttribute('href'), !!(a[0] && first && (a[0].compareDocumentPosition(first) & 4))]; }""")
    record("one-job", "every essay links once, before its text, to its matching tool", all(got[s] == [1, want[s], True] for s in want), str(got))
    pg.close()


RESEARCH = {
    "what-b2b-firms-hire-to-grow": {"number": "64%", "links": ["/growth-levers"], "sample": "6,436"},
    "who-comes-back-to-the-stand": {"number": "29%", "links": ["/tools/quotes-gone-quiet"], "sample": "1,617"},
    # do-b2b-homepages-all-sound-the-same is draft until its editorial rewrite lands
}


def published_slugs(folder):
    out = []
    for f in sorted((ROOT / "content" / folder).glob("*.md")):
        if not re.search(r"^draft:\s*true", f.read_text(encoding="utf-8"), re.M):
            out.append(f.stem)
    return out


def check_resources(b, base):
    """Playbooks became Resources: the redirects, the index with its two groups, three research pages with their In short, date, sample, method, drawings and Dataset, and no link left to /playbooks."""
    red = (ROOT / "public" / "_redirects").read_text(encoding="utf-8") if (ROOT / "public" / "_redirects").exists() else ""
    rules = [ln.split() for ln in red.splitlines() if ln.strip() and not ln.startswith("#")]
    record("resources", "public/_redirects sends /playbooks and /playbooks/* to /resources/:splat with a 301",
           ["/playbooks", "/resources", "301"] in rules and ["/playbooks/*", "/resources/:splat", "301"] in rules, red)
    stale = [f.relative_to(DIST).as_posix() for f in DIST.rglob("*.html") if re.search(r'href="/playbooks', f.read_text(encoding="utf-8"))]
    stale += [f.relative_to(ROOT).as_posix() for d in ("src", "content") for f in (ROOT / d).rglob("*") if f.is_file() and f.suffix in (".astro", ".ts", ".md") and re.search(r"\]\(/playbooks|href=\"/playbooks|href: '/playbooks", f.read_text(encoding="utf-8"))]
    record("resources", "no link to /playbooks is left in dist, src or content", not stale, str(stale[:5]))
    record("resources", "/playbooks is no longer a built route", not (DIST / "playbooks").exists())
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(base + "/resources"); pg.wait_for_timeout(300)
    hrefs = pg.evaluate("[...document.querySelectorAll('main h2 a')].map(a => a.getAttribute('href'))")
    heads = pg.evaluate("[...document.querySelectorAll('main section > h2')].map(h => h.textContent.trim())")
    want_r = [f"/research/{s}" for s in RESEARCH]
    want_p = [f"/resources/{s}" for s in published_slugs("playbooks")]
    record("resources", "/resources lists every published research piece and playbook, Research first", all(h in hrefs for h in want_r + want_p) and heads == ["Research", "Playbooks"] and hrefs.index(want_r[0]) < hrefs.index(want_p[0]), f"{hrefs} {heads}")
    txt = norm(pg.evaluate("document.querySelector('main').innerText"))
    record("resources", "/resources opens with the intro and shows each finding's date and sample", norm("Research I've run and playbooks you can use on your own firm. Every finding says when I ran it, what I counted and how you can check it.") in txt and txt.count("Collected November 28, 2026.") == len(RESEARCH), txt[:200])
    for slug in published_slugs("playbooks"):
        pg.goto(f"{base}/resources/{slug}"); pg.wait_for_timeout(200)
        idx = pg.evaluate("[...document.querySelectorAll('.end .more a')].map(a => [a.getAttribute('href'), a.textContent.trim()])")
        record("resources", f"/resources/{slug} ends with the link 'More resources' to /resources", idx == [["/resources", "More resources"]], str(idx))
    for slug, want in RESEARCH.items():
        route = f"/research/{slug}"
        pg.goto(base + route); pg.wait_for_timeout(300)
        st = pg.evaluate("""() => { const a = document.querySelector('.article'); const body = a.querySelector('.body');
            const words = a.innerText.replace(/\\s+/g, ' ').trim().split(' ').slice(0, 60).join(' ');
            const bq = body.querySelector('blockquote'); const f = body.querySelector('.facts');
            const ids = [...body.querySelectorAll('h2')].map(h => [h.id, h.textContent.trim()]);
            return { words, short: !!(bq && bq.querySelector('strong') && bq.querySelector('strong').textContent.startsWith('In short')), shortFirst: !!bq && body.firstElementChild.contains(bq),
              facts: f ? f.innerText.replace(/\\s+/g, ' ') : '', ids, drawings: body.querySelectorAll('.dr').length, squares: body.querySelectorAll('.dr .sq').length,
              hrefs: [...body.querySelectorAll('.go a')].map(x => x.getAttribute('href')), time: !!body.querySelector('.facts time[datetime="2026-11-28"]') }; }""")
        record("research", f"{route}: the main number ({want['number']}) is in the first 400 words", want["number"] in pg.evaluate("document.querySelector('.article').innerText.replace(/\\s+/g, ' ').trim().split(' ').slice(0, 400).join(' ')"), "")
        mhref = pg.evaluate("(document.querySelector('.facts a') || {}).getAttribute ? document.querySelector('.facts a').getAttribute('href') : ''")
        record("research", f"{route}: it shows the date collected, the sample and a link to its data and method note", "November 28, 2026" in st["facts"] and want["sample"] in st["facts"] and st["time"] and mhref == f"{route}/method/" and not any(i == "how-i-counted" for i, _ in st["ids"]), str(st["ids"]) + st["facts"] + mhref)
        mres = pg.goto(f"{base}{route}/method/"); pg.wait_for_timeout(200)
        mtxt = pg.evaluate("document.querySelector('main').innerText")
        record("research", f"{route}/method/: the data and method note is a page with its table and caveats", bool(mres) and mres.status == 200 and "Caveats" in mtxt and pg.evaluate("!!document.querySelector('main table')"), mtxt[:120])
        pg.goto(base + route); pg.wait_for_timeout(300)
        record("research", f"{route}: two or three drawings in unit squares, and the links to the matching tool or lever", 2 <= st["drawings"] <= 3 and st["squares"] >= 100 and st["hrefs"] == want["links"], str(st["drawings"]) + str(st["hrefs"]))
        blocks = pg.evaluate("[...document.querySelectorAll('script[type=\"application/ld+json\"]')].map(s => { try { return JSON.parse(s.textContent); } catch (e) { return {'@type': 'bad'}; } })")
        types = [d.get("@type") for d in blocks]
        ds = next((d for d in blocks if d.get("@type") == "Dataset"), {})
        ar = next((d for d in blocks if d.get("@type") == "Article"), {})
        ok = "Person" in types and "Article" in types and ds.get("creator") == {"@id": "https://muscatazzopardi.com/#richard"} and all(ds.get(k) for k in ("temporalCoverage", "measurementTechnique", "variableMeasured", "name", "description")) and ar.get("author") == {"@id": "https://muscatazzopardi.com/#richard"} and ar.get("image", "").endswith(f"/og/research/{slug}-v2.png")
        record("research", f"{route}: Article and Dataset JSON-LD with temporalCoverage, measurementTechnique, variableMeasured and Richard as creator", ok, str(types))
        html = pg.content()
        names = re.search(r"FABTECH|RAPID \+ TCT|PPMA", html, re.I)  # the shows are named in the method note only (Richard, 29 Nov 2026)
        record("research", f"{route}: no show or exhibitor name", names is None, names.group(0) if names else "")
    llms = (ROOT / "public" / "llms.txt").read_text(encoding="utf-8")
    sm = "".join(f.read_text(encoding="utf-8") for f in DIST.glob("sitemap-*.xml"))
    record("research", "llms.txt and the sitemap list every published research piece", all(f"/research/{s}/" in llms and f"/research/{s}/" in sm for s in RESEARCH), "")
    pg.close()


def check_og():
    """Every built page carries absolute, versioned og:image and twitter:image tags that point at a card in dist/."""
    bad = []
    for f in sorted(DIST.rglob("*.html")):
        h = f.read_text(encoding="utf-8")
        def meta(attr, name):
            m = re.search(r'<meta (?:property|name)="%s" content="([^"]*)"' % re.escape(name), h)
            return m.group(1) if m else None
        img, tw = meta("property", "og:image"), meta("name", "twitter:image")
        ok = (img and img == tw and re.fullmatch(r"https://muscatazzopardi\.com/og/[\w/-]+-v2\.png", img)
              and (DIST / img.split("muscatazzopardi.com/")[1]).exists()
              and meta("", "og:image:width") == "1200" and meta("", "og:image:height") == "630" and meta("", "og:image:alt")
              and meta("", "twitter:card") == "summary_large_image")
        if not ok:
            bad.append(f.relative_to(DIST).as_posix())
    record("og", "every page has absolute versioned og:image/twitter:image, size, alt and summary_large_image", not bad, str(bad))


def check_leverbar_short_phone(b, base):
    """375x667: tapping any lever shows its line in view without the reader scrolling. (The line sits under the tapped lever's group.)"""
    ctx = b.new_context(viewport={"width": 375, "height": 667}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); pg.goto(base + "/"); pg.wait_for_timeout(2400)
    pg.tap('.lb button[data-lever="1"]'); pg.wait_for_timeout(150)  # clear the default (Account growth), so every tap below selects
    for n in (1, 2, 4, 8, 10):
        sel = f'.lb button[data-lever="{n}"]'
        pg.evaluate("(sel) => document.querySelector(sel).scrollIntoView({block: 'center'})", sel); pg.wait_for_timeout(150)
        pg.tap(sel); pg.wait_for_timeout(300)
        st = pg.evaluate("""() => { const l = document.querySelector('.lb [aria-live]'); const r = l.getBoundingClientRect(); return [l.textContent.trim().length, r.top, r.bottom, innerHeight, document.querySelectorAll('.lb [aria-live]').length]; }""")
        record("leverbar", f"at 375x667 a tap on lever {n} shows its line in view (one live region)", st[0] > 40 and st[1] >= 0 and st[2] <= st[3] and st[4] == 1, str(st))
        pg.tap(sel); pg.wait_for_timeout(150)
    ctx.close()


def check_banner_phone(b, base):
    """390x844 with the consent box showing: the home banner's button ends above the consent box's top, and nothing scrolls sideways."""
    ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); pg.goto(base + "/"); pg.wait_for_timeout(2400)
    st = pg.evaluate("""() => { const c = document.querySelector('#consent'); const k = document.querySelector('.banner .btn'); if (!k) return null;
        return [c && !c.hidden ? c.getBoundingClientRect().top : innerHeight, k.getBoundingClientRect().bottom, document.documentElement.scrollWidth, innerWidth, !!c && !c.hidden]; }""")
    record("banner", "at 390x844 the home banner button ends above the consent box (box showing, no sideways scroll)", bool(st) and st[4] and st[1] <= st[0] and st[2] <= st[3], str(st))
    ctx.close()


def sloplint(base, routes):
    if not SLOPLINT.exists():
        record("sloplint", "sloplint --render passes", False, f"missing {SLOPLINT}")
        return
    env = dict(os.environ)
    env["NODE_PATH"] = subprocess.run("npm root -g", shell=True, capture_output=True, text=True).stdout.strip()
    # The Hallmark stamp and its waivers live in the layout and LeverBar. Sloplint reads them from source files
    # (it does not read them from a URL), so those files go in with every URL; only the URL's own findings count.
    stamps = [str(ROOT / "src" / "layouts" / "BaseLayout.astro"), str(ROOT / "src" / "components" / "LeverBar.astro")]
    for route in routes:
        r = subprocess.run(["node", str(SLOPLINT)] + stamps + ["--url", base + route, "--genre", "editorial", "--scope", "page"],
                           capture_output=True, text=True, env=env, encoding="utf-8")
        mine, section = [], None
        for ln in (r.stdout + r.stderr).splitlines():
            if ln and not ln.startswith(" "):
                section = "url" if ln.startswith("http") else "src"
            if section == "url" and ln.strip():
                mine.append(ln.strip())
            elif "REJECTED" in ln:
                mine.append(ln.strip())  # a waiver that no longer holds is a failure everywhere
        fails = [ln for ln in mine if re.match(r"FAIL\s", ln)]
        reflex = [ln for ln in mine if re.match(r"REFLEX\s", ln)]
        rejected = [ln for ln in mine if "REJECTED" in ln]
        if route == "/mjbizcon":
            # Accepted by ruling: the survey is fourteen tap rows (a hand-held form, not a landing page), so its one button sits
            # below the 1280x800 fold on purpose (44b) and it has no hero to center (REFLEX 79).
            fails = [ln for ln in fails if not re.match(r"FAIL\s+44b\b", ln)]
            reflex = [ln for ln in reflex if not re.match(r"REFLEX\s+79\b", ln)]
        pending = not composition_done(route)
        # Gate 58 (word density) is accepted on text-heavy routes and on pages still to be rewritten.
        gate58 = [ln for ln in fails if re.match(r"FAIL\s+58\b", ln)] if (pending or (route.startswith(GATE58_ACCEPTED) or route in GATE58_ACCEPTED_EXACT)) else []
        hard = [ln for ln in fails if ln not in gate58] + rejected
        # Reflex gates judge how a page is composed. Pages whose copy and layout Task 5 still rewrites get warnings, not failures.
        label = f"{route} passes sloplint --render"
        if not hard and (pending or not reflex):
            for ln in gate58 + (reflex if pending else []):
                print(f"WARN  sloplint: {route} {ln[:110]}")
            record("sloplint", label, True)
        else:
            record("sloplint", label, False, " | ".join((hard + reflex)[:6]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=4325)
    ap.add_argument("--urls", help="file with one route per line (default: every page in dist/)")
    ap.add_argument("--no-serve", action="store_true", help="a preview server is already running on --port")
    ap.add_argument("--skip-sloplint", action="store_true")
    ap.add_argument("--only-leverbar", action="store_true", help="run the lever bar checks on / and nothing else")
    a = ap.parse_args()
    if a.urls:
        routes = [ln.strip() for ln in Path(a.urls).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    else:
        routes = routes_from_dist()
    base = f"http://127.0.0.1:{a.port}"
    record("setup", "/specimen is not in the route list", "/specimen" not in routes, str(routes))
    proc = None
    if not a.no_serve:
        proc = subprocess.Popen("npm run preview -- --host 127.0.0.1 --port %d" % a.port, shell=True, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        if not wait_for(base + "/"):
            record("setup", f"preview server answers on {base}", False)
        else:
            try:
                from playwright.sync_api import sync_playwright
            except ImportError:
                import site
                sys.path.append(site.getusersitepackages())
                from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                b = pw.chromium.launch()
                if a.only_leverbar:
                    routes = []
                for route in routes:
                    try:
                        check_route(b, base, route)
                    except Exception as e:  # a route that cannot load is a failure, not a crash
                        record("setup", f"{route} loads and runs every check", False, repr(e)[:160])
                try:
                    check_leverbar(b, base)
                except Exception as e:
                    record("leverbar", "the lever bar checks run to the end", False, repr(e)[:200])
                if not a.only_leverbar:
                    try:
                        check_leverbar_short_phone(b, base)
                    except Exception as e:
                        record("leverbar", "the 375x667 lever bar checks run to the end", False, repr(e)[:200])
                    for fn in (check_copy, check_forms, check_mjbizcon, check_schema, check_consent, check_tracking, check_banner_phone, check_tools, check_benchmark, check_game, check_levers_page, check_lever_index, check_one_job, check_resources):
                        try:
                            fn(b, base)
                        except Exception as e:
                            record("setup", f"{fn.__name__} runs to the end", False, repr(e)[:200])
                    for fn in (check_og, check_functions_bytes, check_spelling, check_lever_gate):
                        try:
                            fn()
                        except Exception as e:
                            record("setup", f"{fn.__name__} runs to the end", False, repr(e)[:200])
                b.close()
            if not a.skip_sloplint and not a.only_leverbar:
                sloplint(base, routes)
    finally:
        if proc:
            subprocess.run(f"taskkill /F /T /PID {proc.pid}", shell=True, capture_output=True)
    fails = results.count(False)
    print(f"\n{len(results) - fails} passed, {fails} failed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
