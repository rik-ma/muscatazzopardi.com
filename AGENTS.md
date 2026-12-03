# muscatazzopardi.com — repo instructions

Personal, purely educational site of Richard Muscat Azzopardi. Astro 5,
static output, deployed to Cloudflare Pages. This file travels with every
Claude Code (and AGENTS.md-reading) session that touches this repo.

## Design law

The site runs on the personal identity system (stage 2, ported in stage 3):
`C:/Claude/RMA/Site/redesign/system/` (read `guidelines.html` first; the rules,
sizes and breakpoints are all there). Paper ground, ink, one sodium yellow
(behind ink only), Archivo for statements and labels, Newsreader for reading
text, a tally of ten strokes. No dark mode and no theme toggle. No cards,
shadows, rounded corners, gradients, icons or emoji. One 6px ink rule per page
(the banner's base), one filled button per screen, a text link for the second
action. Archivo stretch follows size: 62% at 110px and above, 74% from 28px to
109px, 100% below.

**The sticky menu (28 Nov 2026).** The menu row (`SiteHeader.astro`, with `SiteNav`) stays at the top of every page
while the reader scrolls: `position: sticky`, paper ground, a 1px `--line` at its base (the system allows 1px rules), no
shadow, and never a second heavy rule. Its height is `--bar-h`, set in `BaseLayout.astro`: 72px, 56px on a phone, and the
banner's own heights on Home. `html` sets `scroll-padding-top` to `--bar-h` plus `--idx-h` (the lever index, where a page
has one), so nothing a reader jumps or tabs to lands under a bar. Anything else that sticks sits below the row:
`top: calc(var(--bar-h) + ...)`, never `top: 0`. On Home the row lies over the yellow banner (`SiteHeader`'s `over` prop:
a fixed paper layer under the banner and the sticky row above it, no script), so the banner scrolls away and the row
stays on paper; while the banner passes under it the row is yellow (`html.scrolled` without `html.past-banner`, both set in BaseLayout's head script). The phone menu
is the same overlay as before. `/cannabis` (bare) keeps its wordmark-only row, sticky too.

**Styles.** Only `src/styles/tokens.css` is global (font faces, tokens, base,
type roles, grid, grounds). Everything else is scoped inside the Astro
component that owns it.

**Components** (`src/components/`): `Banner`, `Dateline` (built, placed on no
page), `Tally`, `LeverBar`, `Button`, `TextLink`, `SiteHeader`, `SiteNav`,
`SiteFooter`, `ArticleLayout`, `Portrait`, `ProofSentence`, plus `Newsletter`
and `Stories`. The component specimen page is not in the repo any more: its live
dateline was visible by URL, so it left the release build (27 Nov 2026). Match
components against `C:/Claude/RMA/Site/redesign/system/web/components.html`
instead. Do not add a `/specimen` route back; any dev-only page goes outside
`src/pages`.

**Syncing with the system.** Two files are copies:
- `src/data/tally.json` comes from `system/data/tally.json`. Copy it over when
  the strokes change (Richard's pencil tally). `Tally.astro` reads it; there is
  no Marketing highlight anywhere.
- `src/styles/tokens.css` follows `system/tokens.css` (the font paths point at
  `/fonts/`). Change a token in the system first, then here.
Fonts are the three variable files in `public/fonts/` (Archivo, Newsreader roman
and italic). `scripts/generate-og.py` embeds Archivo from there; the old
`scripts/og-fonts/` faces are unused.

**Checking.** `npm run build`, then `py -I scripts/check_site.py` serves `dist/`
with `npm run preview` and checks every route at eight viewports (fonts,
overflow, one heavy rule, stretch by size, one filled button per screen,
forbidden strings and client names, the menu row still at the top after a scroll, reduced motion, no-JS, sloplint). The
browser-side JavaScript is in `scripts/checks/`. Client names are read from
`system/scripts/private-names.txt`, never copied here.

## Writing law

Every piece of public-facing prose on this site — essay bodies, playbook
copy, research pages, page copy, meta descriptions, OG titles, the llms.txt summary — must
pass `C:/claude/writing-guide-no-llm-tells.md` before it ships. This is
not optional and does not need to be asked for. In short: no em-dash
overuse, no "it's not X, it's Y" contrast pairs, no neat rule-of-three
padding, no dramatic one-sentence paragraphs, none of the banned words
(navigate, landscape, leverage, holistic, robust, seamless, delve,
nuanced, bespoke, and the rest of the list in the guide), vary sentence
length inside paragraphs, and prefer specifics — names, numbers, dates —
over abstractions. Run the guide's mechanical checklist before treating a
draft as final.

## The thesis word

**Kindness.** The site's spine is "growth and kindness are not a
trade-off" (since 27 Nov 2026 a display line on About; Home now leads with the offer). Every piece of writing should be consistent
with that thesis, or at least not contradict it. Don't reach for a
synonym in copy that's meant to echo the thesis — the word is kindness,
not decency, niceness, or compassion.

## The never-showcase rule

This site never names a client and never showcases client work. No case
studies, no logos, no "results we got for X." **No client name, past or
present, may appear anywhere in this repo** — not in copy, not in code
comments, not in commit messages, not in filenames. (Richard knows which
engagement prompted this rule; this file deliberately does not record
it.) Richard's expertise is demonstrated through
open-sourced methodology instead: essays that explain how he thinks, and
Playbooks — practical frameworks (like the 20-Point Commercial Analysis)
that readers can run on their own businesses with zero reference to who
they were built for. If a draft essay or playbook edges toward describing
a real, identifiable engagement, generalize it before it ships.

**Exception (Richard, 27 Nov 2026): anonymized proof stories.** Short stories
of real work, with one approved number each, live in `src/data/stories.ts`
(master `content/pages/stories.md`, component `src/components/Stories.astro`).
Still no client names (Switch, Richard's own firm, is the only named one), and
nothing that identifies a client inside its own market. Do not add the "never
pitch Switch" or "no cloud AI" lines to any page: Richard removed them on purpose.

## Where content lives (moved — do not use src/content)

All editable content is in the top-level **`content/`** folder, not
`src/content` (which no longer exists). The collection loaders in
`src/content.config.ts` glob these paths:

- `content/essays/*.md` → the `writing` collection (routes at `/writing/<slug>`)
- `content/playbooks/*.md` → the `playbooks` collection (`/resources/<slug>`; the section is called Resources since 29 Nov 2026,
  and `public/_redirects` sends `/playbooks` and `/playbooks/:slug` there with a 301. The word "playbook" stays where it means one)
- `content/research/*.md` → the `research` collection (`/research/<slug>`, listed on `/resources`; see "Research pages" below)
- `content/pages/*.md` → **not a collection.** Human-readable master copies
  of the Home / About / Now / Contact prose, plus `site.md` (global text:
  the newsletter box, footer byline, contact-form labels/messages, 404).
  For Richard to edit. They are edit-then-sync: changing them does NOT change
  the site by itself. When Richard edits one, port the words into the matching
  `src/pages/*.astro`, `src/layouts/BaseLayout.astro`, or
  `src/components/Newsletter.astro`.
- `content/README.md` explains this to Richard.

**Newsletter placement:** the `Newsletter.astro` component renders inside the
footer in `BaseLayout.astro`, so it appears on every page (subscribe after
reading any post). It is NOT in `index.astro` anymore. Its copy is mirrored in
`content/pages/site.md`.

**Positioning and Home (settled 27 Nov 2026, supersedes the July thesis-first home):**
Richard is a **Fractional Chief Growth Officer**. The offer is the paid
**Growth Levers Audit** (four to six weeks, scoring a business on the growth
levers) followed by delivery with the client's team. Core message: marketing is
one of ten levers. Home's hero is the approved headline "Marketing is only one
of ten ways to grow." (`src/pages/index.astro`; master `content/pages/home.md`).
"Growth and kindness are not a trade-off" moved to About as a display
line, and About is its only home. No prices anywhere. Decisions log:
`C:/Claude/RMA/Site/offer-decisions.md`.

**The growth levers:** `src/data/levers.ts` is the single source (names, one
line each, groups, count). The framework is ten levers in three groups (3 Deepen,
5 Widen, 2 Transform), plus four cross-cutters (position and reputation, selling,
delivery capacity, retention) that cut across all ten. The cross-cutters are not
levers: never add the ten and the four together. Pages render from it; never hard-code lever names.
Richard may refresh the tool, so every page that mentions the levers or the
count is listed in the register in `offer-decisions.md`: update it when you add one.
Never publish the method (scoring, diagnosis, choosing).

**One job for each page (28 Nov 2026, after two whole-site reviews).** Home convinces, Growth Levers teaches, Work with
me sells, About builds trust, Tools do. So: the proof stories are told in full once, on `/work-with-me#stories`
(`offer/ProofFull.astro`); Home and Growth Levers show the compact strip (`components/ProofStrip.astro`: number, the line
under it, the kind of proof) with a link there. "Growth and kindness are not a trade-off" is on About only. Calculators
are on `/tools`, except money on the table, which Growth Levers embeds. The audit's three depths are on Work with me
only. Every proof says what kind it is, in `stories.ts` (`kind`): a client's result, anonymized; Switch, his own firm;
for "6 of 12", meetings booked at one event. Brackwell is always "a made-up firm". Sections share one rhythm: 72px
(`--s-12`) above and below on a wide screen, 56px (`--s-10`) on a phone. Every essay links once, under its byline, to
its matching tool (`toolFor` in `src/data/related.ts`; a `tool:` line in the frontmatter overrides the match).

**The lever bar on Home** opens with Account growth selected (or the lever in the address, `/#reactivation`), shows an
ink line under a lever on hover, and under the line offers Previous lever, Next lever and "More on <lever>", which goes
to that lever's address on `/growth-levers`. The default selection pushes no `lever_select`.

**The Growth Levers page (27 Nov 2026; one-job pass 28 Nov 2026).** `/growth-levers` puts the argument, the reader's own
figure, the proof and the ask first, then the ten levers as a list to compare. Order: the top (headline, what an owner
gets, name and title, one row of six squares), money on the table (six clients, "19 of 36", then the calculator from
`/tools`, embedded as the same component, `src/components/tools/MoneyTable.astro`, and the first ask), the compact proof
strip on ink (`components/ProofStrip.astro`) with the second ask as a text link, who has to say yes (`Distance.astro`:
Reach, with the names in a key under it), the ten levers (`TenLevers.astro`: one `<details>` each, with its own address such as
`#account-growth`; closed it shows "Start with" and "Wrong lever when", open it shows the line, the parts, the
Brackwell example and links to the previous lever, the next one and itself; Account growth is open at the start, and
`levers.ts` writes an opened lever's address into the address bar), the four that cut across (four toggles, two by
two), the three numbers (drawn with Brackwell's figures; a reader counts their own on `/tools/owner-dependence`), how the
work runs, what your numbers might mean and the close. Rules that hold the page together:
- One color meaning in every drawing: ink is yours, yellow is money that isn't yours yet, grey is the owner's hand or a
  client who went quiet. Every drawing explains something; none is there to fill a column.
- Two drawings in one hand are the page's identity, by Richard's choice (`src/components/levers/`): the Table
  (`Table.astro`, geometry in `table.ts`, with `Units.astro` counting in its squares) is the money, and Reach
  (`Reach.astro`) is the distance and the page's mark. Reach's `fan` and `phone` layouts set nothing at an angle: a number
  stands level at the end of each stroke, the three groups are named once on the ground line and the four arcs once at
  the left edge. Its `mark` layout sits beside the byline. Never replace Reach with a chart. `LeverMark.astro` is off the
  page and kept for the book.
- What the page says about each lever beyond `levers.ts` is in `src/data/lever-details.ts`. Its public and private line is
  framework v2.2, section 11: parts, questions, the bridge and one worked example are public; how one lever is chosen
  over another, the weighting and the finance work are not. There is no "best when" column for that reason.
- Brackwell Controls is a made-up firm and every line about it carries that label.
- The index of the ten (`levers/LeverIndex.astro`, 28 Nov 2026) is on the first screen and stays under the menu the
  whole way down, so a reader sees that the page goes on past the calculator. It is the page's only index and sits in
  BaseLayout's `under-header` slot, outside `<main>`. The levers stand in their three groups, numbered, with names from
  `levers.ts`: a strip of two lines from 1320px (where every name fits), one 44px row to swipe below that; no name wraps. `levers.ts` marks the lever a reader
  is on (yellow behind ink, an ink line under it), brings it into view in the row, opens a lever a link points at, and
  measures the index into `--idx-h`. A lever lands with its title below both bars from the index, from Home's "More on
  <lever>" and from its own address: `html`'s `scroll-padding-top` holds the two heights and `.lv` adds 16px of air in
  `scroll-margin-top`. Do not put the heights back into `scroll-margin-top` as numbers.
- No stock photos (Richard, 28 Nov 2026: they made no sense in context). The portrait in the close is the page's only
  picture. `public/images/levers/` holds a note and no images; do not add photo slots back.
- Asks use wording from the masters only ("See how the audit works", "Write to me about the audit", "Write to me"). No
  prices. One filled button per screen: the top, after the calculator and the close; the ask after the proof is a text link.
- Without JavaScript every lever still opens (native `<details>`), the calculator is replaced by its paper sum
  (`tools/MoneySum.astro`) and the toggles stay hidden. `check_site.py` runs `check_levers_page`, `check_lever_index`
  (the index on the first screen at 1440 and 390, every lever's title below the bars after a click, from its address
  and from Home, no `/images/levers/` request) and `check_one_job`.

**Nav:** Home, Work with me, Growth Levers, Tools, Writing, About, Contact. Now
and Resources (research and playbooks, `/resources`) live in the footer, and Tools is there too.

**/cannabis:** unlisted landing page for suppliers to the cannabis industry
(MJBizCon), built on BaseLayout's `bare` prop (wordmark only, no nav or
newsletter), noindex, left out of the sitemap, `_headers` and llms.txt. It
sells the Growth Levers Audit; the one ask is a 30-minute call via a form that
posts to /api/contact (Turnstile action `contact`).

**/mjbizcon (added 28 Nov 2026):** unlisted three-question survey for suppliers Richard meets at MJBizCon (he hands over
his phone or shares the link). Same bare layout, noindex, sitemap, `_headers` and llms.txt treatment as `/cannabis`.
Answers are full-width radio rows (48px or taller, yellow behind ink when chosen) plus an optional email, one filled
button, posted as JSON to `functions/api/survey.ts` (Turnstile action `survey`, answers checked against short codes,
KV binding `SURVEYS`, key `mjbizcon-2026:<ISO ts>:<8 hex>`, no IP or user agent stored). `src/scripts/survey.ts` keeps
answers in `localStorage` while there is no network and resends them (fresh token each) on `online` and at the next
load; "Next person" resets the form; success pushes `survey_submit { survey }` with no answers. After the show,
`node scripts/survey-export.mjs [dir]` writes `survey-mjbizcon-2026.csv` (holds emails, default
`C:\Claude\RMA\Site\growth\research\mjbizcon-2026\`, git-ignored, never commit) and a totals-only JSON beside it. The
QR code for the link lives in that same folder. Master: `content/pages/mjbizcon.md` (edit then sync).

**Owner tools (`/tools`, added 27 Nov 2026):** five calculators for owners, each its own page under
`src/pages/tools/` on the shared shell `src/components/tools/ToolPage.astro` (the no-JavaScript sum and the close; the
fields, sliders, unit marks and the large figure are styled in `tools/kit.css`, for anything inside `.kit`). The
money-on-the-table table is its own component, `tools/MoneyTable.astro`, because `/growth-levers` shows it too; it ends
with "Send this figure to someone at your firm" (the phone's share sheet, or a copy), which sends nothing to the site. Masters: `content/pages/tools/<slug>.md` and `index.md` (edit then sync).
`money-on-the-table` (share of wallet, drawn as a table of squares), `price-rise-and-discount` (the old discount
calculator's sums, both ways) and `owner-dependence` (the foundation's three numbers as tally strokes, grey for the
owner and ink for the firm), `client-concentration` (the top three clients as rows of twenty squares, what losing the
biggest does to gross profit and to the months of overhead paid, a row of twelve squares) and `quotes-gone-quiet` (the
quotes nobody chased, one square a proposal: ink won, yellow nobody chased, outline chased and lost; it adds a second
close link to `/growth-levers#reactivation` through `ToolPage`'s `extra` prop). Both new tools read money through
`parseMoney` in `marks.ts` (250k, 1.2m). Rules: the whole result shows at once and no tool asks for an email; nothing an owner
types leaves the browser, with one opt-in exception (below); no currency sign (the price check runs on these routes); never show how the audit scores or
weighs anything; every tool ends with what the numbers can't see and a text link to `/work-with-me`
(`data-cta-location="tool-<slug>"`); no filled button. Each pushes `tool_use` `{tool, step}` (`start`, `complete`, and `share` on money on the table) from
`src/scripts/tools/marks.ts`, which also draws the squares in the tally's hand. The tools are in the main nav (after Growth
Levers, since 28 Nov 2026), the footer, the sitemap and llms.txt. Every tool opens on a worked example for a made-up firm
with about 18 million in revenue (`tools/Example.astro`: the label "A worked example.", a sentence on what the reader is looking at and that nothing typed leaves the page, and an outline button, "Clear and use my numbers"; outline buttons are `<Button variant="alt">`, an ink line on paper, which the one-filled-button check does not count, by Richard's call on 29 Nov 2026 that the next step should look like a button); the
example reports no `tool_use` until the owner types. Under every result `tools/Actions.astro` offers "Copy a summary"
(plain text to the clipboard, `tool_use` step `copy`) and "Discuss these numbers", a link to `/contact?from=<slug>`;
`contact.astro` then starts the message with one line that names the tool. The link never carries a figure. Money on the
table also keeps a running total row by row and says how it counts ("How I count it."). OG cards: `scripts/generate-og.py` reads each master's `og-title` line and writes
`public/og/tools/<slug>-v2.png`. `check_site.py` runs `check_tools` on all five.

**The opt-in benchmark (added 28 Nov 2026; study 3 in `C:/Claude/RMA/Site/growth/research-plan/RESEARCH-PLAN.md`).** The
rule "nothing an owner types leaves the browser" has one exception, on `owner-dependence` and `quotes-gone-quiet` only
(`<Actions benchmark />`): after the owner has typed their own figures (never on the example), an invitation under the actions (why compare, and what
happens at 50 owners) with an outline button, "Add my result to the benchmark", opens an inline panel with no modal. The panel lists, as plain text, exactly what goes out, and
its one filled button, "Send it", sends it. Nothing leaves before that click. What goes: the tool slug, the result in
bands (owner dependence: each of the three numbers, which are already tenths; quotes: the share of lost quotes nobody
chased to the nearest 10% and the win rate to the nearest 5%), a revenue band the owner picks (`lt5`, `5-10`, `10-25`,
`25-50`, `gt50`, `na`) and, added by the server from `request.cf`, the country. Never a raw figure, a money amount, a name,
an email, the IP or the user agent. Client: `src/scripts/tools/benchmark.ts` (Turnstile action `benchmark`; `tool_use` step
`benchmark`, no figures). Server: `functions/api/benchmark.ts`, which verifies Turnstile first, checks every field against an
allow-list (400), stores one row per send in D1 (binding `tool_benchmarks`, database `tool-benchmarks`, schema in
`migrations/0001_benchmarks.sql`, applied with `npx wrangler d1 migrations apply tool-benchmarks --remote`) and answers 501
without the binding. POST returns `{ok, n}`; `GET /api/benchmark?tool=<slug>` returns `{n}` below 50 and `{n, bands}` from
50 (counts per band, never rows), and the page fetches it only when n is 50 or more, then draws "You against {n} owners" as
unit squares (one column per tenth, ink for the owner's band). The one-button rule holds: "Send it" is on screen only while
the panel is open, and a tool has no other filled button. `check_tools` stubs `/api/benchmark` and checks all of this.

## How to add an essay

1. Create `content/essays/<slug>.md` with frontmatter:
   ```yaml
   ---
   title: "Sentence-case title"
   description: "One or two sentences, used as the meta description and RSS summary."
   date: 2026-07-05
   draft: true
   ---
   ```
2. Write the body in Markdown, first person, Rik's voice. Run it against
   the writing guide before flipping `draft` to `false`.
3. Set `draft: false` when it's ready to publish. Draft entries are
   excluded from the writing index, the RSS feed, and OG generation.
4. Run `python scripts/generate-og.py` to render its OG card to
   `public/og/<slug>-v2.png` (skips anything still marked `draft: true`).
5. `npm run build` and spot-check the rendered page and its social card
   before deploying.

Playbooks follow the identical process in `content/playbooks/`
instead — same schema, same script, same draft gate. The 20-point analysis is `draft: true` on purpose (Switch IP): do not publish it.

## Research pages (added 29 Nov 2026)

Each finding is one master in `content/research/<slug>.md` and one page at `/research/<slug>`. Frontmatter: the usual title,
description, date and draft, plus `collected` (day the data was collected), `sample` (one line), `sampleSize`, `covers`
(Dataset `temporalCoverage`), `measurement`, `variables`, `links` (the matching tool or lever, shown after "What I'd make of
it"), `related` or `lever` for the mark, and `order`. The body is the In short box, then `## What I'd make of it` (Rik, first
person, two or three paragraphs) and `## How I counted` (method and every caveat from the method notes). The page
(`src/pages/research/[...slug].astro`) splits the rendered HTML at the `##` headings and puts the facts block (collected,
sample, method link) and the figures with no marker after the In short box. The figures are data in `src/data/research-figures.ts`
(type `AnyFig`), one component each in `src/components/research/`, picked by `Figure.astro` from `type`. No chart library, no
script needed to read any of them, scoped styles only. Unit squares are the owner tools' (`src/scripts/tools/marks.ts`): ink is
the group the figure counts, yellow a second group, an outline the rest.

**Figures inside the text.** An author puts a marker on its own line in the master, with a blank line each side:
`<div data-fig="swap-by-trade"></div>`. The page splits each section's HTML at the marker and draws the figure whose `id` is
`swap-by-trade` there. A marker with no matching `id`, or used twice, stops the build. A figure with no `id` (or whose id no
marker uses) goes after the facts block, as the drawings always did. (`id`, not `key`: `key` is the legend on `squares` and `rows`.)

**Figure types** (all have `alt`, a plain-text label for screen readers, and an optional `id`):
- `squares` (`type` may be left out; `Drawing.astro`): `say`, `panels` of `{fig, label, counts, cols?}`, `key` (the legend).
- `rows` (`Rows.astro`): `say`, `rows` of `{label, fig, note?, value, second?}` in the order given (`value` and `second` are
  percent; 20 squares a row, so a square is 5%, set `squares` to change that), `key`. Label over squares on a phone.
- `shots` (`Shots.astro`): `say`, `items` of `{src, alt, width, height, reveal}`; images live in
  `public/images/research/<slug>/`. Under each image a native `<details>` "Which trade?" opens on `reveal`. Three across when the
  figure is 760px wide or more (the article column from about 1440), two from 520px, one on a phone; lazy images; a 1px `--line`
  border is the only chrome.
- `pairs` (`Pairs.astro`): `say`, `pairs` of `{trade, a, b, verdict: 'Could swap' | "Couldn't swap", stops?}`. Two columns, stacked
  on a phone; "Could swap" is the one yellow highlight.
- `mock` (`Mock.astro`): `say?`, `before` and `after` of `{label, headline, sub}`, `firm?` (wordmark, default Brackwell
  Controls) and a required `note` that says the firm is made up. HTML and CSS, no images; stacked on a phone.
- `compare` (`Compare.astro`): `say?`, `items` (exactly two) of `{src, alt, width, height, label}`, stacked on a phone.
Article and Dataset JSON-LD (creator is the Person `@id`), an OG card at `public/og/research/<slug>-v2.png`
(`scripts/generate-og.py`), llms.txt (and its master) and the sitemap.
Rules: the main number is in the first 60 words; no show, exhibitor, firm or client name anywhere. Real headlines may appear
inside `pairs` and `shots` figures, with every firm name, logo, phone, email and address blurred or removed, and never tied to
a firm. No other quoted headline, and none in running text. The homepage study says "300 B2B firms found through local search
in the US and UK" and never "owner-led" or a size band; the audit's scoring and method are never shown. Draft essays that go
with each finding are in `content/essays/` (`draft: true`).
`check_site.py` runs `check_resources`.

## Voice

First person throughout. He signs off as **Rik** in prose, but appears as
**Richard Muscat Azzopardi** in page titles, bylines, and schema/meta
tags. Warm, direct, specific — see the writing guide's section 6 for what
his voice sounds like in practice (self-correction in parentheses, naming
what he's against concretely, earning short sentences after longer
build-up, no hedging).

## Stack notes

- Astro 5, static output (`astro build` → `dist/`), Cloudflare Pages
  target.
- Content collections: `writing`, `playbooks` and `research`, glob-loaded Markdown
  from the top-level `content/` folder (see "Where content lives" above),
  shared schema in `src/content.config.ts` (`title`, `description`,
  `date`, `draft`).
- `BaseLayout.astro` handles the header (banner slot or the running head), nav, footer,
  and OG/meta tags. Pass
  it `ogImage="/og/<slug>-v2.png"` from any page with its own social card;
  it falls back to `/og/default-v2.png` otherwise.

## Deployment and Git — READ BEFORE DEPLOYING OR TOUCHING REMOTES

The site is **LIVE on Cloudflare Pages** (project `muscatazzopardi`,
account `richard@muscatazzopardi.com`). Two facts a new session gets wrong
if it doesn't read this:

**1. Deploy is DIRECT UPLOAD, not git-connected. This is a deliberate,
settled decision (July 2026) — do not "helpfully" switch it to a
git-connected Pages project.** Cloudflare can't convert project types
anyway, so connecting git would mean recreating the project, re-adding the
secret, and migrating the domain, for a workflow benefit that doesn't apply
here (Richard edits by asking Claude; Claude deploys). If Richard ever
explicitly asks for push-to-deploy, that's the only time to revisit it.

**2. GitHub is BACKUP / HISTORY ONLY.** Pushing to GitHub does NOT deploy
anything. Deploying does NOT require GitHub. They're independent.

### The standard change→live flow

```
# 1. make the change (edit content/ or src/), then:
npm run build
# 2. if an essay, playbook or research page was added or renamed, first:
python scripts/generate-og.py
# 3. deploy the built site:
npx wrangler pages deploy dist --project-name muscatazzopardi --branch main --commit-dirty=true
# 4. commit + push to GitHub for backup/history:
git add -A && git commit -m "..." && git push
```

### Git / GitHub specifics (a multi-account trap lives here)

- Remote: `https://github.com/rik-ma/muscatazzopardi.com` (account `rik-ma`).
- Commit identity is set locally to `Richard Muscat Azzopardi
  <richard@muscatazzopardi.com>` — keep it; do not commit as any other email.
- **The trap:** this Windows machine also had cached credentials for a
  different GitHub account, `rik-switch`. Git Credential Manager will
  silently hand back `rik-switch` and cause `403 denied to rik-switch` on
  push. A `rik-ma` fine-grained token is now stored in Windows Credential
  Manager, so normal `git push` works. If a push ever 403s as
  `rik-switch` again, the fix is to clear the github.com credential and
  re-store the `rik-ma` token — never commit or paste a token into files
  that get tracked or into chat.

### Cloudflare specifics

- Project `muscatazzopardi`, direct-upload. Deploy config in
  `wrangler.toml`: `pages_build_output_dir = ./dist`, the `SUBSCRIBERS`
  KV binding (newsletter), and `[vars]` `CONTACT_TO` / `CONTACT_FROM`
  (both `richard@muscatazzopardi.com`).
- `RESEND_API_KEY` is an encrypted Pages **secret** on the project (set via
  `wrangler pages secret put`, never in `wrangler.toml`). Pages captures
  secrets at deploy time, so **redeploy after changing a secret.**
- Functions: `functions/api/contact.ts` (Resend email) and
  `functions/api/subscribe.ts` (writes to KV; also emails Richard on each
  NEW subscriber via Resend, best-effort in `waitUntil`, reusing
  `RESEND_API_KEY`/`CONTACT_TO`/`CONTACT_FROM`; re-subscribes don't re-notify
  or overwrite the original timestamp). Both degrade to a graceful 501 if
  their binding/secret is missing.
- **Bot check on both forms (Cloudflare Turnstile, added Nov 2026)** after the
  list filled with subscription-bombing signups (bots submitting real
  strangers' addresses). Widget "muscatazzopardi.com newsletter", managed
  mode, domains muscatazzopardi.com / localhost / 127.0.0.1, sitekey
  `0x4AAAAAAGLXQqo7UdcMk2RA` (public). The secret is the encrypted Pages
  secret `TURNSTILE_SECRET`; `TURNSTILE_HOSTNAMES` in `wrangler.toml` [vars]
  is the production hostname allowlist (never add localhost). Shared code:
  `lib/turnstile.ts` (server siteverify: success + action + hostname, fails
  closed) and `src/scripts/turnstile.ts` (browser: lazy load on first form
  engagement, `interaction-only` render, `data-visible` on the container only
  while Cloudflare needs the visitor). Actions: `subscribe`
  (`subscribe.ts` / `Newsletter.astro`) and `contact` (`contact.ts` /
  `contact.astro`). Each function verifies before anything else and returns
  403 otherwise. No-JS form posts get a plain page explaining JavaScript is
  needed. A new form = new action + the same two helpers. Never email
  anyone in KV who signed up before the Turnstile deploy; that list was wiped
  (backup outside the repo).
- **Domain: LIVE.** `muscatazzopardi.com` (apex) + `www` are attached and
  active on the Pages project; `www` 301-redirects to the apex via a zone
  Redirect Rule. Cutover done July 2026. DNS write needs a separate
  user-created "Edit zone DNS" token (wrangler's OAuth has no dns scope).
- **Web Analytics:** two layers. Cloudflare RUM is auto-injected (proxied
  zone), cookieless, so there is no beacon snippet to maintain. On top of that,
  GA4 (property 566084804, measurement ID `G-Q2NP0R04P8`) runs inside Google Tag
  Manager container `GTM-K2KLQKDJ` behind Consent Mode v2. `GTM_ID` lives in
  `src/data/analytics.ts` (empty = no tag and no banner). `BaseLayout.astro`
  sets every consent signal to denied first in `<head>`, replays a stored
  `rma-consent` = `granted`, then loads GTM. There is no GTM noscript iframe: visitors
  without JavaScript cannot consent, so they get no tag. GTM loads on every page; the GA4 tag requires `analytics_storage`,
  so nothing fires until the visitor accepts. The banner (`Consent.astro`,
  `src/scripts/consent.ts`) stores the choice in `localStorage` (`rma-consent`),
  and on Accept sends `gtag('consent','update',{analytics_storage:'granted'})`
  plus a `consent_granted` dataLayer event (the GTM trigger listens for that
  name). On withdrawal (No thanks, or declining after reopening) it sends
  `analytics_storage: 'denied'` and deletes the `_ga` and `_ga_*` cookies on the
  current domain and the root domain. "Cookie settings" in the footer reopens it. The container must be
  published in GTM before anything tracks. Setup notes:
  `C:/Claude/RMA/Site/analytics-setup.md`.
- **Email signature assets:** `public/email/rma-seal.svg` is the vector
  master (R/M/A glyphs outlined to paths, font-independent);
  `public/email/rma-seal.png` is the 3x raster exported from it, used in
  the Gmail signature. Regenerate the PNG from the SVG, never by hand. The
  pasteable signature lives at `C:/Claude/RMA/Site/email-signature.html`.

## Development

When starting the dev server, use background mode:

```
astro dev --background
```

Manage the background server with `astro dev stop`, `astro dev status`, and `astro dev logs`.

## Documentation

Full documentation: https://docs.astro.build

Consult these guides before working on related tasks:

- [Adding pages, dynamic routes, or middleware](https://docs.astro.build/en/guides/routing/)
- [Working with Astro components](https://docs.astro.build/en/basics/astro-components/)
- [Using React, Vue, Svelte, or other framework components](https://docs.astro.build/en/guides/framework-components/)
- [Adding or managing content](https://docs.astro.build/en/guides/content-collections/)
- [Adding styles or using Tailwind](https://docs.astro.build/en/guides/styling/)
- [Supporting multiple languages](https://docs.astro.build/en/guides/internationalization/)
