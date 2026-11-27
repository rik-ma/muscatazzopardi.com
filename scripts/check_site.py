"""Checks for the site's design-system port (stage 3).

Usage:  py -I scripts/check_site.py [--port 4325] [--urls FILE] [--no-serve] [--skip-sloplint]

Serves dist/ with `npm run preview` (build first with `npm run build`), then runs the generic web
assertions of system/scripts/check.py over a list of routes at eight viewports. The routes come from
--urls (one path per line) or, by default, from every page in dist/.
The browser-side JavaScript lives in scripts/checks/*.js.
Also checks: copy verbatim against the masters in content/pages, the forms' hooks and endpoints, the Functions byte-identical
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
PRICE_EXEMPT = ("/writing/", "/playbooks/")
# Gate 58 (word density) is accepted by ruling on text-heavy routes only.
# Text pages whose words are the content (essays, the indexes with their descriptions, Now, About, the long landing pages).
GATE58_ACCEPTED = ("/writing", "/playbooks", "/now", "/cannabis", "/work-with-me", "/growth-levers", "/about")
# Home only (an exact match, since every route starts with "/"): home: the lever bar is an interactive data component whose ten labels count as words; accepted by ruling.
GATE58_ACCEPTED_EXACT = ("/",)

# Routes whose copy and composition are final (Task 5). Every other route gets its Reflex (page-composition) gates as
# warnings; add a route here when it is done. Essays and playbooks are done by prefix.
COMPOSITION_DONE = ("/", "/growth-levers", "/work-with-me", "/about", "/contact", "/now", "/cannabis", "/writing", "/playbooks", "/404")
COMPOSITION_DONE_PREFIXES = ("/writing/", "/playbooks/")


def composition_done(route):
    return route in COMPOSITION_DONE or route.startswith(COMPOSITION_DONE_PREFIXES)

results = []
sys.stdout.reconfigure(encoding="utf-8")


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
      };
    }""")


def check_leverbar(b, base):
    url = base + "/"
    # desktop, mouse and keyboard
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(url); pg.wait_for_timeout(2400)  # let the tally draw end
    st = bar_state(pg)
    record("leverbar", "at rest nothing is selected and the line is the prompt", st["pressed"] == [] and st["blocks"] == [] and st["live"] == PICK_LINE, str(st))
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
    pg.evaluate("window.scrollTo(0, document.querySelector('.lb').getBoundingClientRect().top + scrollY - 20)"); pg.wait_for_timeout(200)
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
            for label in ("Your name", "Work email", "Your company", "What growth are you after? (optional)", "Ask for a call", "Ask for a 30-minute call", "For suppliers to the cannabis industry, after MJBizCon."):
                record("copy", f"/cannabis shows \"{label}\"", norm(label) in text, label)
    # site.md: 404, newsletter, footer
    pg.goto(base + "/missing-page-for-the-404-check"); pg.wait_for_timeout(250)
    t404 = norm(pg.evaluate("document.body.innerText"))
    record("copy", "404 shows the site.md heading and body", "Nothing here." in t404 and norm("The page you were after has moved, or never existed. Start again from the home page.") in t404, t404[:80])
    pg.goto(base + "/about"); pg.wait_for_timeout(250)
    foot = norm(pg.evaluate("document.querySelector('footer').innerText"))
    need = ["New essays by email.", "I send one when I've written something worth your time.", "Subscribe", "Richard Muscat Azzopardi", "Fractional Chief Growth Officer", "Work with me", "Contact", "Now", "Playbooks", "LinkedIn"]
    record("copy", "the footer shows the site.md newsletter and links", all(n in foot for n in need), "; ".join(n for n in need if n not in foot))
    record("copy", "the footer has no Gozo line and no email address", "Gozo" not in foot and "@" not in foot, foot[:120])
    nav = pg.evaluate("[...document.querySelectorAll('#primaryNav a')].map(a => a.textContent.trim())")
    record("copy", "the nav reads Home, Work with me, Growth Levers, Writing, About, Contact", nav == ["Home", "Work with me", "Growth Levers", "Writing", "About", "Contact"], str(nav))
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
          "sunrise", "midrise", "highrise", "lowrise"}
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
                    for fn in (check_copy, check_forms, check_schema, check_consent, check_tracking, check_banner_phone):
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
