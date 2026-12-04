# Metrics & Mayhem Guest-Episode Bumper Standard

**Status: v2.0 APPROVED by Al 2026-12-03 (Design, Will, on the Podcast lane's v1.0 first pass by John the same day). Pending Control registration in `00_Design_Standards_Index.md` and the System Changelog.** Home: this repo folder. The copy John drafted on the G: copy of `06_Brand_Assets` is superseded and is not canonical. Rendered files are on G: (the repo ignores .mp4): the season opener's folder under `03_Podcast/Episodes/`, `mm_guest_bumper_16x9_v2.mp4` and `_9x16_v2.mp4`.

**What it is:** a bumper of about 11 seconds for GUEST episodes. It sits after the cold-open hook, at the first clean gap (two to four minutes in), never at 0:00. It carries the show lockup and the name line as text, with Al's recorded name line laid over it in the edit. First use: the season opener (Sun 6 Dec 2026), at 3:04.

## Motif: the house signal line, animated

The pulse is the brand's second motif, `marks.signal_line` in `design-tokens.json` (`marks/mo_signal_line_on_dark.svg`): a sampled latency trace at one weight, a dashed THRESHOLD, and a breach segment in caution that really breaches it. Its rule holds here: *a diagram, not a squiggle.*

1. **Metrics.** The trace runs steady, teal-bright, below the threshold, with a regular beat every fourth sample. It scrolls right to left at a constant speed: one sample every 250 ms.
2. **Mayhem.** On the word, the newest samples climb through the threshold in caution (`semantic-high`), with one dot at the peak as in the mark.
3. **When it breaks, they usually don't.** The line collapses to a flat floor in `on-dark-soft`, with stretches missing: the numbers stop telling you anything. The breach scrolls away to the left. The dead line stays grey with gaps. It never returns to teal.

**Family discipline.** The Signal Drop waveform is solid bars, one gesture, then a collapse to a seam. The Tech Tuesday intro has a terminal, a scan-line title reveal and one wash. This bumper takes their weight and restraint but not their shapes:
- one stroke weight with round joins;
- no noise or jitter bursts;
- no flash;
- one decisive break;
- the same grid, the same lens dot under the title, and the scan-line reveal for the title, used once.

## Canvas and tokens (all read from `design-tokens.json`; nothing hardcoded)

- **16:9 master:** 1920x1080. **9:16:** 1080x1920, its own layout rather than a crop. 30 fps (`motion.frame_rate`). 11.4 s.
- **Ground:** `dark-ground`. One radial wash in `teal` at `structure.wash.dark` (20 per cent). Grid in `teal` at 12 per cent: 80px cells in 16:9, 90px in 9:16, as in the Signal Drop intro.
- **Eyebrow** `MASTERING OBSERVABILITY`: Space Mono, tracked, `teal-bright`.
- **Title** `Metrics & Mayhem`: Montserrat ExtraBold, white. 128px in 16:9; in 9:16 it is fitted to 940px wide (92px).
- **Lens dot:** `teal`.
- **Name line, 46px (44px in 9:16):**
  - "Metrics," in Space Mono Bold, `teal-bright`.
  - "Mayhem," in Space Mono Bold, `semantic-high`, the breach colour.
  - The rest of each line in DM Sans, `on-dark-body`.
- **Trace:** 7px stroke, round caps and joins.
  - Healthy segment: `teal-bright`. Breach segment and peak dot: `semantic-high`. Dead segment: `on-dark-soft`.
  - Threshold: 2px `dark-border`, dashed 16/14, labelled THRESHOLD in Space Mono `on-dark-soft`.
- **Easing:** `motion.easing.enter`. **Reveals:** `motion.reveal.rise-fade` (320 ms, 12px offset, scaled for video) and `motion.reveal.scan-line` (1650 ms) for the title only.

## Timeline (seconds; times on the VO are for take 1 laid at 0.5 s)

| Time | What happens | VO (take 1) |
|---|---|---|
| 0.0 | Ground, wash and grid. | |
| 0.3 to 1.3 | The trace and threshold draw in, left to right. | |
| 0.8 | The eyebrow rise-fades. | "This is Metrics and Mayhem" (0.75 to 2.75) |
| 1.0 to 2.65 | The title scan-line reveal. The lens dot follows. | |
| 3.35 | Line 1 rise-fades. | "Metrics," at 3.5 |
| 6.94 to 7.6 | The breach climbs through the threshold. The peak lands at 7.22. Line 2 rise-fades at 7.1. | "Mayhem," at 7.1 |
| 7.72 | The collapse to the floor, then gaps. | "...they usually don't" ends 10.2 |
| 10.7 to 11.3 | Fade to ground for the cut. | |

**The break is set by the take, not fixed.** `--break` is the moment "Mayhem," lands. Take 1 at a 0.5 s offset is 7.1 s; take 2 would be about 6.5 s. Measure the take, then render with its own `--break` and `--metrics-at`. (v1.0's 5.3 s fell on "supposed to tell you" in every take.)

## Audio

The video ships SILENT. Al's recorded name line goes over it in the edit, level-matched to the episode's speech. The intro hit stem under the break stays the editor's choice, not baked in. A review preview with the VO is made with `--vo`.

## Placement rules (unchanged from v1.0)

- Guest episodes only. It goes after the cold-open hook, at the first clean conversational gap, never at 0:00. The first frame of a guest episode is the guest.
- Solo Signal Drops keep their own intro; Tech Tuesday keeps its own. The name line never opens a show cold (codex §19.5.1).

## Deliverables and source

- `mm_guest_bumper_16x9.mp4` and `mm_guest_bumper_9x16.mp4`: silent, H.264 yuv420p BT.709, CRF 18.
- `render_mm_guest_bumper.py` 2.0.0: one command per aspect.
  - Draws on a canvas in headless Chromium (Playwright) and pipes frames to ffmpeg. That gives anti-aliased strokes, which v1.0's PIL lines could not.
  - Reads `MO_FONTS` (the six house TTFs) and `MO_TOKENS` (`design-tokens.json`).
  - `--frame T` renders one still for QA.

## Changes from v1.0 (John)

1. The pulse became the house signal line: one weight, a real threshold and breach, and a grey dead line with gaps. It was a sine and a random-jitter burst.
2. The break moved from 5.3 s to the word "Mayhem" (7.1 s for take 1).
3. All colours and timings now come from tokens. "Mayhem," is in `semantic-high` and the body is in `on-dark-body`; v1.0 used white at 88 per cent.
4. The title uses the scan-line reveal. The name line moved to DM Sans at 46px for legibility; v1.0 had Space Mono at 34px.
5. Added the 9:16 layout; added 0.9 s so the fade clears the end of the read.
