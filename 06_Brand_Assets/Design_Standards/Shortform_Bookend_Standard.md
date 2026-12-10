# Short-Form Bookend Standard

**Canonical and locked:** Voice Codex §19.7 (vertical clip format, brand bookends). Production automation: the canonical builder `00_Command_Center/thumbnail_builder.py` (builder v1.2.0) emits the intro and outro bookends as part of the same run that produces the episode thumbnails; the episode-asset-watcher (v5.4) invokes it per episode when a clean headshot lands. The previous Node kit (`templates/mo_visual_kit.js bookends`) is retired and must not be used. Exemplar: the Ep 17 bookends.

**GENERIC / EVERGREEN bookends (PI-2026-07-30-03, Al decided 2026-07-30; retracts PI-2026-07-28-01).** The 9:16 bookends are **generic across all episodes** — one reusable intro and one reusable outro, brand furniture only, NOT rebuilt per episode. All per-episode content (episode title, subtitle, episode marker, and a named next-episode teaser) is dropped from the bookends; per-episode identity lives on the thumbnail / episode art, not the bookend. The spec below is updated to the generic model.

## END bookend for shorts, 9:16 and 1:1 (builder v1.9.0, approved by Al 2026-12-09)

This is the current end bookend for short-form clips. It replaces the centred navy-gradient outro below for new shorts; the old intro and outro stay in the builder, unchanged, until Al rules on retiring them.

- **Formats:** `bookend_end_9x16.png` (1080x1920) and `bookend_end_1x1.png` (1080x1080), plus `bookend_end_qa.png`. Generic and evergreen (PI-2026-07-30-03): render once, reuse on every short.
- **Family:** the Metrics & Mayhem motion family, matching the MM outro held frame. Flat dark-ground #0D2127, one teal wash, the 80px teal grid at 12 per cent. Left-aligned, never centred.
- **Lockup:** podcast lane (design-tokens `lockup.podcast_lane`): the ring mark at 72px, resolved by name from the marks manifest, then METRICS & MAYHEM in Space Mono, teal-bright. No endorsement line (`lockup.endorsement.bookend` is null). 72px keeps the mark over the 24px floor at a phone render.
- **Headline:** "More signals" white, "soon." teal-bright, Montserrat ExtraBold, then the teal-bright signal-line divider.
- **CTA blocks, locked v1.9.20 order:** label in Space Mono teal-bright, title in Montserrat ExtraBold white, detail in DM Sans on-dark-body. 9:16 and 1:1 both stack in one column; blocks share one vertical pitch.
  - THE BOOK: Metrics & Mayhem / Free chapter at masteringobservability.com
  - FULL EPISODE: Hear it in full / On Spotify & Apple
  - NEXT EPISODE: New every fortnight / Tech and conversations (cadence ruled by Al 2026-12-09; replaces "New Signal Drop every Friday", which stopped being true with Sunday guest episodes)
  - FOLLOW THE SHOW: Metrics & Mayhem / Wherever you get your podcasts
- **Background ring mark:** the ring mark's own geometry scaled up, one colour (marks mono rule, watermark case), under the grid. Two presets, both approved:
  - `c3` (default): cut by the right edge, teal at 12 per cent.
  - `a1`: deep in the bottom-right corner, dark-motif at 50 per cent. The quieter option.
- **Safe band:** content is centred vertically inside y 220 to 1600 on 9:16 (clear of the top bar and the caption and handle zone) and kept off the right-hand button rail; y 80 to 1000 on 1:1. The builder stops with FATAL if content leaves the band.
- **Static:** a 1.5s held PNG (section 19.7). Any motion on the ring mark is the editor's, not the builder's.

```
python3 tools/thumbnail_builder.py --episode 0 --title x --end-bookends [--ghost a1] --outdir <dir> --ship
```

`--episode` and `--title` are still required by the CLI but feed nothing on this surface. Without `--ship` the files land in `<dir>/_staging`.

**Superseded by the section above for shorts:** the "New Signal Drop every Friday" teaser below, and the centred layout, lens watermark and URL footer of the old outro.

## Spec

- **Size:** 1080x1920 PNG, 9:16. Navy gradient canvas, mint grid pattern, centred composition, lens mark beneath the wordmark. Same brand family (fonts, palette, lens mark) as the §19.6 thumbnails.
- **Intro (1.0s pre-roll):** wordmark top (mono caps, mint, letterspaced), format badge, generic series line (display font, white, centred, uppercase), lens watermark, brand footer. **No per-episode title, subtitle, or episode marker** (generic/evergreen, PI-2026-07-30-03). **No CTA**, the viewer has not earned the right to be sold to yet.
- **Outro (1.5s post-roll):** "More signals" (white) / "soon." (mint) in display font, then **four CTA blocks in locked order (revised in v1.9.20):** THE BOOK (mandatory since 2026-06-01, carries the free-chapter line), FULL EPISODE (generic "on Spotify & Apple"), NEXT EPISODE (generic teaser only), FOLLOW THE SHOW. Each block: short mint rule, mono mint label, white bold line, grey detail line. Lens watermark, brand footer. The NEWSLETTER block was retired from the outro in v1.9.20 and now lives only in the §26.3 written Links Block.
- **NEXT EPISODE teaser:** always the generic "New Signal Drop every Friday" teaser (PI-2026-07-30-03 — the bookend no longer names a specific next episode title/number).
- **Filenames:** generic `bookend_intro.png`, `bookend_outro.png` (one reusable pair, not per-episode-slug), plus a `bookend_qa.png` eyeball sheet.
- **Safe zones:** keep the critical text (badge, title, CTA blocks) inside the central band; platform UI covers the vertical extremes. The wordmark top and URL footer are non-critical brand furniture.

## Production

```
python3 00_Command_Center/thumbnail_builder.py --episode N \
    --title "..." --subtitle "..." \
    --bookends-only --next-title "Next Episode Title" \
    --slug <episode_slug> --outdir <episode folder> --ship
```

A normal full run (with `--headshot` and `--quote`, without `--bookends-only`) emits the bookends alongside the YouTube, OG, and episode-art surfaces in one command. Use `--bookends-only` to re-render the bookends. **Because the bookends are now generic/evergreen (PI-2026-07-30-03), the per-episode `--title` / `--subtitle` / `--next-title` / `--slug` arguments no longer feed the bookend content — the intro/outro render the same reusable pair every time; render them once and reuse across episodes.** All layout lives in the builder's single CONFIG block; the episode-asset-watcher is the primary pipeline. If the watcher, this standard, and the builder ever drift, the Codex §19.7 wording wins and all three get fixed.

## QA

Eyeball `bookend_qa.png` against the Ep 17 bookends. Check the four CTA blocks are present and in the v1.9.20 order, the book block carries the free-chapter line, the NEXT EPISODE teaser is the generic "New Signal Drop every Friday" line (no named episode), the intro carries no per-episode title/marker and no CTA, and the critical text clears the platform UI overlays at 9:16 preview.
