# Thumbnail Producer Routing

> **CURRENT ROUTING, 2026-12-04 (Design, Will). Read this box first; where the older text below disagrees, this box wins.**
> Every producer named here lives in THIS repo. Run it from the clone, never from a copy on `G:`. The scripts in `G:\My Drive\Metrics And Mayhem\00_Command_Center\` (`sd_terminal_square.py`, `build_signal_drop_episode_art.py`, `episode_asset_watcher_v5.py`, the retired `thumbnail_builder`) are **out of date and must not be used**.
>
> | Episode surface | Producer (repo path) | Use |
> |---|---|---|
> | Square episode art, Spotify and Beehiiv (3000 and 1400) | `producers/mo_episode_square.js` **1.1.0** | Solo Signal Drop: `"series":"signal_drop"` (waveform, FRI, number). Tech Tuesday: `"tech_tuesday"` (terminal, TUE). **Guest episodes: `"series":"guest_spot"`** (waveform, SUN chip, label GUEST SPOT, **no number**, foot WITH <GUEST>; spec needs `guest` and `slug`; Al, 4 Dec). |
> | **Show cover** (the podcast's own artwork: Spotify, Apple, every RSS app; 3000 and 1400) | `producers/mo_show_cover.js` **1.1.0** (2026-12-05) | The parent of the three episode squares: same ground, glow, margins and foot; the house signal line; METRICS & MAYHEM and ALLAN MANN; no episode furniture. Spec `{"house": false}`; `true` adds the house line only once `lockup.endorsement.show_cover` is set in the tokens. Optional `host` block (1.1.0) places Al's cut-out portrait (`G:` `Thumbnail_System/Portraits/host_allan_mann_cover.png`, never in this repo): layouts `title_bottom` or `title_top`, grade `colour` or `mono`. Writes a 3000/600/160/64 QA strip. Goes live only on Al's sign-off (swapped on Beehiiv, cascades by RSS). |
> | YouTube thumbnail, solo | `tools/thumbnail_builder.py` 1.8.0 | `YouTube_Thumbnail_Standard.md` |
> | YouTube thumbnail, guest (two people) | `tools/thumbnail_builder.py` 1.8.0 `--two-up` | `YouTube_Thumbnail_TwoUp_Standard.md` |
> | Guest bumper, 16:9 and 9:16 | `render_mm_guest_bumper.py` 2.0.0 | `MM_Guest_Bumper_Standard.md` v2.0 |
> | YouTube end card, all long-form | `render_mm_outro.py` 1.0.0 | `MM_Outro_Standard.md` v1.0 (supersedes `Podcast_Outro_Standard.md`) |
> | Guest name card, quote card, chapter card | Podcast lane producer, matched to `samples/mm_furniture/` | `MM_Guest_Episode_Furniture_Standard.md` v1.1 |
> | Lower thirds | `producers/mo_lower_third.js` | `Video_Card_System_Standard.md` |
>
> Guest renders (names, faces, quotes) stay in the episode folder on `G:` until the guest is announced. Never commit one here: this repo is public.


> **Amended 2026-09-16.** Both Node producers moved from `templates/` to
> `producers/` and both now read `design-tokens.json` through `mo-tokens.js`.
> Neither declares a colour. The old paths are deleted, so every command in this
> table was wrong until this amendment. Run
> `node producers/mo_visual_kit.js preflight` before any render — it resolves
> every brand face and every mark and writes nothing.

**Created:** 2026-08-21 · **Corrected:** 2026-08-24 (Control) · **Owner:** Control (code) / Growth (design lanes) · **Purpose:** answer "which producer do I use?" in one screen.

Five producers currently render thumbnail-family and card art. They are not interchangeable. Pick by **series and surface**, not by whichever script you opened last.

## READ THIS FIRST: EPISODE OG vs BLOG OG

Both are 1200x630. They are **different cards from different producers**, and confusing them is what caused the misroute on **2026-08-24**.

| You need a 1200x630 card for... | Producer | Why the other one is wrong |
|---|---|---|
| A **Signal Drop EPISODE** (podcast OG / episode newsletter card) | `thumbnail_builder.py` `compose_og()` | It is episode-shaped by design: the right column is the hardcoded `ALLAN'S HARD STOP` label and the footer is `EPISODE {n} • ALLAN MANN`. |
| A **BLOG post or a BYTE-SIZE** (post OG, also the social-share preview) | `mo_visual_kit.js blogthumb` | `compose_og()` would stamp a blog with `ALLAN'S HARD STOP` and an episode-number footer. It is not a blog card and must never be used as one. |
| **The Signal** weekly newsletter masthead | `thumbnail_builder.py` `compose_signal()` / `--signal-only` | Its own card standard: MASTERING OBSERVABILITY house lockup, no headshot, **LIGHT only**, continuing `ISSUE NNN` counter (required, and gated against the 101 anchor). Never a reused blog OG or episode OG. |

