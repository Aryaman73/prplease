# PR, Please

An Express Entry draws tracker and PR process tracker, in the style of *Papers, Please*.

### → [aryamans.me/prplease](https://aryamans.me/prplease/)

[![The bulletin view: a stencilled masthead with a maple-leaf crest, a green CRT panel showing the last draw date, and the two most recent rounds of invitations laid out as parchment documents.](docs/screenshot.png)](https://aryamans.me/prplease/)

Static site, deployed to GitHub Pages. Data is refreshed twice daily by a GitHub
Action and committed into `public/data/`.

**Unofficial.** Data is derived from IRCC's own public feeds, but this site is not
affiliated with or endorsed by IRCC or the Government of Canada. Always confirm
against the [official rounds page](https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/submit-profile/rounds-invitations.html).

## Commands

```bash
npm run sync       # refresh public/data/ from IRCC (no dependencies required)
npm run dev        # local dev server at /prplease/
npm run build      # production build to dist/
npm run typecheck  # tsc over src/
npm run favicon    # redraw public/favicon.* from the sprite in scripts/favicon.mjs
```

## Design

Diegetic chrome, legible data. The frame is *Papers, Please*; the numbers are never
stylized past the point of being readable.

- **The palette is the booth, not the documents.** Everything structural is dim and
  desaturated, so paper is the only bright plane on screen and data always sits on
  the lightest surface in view. Saturated colour is rationed to stamps.
- **Two faces, and a hard line between them.** Silkscreen (bitmap) is a *display*
  face: measured, its cap height is 0.625em and its advance 0.875em, so it lands on
  whole pixels only at multiples of 8px. That makes 16px its smallest usable size —
  8px draws a 5px capital, which is shorter than the 6.8px x-height of the body
  copy, so labels set in it read as smaller than the prose they label. Silkscreen
  therefore marks structure (tabs, bands, titles, term names, stamps) and nothing
  else; Courier Prime takes everything that must be small — axis ticks, table
  headers, field labels — on a 12/13/14/15px scale. The pixel steps are not to be
  interpolated. Silkscreen's 700 weight is deliberately not loaded: its advance is
  fractional at every size, so bold pixel type can never be crisp.
- **Stamps are the interaction verb.** `mix-blend-mode: multiply` puts the ink *in*
  the paper; a screen-blended grain overlay breaks it up so it reads as pressed
  rather than printed.
- **Everything is generated.** Paper grain and noise come from an inline
  `feTurbulence` data URI, so the page has no external asset dependencies at all.
  Fonts are self-hosted (26 KB total, OFL).
- **The mark is drawn cell by cell, twice.** The masthead crest (`src/crest.ts`)
  is a 21x13 sprite emitted as SVG rects — a smooth-edged logo beside bitmap type
  reads as pasted in from another project, so the crest ages exactly as the type
  does. The favicon (`scripts/favicon.mjs`) is the crest's leaf alone on a 16x16
  field: the full crest collapses into mush at tab size. It ships as SVG, as a
  16/32 `.ico`, and as a 180px Apple touch icon, all encoded by that script with
  no image toolchain involved. Parchment field, stamp-red leaf — a dark tile in
  the booth palette would vanish into dark browser chrome.
- **Mobile drops the booth.** Below 620px the desk metaphor is abandoned: stamps
  unrotate, verdict rows go single-column. Palette, stamps and type carry it instead.

Total shipped weight is ~12.5 KB of JS and ~4.1 KB of CSS, gzipped.

## Views

| Route | What it shows |
| --- | --- |
| `#/` | Bulletin — the latest round and the latest CEC round, plus the score check |
| `#/log` | Entry Log — CRS cut-off over time, and the ledger of every round |
| `#/pool` | The Pool — CRS composition of the pool over time |
| `#/next-cec` | Next CEC Draw — a score check against the projected next CEC cut-off, the projections' track record, and the November 2026 high-wage occupation points behind them (`#/high-wage` still works) |
| `#/admissions` | Admissions — permanent residents actually admitted each year, against the levels plan targets |
| `#/file` | Your File — queue position from IRCC data, and a personal milestone tracker |
| `#/rulebook` | Rulebook — the glossary |

### Your File (`#/file`)

Two halves. The first is IRCC's own answer to "where am I in the queue": pick a
stream and an AOR month and it reads `people-ahead` straight out of `flpt-en.json`.
The second is a personal milestone tracker (ITA → AOR → BIL → … → COPR, with ADR
sitting outside the sequence because it can arrive at any point).

**The milestone dates live in `localStorage` and nowhere else.** There is no backend
to send them to, which is the point — immigration dates are not something to collect
casually. Corrupt or unavailable storage (private mode, quota) is caught and
degrades to an unsaved session rather than a broken page.

Values from IRCC are shown as IRCC wrote them: the panel prints "About 6 months",
not a re-derived "183 days". Restating someone else's estimate at a precision they
didn't claim is its own kind of error.

### The CRS chart (`#/log`)

The plot carries **one series**: the caller scopes the data by period and category,
and only those rounds are drawn. That is deliberate — mixing PNP (cut-offs in the
700–800s) with CEC (low 500s) on one axis squashes CEC into a sliver. The y-axis
fits the category you asked about.

Mark colour is validated against the *parchment* surface rather than a white one:

```bash
node dataviz/scripts/validate_palette.js "#2a6ba8" --mode light --surface "#d7cdb8"
```

Two things it does deliberately:

- **The line breaks after 180 days without a draw.** CEC ran in 2015, went dormant
  for years, then resumed. A single unbroken polyline drew a confident trend straight
  through a period containing no draws at all.
- **Marks shrink when draws bunch up**, and the axis switches from years to months
  under a ~2.5-year span, so a one-year window isn't labelled just "2026".

### The Pool (`#/pool`)

A stacked area of the seven top-level CRS bands. These are an **ordered scale**, not
nominal categories, so they take one hue running light→dark with score — never seven
separate hues — validated in ordinal mode:

```bash
node dataviz/scripts/validate_palette.js "#6b93b3,#5a7fa0,#4a6c8c,#3b5a78,#2d4964,#203851,#14273d" \
     --ordinal --mode light --surface "#d7cdb8"
```

The ramp starts mid-tone rather than pale: parchment is itself a light surface, and a
conventional light end washed out against it (a first attempt failed the light-end
contrast check at 1.05:1).

**Snapshots are keyed on `poolAsOf`, not on the draw date.** IRCC measures the pool
roughly every two weeks and then republishes that same distribution with every draw
until the next measurement — so four draws in one week all carry Sunday's figures.
Keyed by draw, a two-year window showed 125 "snapshots" with visible runs of
identical rows; keyed by measurement date it shows the 63 observations that actually
exist. The sub-bands are also excluded here: `451-500` and `401-450` each contain
five sub-bands that sum to them, and stacking both would double-count the pool.

### Next CEC Draw (`#/next-cec`, was `#/high-wage`)

Projects the next CEC cut-off under the high-wage occupation points that took effect on
3 November 2026, checks a score against it, and keeps a record of each projection
against the real draw. IRCC's Labour Market Integration factor pays the higher of
(work-length points + high-wage bonus) and a job offer; for anyone with a year of
Canadian experience an offer in their own tier never wins, so job offers are left out.
Since the change IRCC shows the bonus in every profile's score, so the score check
asks only for that score. The occupation list, presets, model stock and track record
come from `public/data/highwage.json`, which `research/high-wage/build_site_data.py`
writes.

**The projection starts from a modelled CEC pool, not IRCC's bands.** The bands
don't say how many candidates are CEC-eligible, and spreading them evenly misses
how CEC candidates pile up just below a cut-off that drains everything above it
every two weeks. `stockflow.py` simulates daily CEC inflow, draws, expiry and
attrition, fitted to every CEC cut-off and pool snapshot from June 2025 to the change
(cut-off RMSE about 1.5 points), in six variants. Stage 2 runs each past 3 November with
the bonus applied, scales the share of CEC candidates in listed tiers until it matches
every post-change 501–600 band and CEC cut-off, rules out fits that can't, and exports
the pool just after the latest snapshot or CEC draw. The site finds where a draw lands
in it: the central fit is the headline, the surviving fits the likely range.

**Track record.** `build_site_data.py` reads the previous `highwage.json` before
overwriting it, scores any CEC draw held since that file's stock date against the
stock it held, at the draw's real size, and carries the list forward, so later
refits never rewrite what the page said beforehand. After each CEC draw or pool
snapshot, rerun `stockflow.py` then `build_site_data.py` (the daily sync doesn't).

The two-series chart pairs the accent with an ochre validated beside it:

```bash
node dataviz/scripts/validate_palette.js "#9c6420,#2a6ba8" --mode light --surface "#d7cdb8"
```

As on Your File, the score-check inputs stay in `localStorage`.

### Admissions (`#/admissions`)

The far end of the pipeline: people who actually *became* permanent residents each
year (landings), by class, against the immigration levels plan. An ITA is not an
admission, and family, refugee and most PNP admissions never touch Express Entry.

- **Each year's target is the one from the plan that starts with that year.** Plans
  cover three years and their out-years are notional; those earlier figures are
  kept and drawn as open rings, because the goalposts moving is the story (2025 was
  500,000 in two plans before it became 395,000). Out-year ticks are dashed.
- **The year in progress is hatched, not solid**, and is compared against the same
  months of the previous year and the share of the year elapsed. No run-rate
  forecast is drawn: admissions are lumpy and December is often heavy.
- **Federal High Skilled** is CEC + FSW + FST outside Quebec, matching the plan's own
  definition. Quebec's block reuses the label "Skilled Worker" for its own program.

### Interaction

Every chart gets a crosshair that snaps to the nearest point by date, and keyboard
focus plus arrow keys gives the identical readout. Neither gates anything — the table
beneath each chart carries every plotted value in full.

## Data sources

All three are public, unauthenticated JSON feeds that power pages on canada.ca.
They are undocumented, so `sync.mjs` asserts their shape on every run and refuses
to write anything if the shape has drifted.

| Feed | What it gives us |
| --- | --- |
| `ee_rounds_123_en.json` | Every round of invitations since 2015-01-31 (431 and counting): date, category, size, CRS cutoff, tie-break timestamp, and the full CRS pool distribution as of that draw. |
| `flpt-en.json` | Current processing time, total applications waiting, and — the useful part — **people ahead of you, keyed by AOR month**, per stream. |
| `data-ptime-non-country-en.json` | Odds and ends, including Federal Skilled Trades, which has no stream of its own in the feed above. |
| `EN_ODP-PR-ProvImmCat.xlsx` | Monthly PR admissions by province and immigration class since January 2015, from the [open data portal](https://open.canada.ca/data/en/dataset/f7e5498e-0ad8-4417-85c9-9b8aff9b9eda). Read by `scripts/admissions.mjs` with a zero-dependency zip/XML reader. |

The fourth source is isolated: if the workbook fails to fetch or its layout drifts,
the sync reports it and leaves `admissions.json` as it was, rather than holding back
a new round. Levels plan targets are hand-curated in `data/levels.json` (one entry
per plan, with its canada.ca source); `sync.mjs` checks that every plan's class
targets sum to its overall target. Add the new plan there each November.

### Things upstream does that you should know about

These are handled, but they explain why the parsers look defensive:

- **`drawName` is free text** and IRCC extends it without warning (a "Skilled Military
  Recruits" category appeared in 2026). Unmatched names land in `uncategorized` and are
  listed in `meta.json` rather than being silently bucketed.
- **`drawCutOff` has ~78 distinct format variants** across its history: single-digit days,
  double spaces, `.` where a `,` belongs, a stray `AM`/`PM` on a 24-hour clock, missing
  `at`, missing `UTC`. 354 of 355 parse; the last one (draw 208) is missing its year
  entirely and is exposed as `tieBreak: null` with the raw string retained.
- **The CRS band sums don't always add up.** Draw 247 publishes `451-500 = 55,867` while
  its sub-bands sum to `55,687` — a digit transposition in IRCC's data. Mismatches are
  reported in `meta.json`; more than 5 of them fails the build as likely schema drift.
- **Processing values are human-readable strings** ("More than 10 years", "Not enough
  data"). Every parsed number keeps its `raw` string so the UI can display exactly what
  IRCC published rather than a lossy interpretation.

### Generated files

| File | Contents |
| --- | --- |
| `public/data/draws.json` | Normalized rounds, newest first, with pool distributions. ~31 KB gzipped. |
| `public/data/processing.json` | EE streams with current times and per-AOR-month queue positions. |
| `public/data/timelines.json` | Aggregated community timelines (percentiles only). |
| `public/data/admissions.json` | PR admissions by year and month per class, joined to every levels plan's targets. ~9 KB gzipped. |
| `public/data/meta.json` | Content hashes, upstream update dates, and any warnings. |
| `data/history/processing/YYYY-MM-DD.json` | Daily snapshot — see below. |

### Why `data/history/` matters

IRCC publishes only *current* processing times; there is no historical series
anywhere. Each sync appends a dated snapshot, so this directory slowly becomes a
processing-time history that doesn't otherwise exist. It costs almost nothing and it
only works if it starts early, so it's in from day one.

## Community timelines

`data/timelines.csv` is hand-curated and edited directly. One row per applicant
timeline; every date column is optional except `aor_date`, which anchors all the
gap calculations and matches how IRCC keys its own queue data.

```csv
id,stream,ita_date,aor_date,bil_date,biometrics_date,medical_date,eligibility_date,adr_date,adr_type,p1_date,p2_date,copr_date,notes
r1,cec,2025-01-15,2025-02-01,2025-02-05,2025-02-20,2025-03-01,2025-06-10,,,2025-07-01,2025-07-20,2025-07-25,
```

Dates are `YYYY-MM-DD`. `sync.mjs` validates every row and reports rejects with line
numbers; bad rows are skipped rather than failing the build, so one typo can't take
the site down:

```
[warn] 2 timeline row(s) rejected:
         data/timelines.csv:5 — bil_date precedes aor_date
         data/timelines.csv:7 — bil_date "15/03/2025" is not YYYY-MM-DD
```

Checks: valid `YYYY-MM-DD`, no future dates, `aor_date` present, and stages in
non-decreasing order. `adr_date` is exempt from ordering since an ADR can arrive at
any point. Gaps are signed — `ita` sits before AOR, so its median is negative.

**Only aggregates are published.** `timelines.json` contains percentiles and monthly
medians, never raw rows. The aggregate is the interesting part, and it avoids
republishing anyone else's dataset verbatim.

## Deployment

`deploy.yml` publishes to Pages on every push to `main` **and after every successful
run of `sync.yml`**. Because project pages are served from a subpath,
`vite.config.ts` sets `base: '/prplease/'` and all runtime data fetches go through
`import.meta.env.BASE_URL`. Repository settings must have Pages source set to
**GitHub Actions**, not a branch.

The second trigger is not redundant, and removing it will silently freeze the site.
GitHub refuses to raise events for pushes made with the default `GITHUB_TOKEN` — a
workflow that commits would otherwise trigger itself forever — so the sync's data
commits reach `main` without producing a `push` event that `deploy.yml` can see.
Watching the *run* rather than the push it makes is what closes the gap. Two things
this leaves fragile:

- **`workflows: ['Sync IRCC data']` matches `sync.yml`'s `name:` as a literal
  string.** Rename that workflow and the deploy stops chaining, with both workflows
  still green.
- **The checkout is pinned to `main`.** Under `workflow_run` the event's SHA is tied
  to the triggering run, which started *before* sync pushed — an unpinned checkout
  can deploy everything except the data that prompted the deploy.

`docs/` holds the README screenshot only and is not part of the build. To refresh it
after a visual change, serve `dist/` under the `/prplease/` subpath the app expects —
a bare `file://` load will not do, since every asset URL is absolute:

```bash
npm run build && mkdir -p /tmp/shot/prplease && cp -R dist/. /tmp/shot/prplease/
(cd /tmp/shot && python3 -m http.server 4173 &) && sleep 1
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --hide-scrollbars --force-device-scale-factor=2 --window-size=1120,690 \
  --virtual-time-budget=10000 --screenshot=docs/screenshot.png \
  http://127.0.0.1:4173/prplease/
magick docs/screenshot.png -strip -colors 256 PNG8:docs/screenshot.png
```

The palette pass is not cosmetic: the grain is `feTurbulence` noise, which is
high-entropy and defeats PNG compression outright. Full colour lands at 1.4 MB and
256 colours at 276 KB, with no visible difference at any zoom.

## Operational notes

- **Green workflows are not a deployed site.** From 2026-07-23 to 2026-08-06 the sync
  ran twice daily and passed every time, committing two new rounds to `main` — and
  the live site served none of them, because nothing was rebuilding it. Both
  dashboards were green throughout. When the data looks stale, compare
  `public/data/draws.json` on `main` against `aryamans.me/prplease/data/draws.json`
  before looking at the sync at all: if they differ, the sync is fine and the
  deploy is the problem.
- **The 60-day cron problem.** GitHub disables scheduled workflows after 60 days with
  no repository activity, and pushes made with the default `GITHUB_TOKEN` do not
  reliably reset that clock. If the sync goes quiet, that's why. Fix it by pushing the
  data commits with a PAT instead, or by touching the repo manually every couple of
  months. Left as-is for now to avoid a secret this project doesn't otherwise need.
- **Failure is loud and safe.** On schema drift or a failed fetch, `sync.mjs` exits 1
  before writing anything, so the site keeps serving the last known-good data while the
  workflow goes red.
- **No empty commits.** Output is written with sorted keys and compared by content
  hash; `meta.json` carries `dataChangedAt`, which only moves when the data does. The
  workflow run history is the record of *checks*; the git history records *changes*.
