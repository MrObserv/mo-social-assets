# Metrics & Mayhem YouTube Outro Standard (long-form 16:9 end card)

**Status: v1.0 APPROVED by Al 2026-12-03 (Design, Will). Pending Control registration in `00_Design_Standards_Index.md` and the System Changelog.** Supersedes `Podcast_Outro_Standard.md` (June 2026 waveform outro) for every long-form episode from the season opener (6 Dec 2026). Rendered files live on G: (the repo ignores .mp4): `03_Podcast/Brand_Video_Drafts/MM_Outro_v1/`.

**What it is:** a 20-second animated end card for every long-form YouTube episode: Signal Drop (solo and two-person) and Tech Tuesday. It animates for about 5.5 s, then holds still so YouTube's end-screen elements sit on it for the last 20 s.

## Al's rulings (3 Dec 2026)
- One outro for all long-form shows, with the show named in the eyebrow: `METRICS & MAYHEM · SIGNAL DROP` or `METRICS & MAYHEM · TECH TUESDAY`.
- Animated, then a hold.
- End-screen zones for two video elements plus subscribe.

## Motif

This is the bookend of `MM_Guest_Bumper_Standard.md`, using the same house signal line (`marks.signal_line`).
- **The bumper:** the line breaks.
- **The outro:**
  1. The healthy teal-bright trace runs.
  2. It settles flat: the signal goes quiet.
  3. It rises and shrinks into the divider under "More signals soon.", the codex's locked close (§19.5).

## Layout (1920x1080)

**Left column, from x 120:**
- the eyebrow;
- "More signals soon.", Montserrat ExtraBold 92px, with "soon." in `teal-bright`;
- the divider;
- two text blocks:
  - THE BOOK: "Metrics & Mayhem", "Free chapter at masteringobservability.com";
  - NEWSLETTER: "The Signal", "Weekly at masteringobservability.com".

**Zones for YouTube Studio:**
- **NEXT EPISODE:** two video elements on the right.
  - Video 1: x 1180, y 196, 620x349. "Best for viewer" or the best previous episode.
  - Video 2: x 1180, y 597, 620x349. "Most recent upload".
- **FOLLOW THE SHOW:** the subscribe element, bottom-left, centred on 225,900, about 210 across. Beside it: "Metrics & Mayhem", "Wherever you get your podcasts".

The zones are drawn as quiet `dark-motif` frames with a `dark-border` edge, so a slightly mis-sized element does not show. `samples/mm_outro_YOUTUBE_ZONES_guide.png` labels them.

**Labels:** Space Mono Bold, `teal-bright`, tracked. Titles: Montserrat ExtraBold 42px, white. Details: DM Sans 28px, `on-dark-body`.

**Ground, wash and grid as the bumper:** `dark-ground`, one teal wash at `structure.wash.dark`, teal grid at 12 per cent with 80px cells.

All colours and timings are read from `design-tokens.json`: `motion.easing.enter`, rise-fade with its stagger, and scan-line for the headline only.

## Timeline (30 fps)

| Time | What happens |
|---|---|
| 0.3 to 1.3 | The trace draws in. |
| 1.3 to 2.4 | It runs. |
| 2.4 to 3.2 | It settles flat. |
| 3.2 to 4.0 | It rises into the divider. |
| 3.7 | The eyebrow rise-fades. |
| 3.9 to 5.55 | Headline scan-line reveal. |
| 4.6 onward | The CTA blocks, video zones and subscribe zone rise-fade, 60 ms stagger steps. |
| About 5.5 to 19.5 | Hold. |
| 19.5 to 20 | Fade to ground. |

## Audio

The outro ships silent. On guest episodes the Version A advisory host-read may run over the end screen (codex §19.5.2). `--bed podcast_outro_bed.wav` bakes in the June bed if wanted.

## Copy (codex)

- CTA set follows codex §19.7's long-form end card: THE BOOK, NEWSLETTER, NEXT EPISODE, FOLLOW THE SHOW.
- Copy is reused from the June card; the newsletter line is corrected to The Signal.
- **Open for Voice Codex:** §19.6 "End screen" still says two elements (subscribe and best previous episode). Al chose three on 3 Dec.

## 9:16

No 9:16 version. Shorts have no end screen. The vertical outro is the §19.7 bookend from the canonical builder, and the codex forbids hand-built bookends.

## Deliverables and source

**Outputs** (H.264 yuv420p BT.709, CRF 18; on G:):
- `mm_outro_signal-drop_16x9.mp4`
- `mm_outro_tech-tuesday_16x9.mp4`
- held stills `*_held_1920x1080.png`
- the zone guide

**Producer:** `render_mm_outro.py` 1.0.0. One command per show:
- `--show signal-drop|tech-tuesday|show`
- `--frame T` gives a still; with `--guides` it labels the zones.
- Draws on a canvas in headless Chromium (Playwright) and pipes to ffmpeg.
- Env: `MO_FONTS`, `MO_TOKENS`.