## The table

| Producer | Version | What it produces (exact output filenames) | Governing standard | Status |
|---|---|---|---|---|
| `00_Command_Center/thumbnail_builder.py` | `BUILDER_VERSION = "1.5.0"` (2026-09-18: repointed onto `design-tokens.json` via `mo_tokens.py`, every surface. Was 1.4.0 from 2026-08-21, and 1.3.2 when this note was first written) | **EPISODE** `NN_thumbnail_og.png` (1200x630 episode OG / episode newsletter card, `compose_og()`, **NOT a blog card**), `NN_thumbnail_youtube.png` (1280x720), `NN_episode_art.jpg` (3000x3000 square episode art), `bookend_intro_<slug>.png` + `bookend_outro_<slug>.png` (1080x1920 9:16), `NN_thumbnail_qa.png`, `bookend_qa_<slug>.png`. **NEW at v1.4.0: `compose_signal()` / `--signal-only`** renders The Signal weekly newsletter masthead card (1200x630, no headshot, MASTERING OBSERVABILITY house lockup, THE SIGNAL masthead, continuing `ISSUE NNN` counter; all values in `CONFIG["signal"]`; `--episode` carries the issue number). | `OG_Card_Standard.md` (episode OG, `CONFIG["og"]`), **`The_Signal_Card_Standard.md`** (masthead card, `CONFIG["signal"]`), `YouTube_Thumbnail_Standard.md`, `Shortform_Bookend_Standard.md`, `Episode_Launch_Pack_Standard.md`; Codex §19.6 / §19.7 | **CANONICAL** for Signal Drop episode assets **and** for The Signal masthead card. **NOT the blog/byte-size OG producer.** |
| `00_Command_Center/tt_thumbnail_builder.py` | Codex stamp v1.9.38 (no `BUILDER_VERSION` constant) | `TT{NN}_titlecard_1920x1080.png`, `TT{NN}_spotify_1500.png` (1500x1500), `TT{NN}_youtube_1280x720.png`, `tt_badge_1000x360.png` (generic, built only when absent), `TT{NN}_thumbnail_qa.png` (QA contact sheet) | `Tech_Tuesday_Standard.md`; Codex §1.5 Fifth Gear, §24.11, §19.6 | **secondary** (canonical *within* the Tech Tuesday lane) |
| `00_Command_Center/hero_thumbnail.py` | POC build, 2026-07-30 (unversioned) | `NN_thumbnail_hero_1280x720.png`, `NN_thumbnail_hero_1280x720_master.png` (2560x1440 master), `NN_thumbnail_hero_qa.png` | `Hero_Thumbnail_Standard.md` (still a DRAFT BRIEF) + `Hero_Thumbnail_REVERSE_ENGINEER_SPEC_2026-07-24.md` | **PARKED POC** |
| **`06_Brand_Assets/Design_Standards/producers/mo_visual_kit.js`** (Node + `sharp`; ONE home, in the canonical repo) | unversioned (no version constant; SVG-to-PNG kit, not a Python composer) | **`blogthumb` = the BLOG and BYTE-SIZE OG card, 1200x630** (`<slug>_og_1200x630.png`, written into the post's own folder `04_Newsletter_and_Blog/<date>_<slug>/`, never a shared scratch dump). Also `ytthumb` (1280x720, `--headshot` for the portrait) and `diagram-sample`. `bookends` is **DEPRECATED** in-code (retired per Codex §19.7, v1.9.20) and prints a deprecation warning: build 9:16 bookends with `thumbnail_builder.py`. | `Blog_Thumbnail_Standard.md` (production line + mandatory `--out` location), `YouTube_Thumbnail_Standard.md`; Codex §25.1, §24.11, §24.15 | **CANONICAL** for blog + byte-size OG cards (1200x630). This is the producer that was MISSING from this table until 2026-08-24. |
| **`06_Brand_Assets/Design_Standards/producers/mo_diagram.js`** (Node + `sharp`; ONE home, beside the loader it requires) | `theme` flag SHIPPED 2026-08-23 (GR-2026-07-15-01 closed) | Concept / flow diagrams. **Takes `theme: 'dark' \| 'light'`** (CLI `--theme dark\|light`, or `setTheme('light')` / `themed('light')` in a build script). **`dark` is the DEFAULT**, for standalone assets (OG cards, thumbnails, social); **`light` is for IN-BODY blog and email diagrams**. One shared set of drawing + text-fit helpers, no duplicated drawing code; dark output is byte-identical to the pre-change producer. | `Diagram_Standard.md` + `Architecture_Diagram_Standard.md` (ONE shared 13-point two-pass QA gate); Codex §5, §11, §24.11 | **CANONICAL** in-body and standalone diagram producer. **Never hand-build a bespoke light producer** (an explicit standard violation since 2026-08-23). |

## Routing in one line each

- **Signal Drop episode asset?** → `thumbnail_builder.py` v1.5.0. It is **CANONICAL** for the EPISODE OG card, square episode art and the 9:16 bookends. It is called automatically by `00_Command_Center/episode_asset_watcher_v5.py`, and it is registered in `00_Command_Center/Canonical_Registry_2026-08-06.md` (the registry also names the sandbox copy as the thing that must be synced before every render).
- **The Signal weekly newsletter masthead card?** → `thumbnail_builder.py` v1.5.0 with **`--signal-only`** (`compose_signal()`, added at v1.4.0 on 2026-08-21, rebuilt LIGHT at v1.5.0 on 2026-09-18). The card is light only and `--episode` is REQUIRED, gated against the 101 anchor. `--title` is the week's lead headline, `--episode` is the continuing issue number (the 2026-08-21 rebrand is ISSUE 101, never "01"), `--date` is the display date; `--subtitle` is not required for this surface. Governed by `The_Signal_Card_Standard.md`, built weekly by the `the-signal-weekly-newsletter` Thursday task.
- **Blog post or byte-size OG card (1200x630)?** → **`node producers/mo_visual_kit.js blogthumb`**, NOT `thumbnail_builder.py`. Full line and the mandatory `--out` location are in `Blog_Thumbnail_Standard.md`: `node producers/mo_visual_kit.js blogthumb --surface <blog_og|byte_size|monthly_digest> --eyebrow "LEADERSHIP" --title "..." [--sub "..."] --out 04_Newsletter_and_Blog/<date>_<slug>/<slug>_og_1200x630.png`. **`--surface` and `--eyebrow` are required and have no defaults** (2026-09-14): a default that is right for one surface and wrong for four is how the wrong wordmark and the wrong eyebrow ship. `thumbnail_builder.py`'s `compose_og()` is the EPISODE card and hardcodes `ALLAN'S HARD STOP` plus an `EPISODE {n} • ALLAN MANN` footer, so it is wrong for a blog.
- **In-body or standalone diagram?** → `producers/mo_diagram.js`. `--theme light` for in-body blog and email, `--theme dark` (the default) for standalone assets. Never hand-roll a one-off light producer.
- **Tech Tuesday surface?** → `tt_thumbnail_builder.py`. It is the Tech Tuesday surfaces producer: titlecard 1920x1080, Spotify square 1500, YouTube 1280x720, plus the QA contact sheet. The watcher auto-invokes it when a TT headshot lands.
- **Hero / vidIQ-grade face thumbnail?** → **do not use in production.** `hero_thumbnail.py` is a **PARKED POC** (Al, 2026-08-21): the build is parked pending either a full thumbnail-skill design or a deliberate decision to use stronger external AI image models. Its division of labour is that Gemini (or any matting tool) owns the **headshot cut-out** and the producer owns **everything else** (mint-gradient title stack, terminal window, deterministic node/edge diagram from `--diagram` JSON, branding bar + day chip, navy/mint background, rim glow). Layouts: **B (explainer)** when the episode has a real technical object to show (three-tier title, terminal window, node diagram, headshot right), **A (simple)** when it does not (branding bar + badge, two-tier title, ghosted chart, headshot right); layout is inferred from `--diagram` unless `--layout` is passed.

## Rules (all producers in this table)

1. **Sync the sandbox copy from the canonical before rendering.** This is the producer-lock discipline in `OG_Card_Standard.md`: in any sandbox session, copy the canonical G: producer over the sandbox copy FIRST and confirm they match (`BUILDER_VERSION` plus line count). The two Node producers carry no version constant, so match them on line count and byte size instead. A stale sandbox copy is what doubled the OG footer domain and dropped the vertical divider on Ep 26.
2. **Fonts come from `mo-social-assets/fonts`, never the G: stream.** Point `MO_FONTS` at the `mo-social-assets` font folder; the Linux render sandbox cannot read the G: fonts. `MM_PROJECT_ROOT` points at a root holding `06_Brand_Assets/{fonts, logo-on-dark.svg}`. No producer ever falls back to system fonts.
3. **Never hand-build a replica producer.** No "preview" script, no re-implementation, no partial copy. Canonical producer only. A hand-rolled replica (`og_layoutb.py`) forced the OG quote into the wrong font and lost the spec, and together with the stale-copy failure it caused a full rework loop on **Ep 26** (2026-08-06).
4. **Rendering is not shipping.** Every producer above is behind the mandatory two-pass brand QA gate (pass 1 against the spec, pass 2 fresh eyes), at full size and at thumbnail size.

## Known inconsistency

The three-way split across the *thumbnail* producers (`thumbnail_builder.py`, `tt_thumbnail_builder.py`, `hero_thumbnail.py`) is the known inconsistency that the future **thumbnail skill** is meant to unify (**GR-2026-07-13-03**, which stays OPEN: the half-baked build is parked, but a full thumbnail-skill design, or a deliberate move to stronger external AI image models, is still required). The two Node producers (`mo_visual_kit.js`, `mo_diagram.js`) are a separate, stable lane and are not in scope for that unification.

## Correction log

- **2026-08-24 (Control).** Two errors fixed. (1) The table said `thumbnail_builder.py` was at **v1.3.2**; the code has read `BUILDER_VERSION = "1.4.0"` since the 2026-08-21 bump under GR-2026-08-21-02, which added `compose_signal()` + `CONFIG["signal"]` + `--signal-only` for The Signal masthead card. Version and capability corrected. (2) **`mo_visual_kit.js` was missing from the table entirely**, even though it is the canonical producer for blog and byte-size OG cards per `Blog_Thumbnail_Standard.md` and `00_Design_Standards_Index.md`. Its absence, plus the "1200x630 OG card" label on the episode row, is what let a blog card get routed to `thumbnail_builder.py compose_og()` (the episode card, with its hardcoded `ALLAN'S HARD STOP` and `EPISODE {n}` footer). `mo_visual_kit.js` and `mo_diagram.js` are now both in the table, and the EPISODE-OG-vs-BLOG-OG disambiguation sits at the top of this file.

- **2026-09-18 (Design).** The version drifted a THIRD time. This table said **v1.4.0**; the file has read `1.5.0` since the 2026-09-18 repoint onto `design-tokens.json`, which also made The Signal masthead LIGHT and `--episode` required. Corrected here, in the routing line, and in the surface description. Worth naming the pattern rather than just the value: this is the file whose entire job is telling you which producer to run, and it has now been wrong about that producer's version at v1.3.2, at v1.4.0 and at v1.5.0. A version number transcribed into prose drifts every time the code moves. The durable fix is to stop quoting it here and print it instead — `python 00_Command_Center/thumbnail_builder.py --help` names its own version — which is the same rule already applied to hexes and to the beehiiv publication id.

## Footnote on the Signal Drop square

The square episode art surface was **locked on 2026-07-21** to the headshot-free terminal-motif square rendered by `00_Command_Center/sd_terminal_square.py` (`NN_episode_art.jpg` 3000x3000 + `NN_episode_art_beehiiv_1400x1400.jpg`), which supersedes `thumbnail_builder.py`'s giant-numeral headshot square for that one surface. The watcher reflects this. `thumbnail_builder.py` remains the canonical Signal Drop episode-asset producer for everything else (OG, YouTube, bookends, QA sheets). Design-lane ratification of the terminal square is still owed to Growth.
