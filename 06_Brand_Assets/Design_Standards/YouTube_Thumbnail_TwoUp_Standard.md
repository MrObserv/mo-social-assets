# YouTube Thumbnail Standard: Two-Up (guest episodes)

**Status: v1.1 DRAFT by Design (Will) 2026-12-03.** Al rejected benchmarks A to D. His target is Riverside's own render, made from our palette ("this is what I was expecting"). Design re-set it in the house fonts as the season opener's card (on G:, `03_Podcast/Thumbnail_System/YT_Two_Up_Benchmark_2026-12-03/`), which is now THE BENCHMARK. Treatments A to D below are kept only as a record of what was rejected. It then goes to the repo (`06_Brand_Assets/Design_Standards/`) and to Control for registration. It needs a Voice Codex change, because §19.6 currently says "never a floating box or a cut-out".

**Brief (Al, 3 Dec).** Riverside auto-generated six thumbnails for the season opener. Al liked two of them:
- "Empower your incident commander": black ground, a yellow highlight, cut-out faces;
- "Own the incident room": a stacked title with one word on a yellow bar.

Bring them into the approved design and make a benchmark for future videos. The old `YouTube_Thumbnail_Standard.md` was weak.

**Scope.**
- **Two-person Signal Drops (guest episodes).** Solo episodes keep `YouTube_Thumbnail_Standard.md` until a one-up version of this layout is drawn.
- **Tech Tuesday** keeps its own template (GR-2026-10-28-03).

## What we kept from Riverside, and what we changed

| Riverside | Ours | Why |
|---|---|---|
| Black, textured ground | `dark-ground` navy with one teal wash (`structure.wash.dark`) | The same dark shelf, in our palette. Navy is the house's black. |
| Yellow highlight | `semantic-high` #FFD166 (treatment A/B) or `teal-bright` (D, the fallback) | Yellow is already the Mayhem colour in this franchise: it is the breach on the bumper. That makes it a meaning, not a borrowed accent. Al reversed the July "no yellow" line (Hero_Thumbnail_Standard) on 3 Dec. |
| Condensed and serif display faces | Montserrat ExtraBold, caps | Tokens: one display face. The stack and the bar carry the energy, not the font. |
| Cut-out faces with a keyline | Kept | The look Al picked. The cut-outs fade into the ground at the shoulders, and the face stays the brightest thing on the card (§19.6). |
| AI-retouched faces, studio backdrops | Never | Faces come from our own recording frame, untouched. |

## THE BENCHMARK LAYOUT (Al, 3 Dec): the season opener's card

- **Ground and panel:** `dark-ground` navy, with a flat `dark-panel` block in the centre (about x 337 to 940, y 108 to 647).
- **Portraits:** host left, guest right, black and white, large (heads fill about 60 per cent of the height). They bleed off the outer and bottom edges and overlap the panel's edges. No keyline, no colour cast, faces untouched.
- **Top lines (Al, 3 Dec):** `MASTERING OBSERVABILITY` in Space Mono, `teal-bright`, small. Under it, `METRICS & MAYHEM PODCAST` in Space Mono, `on-dark-soft`. Both centred above the panel.
- **Title:** Montserrat ExtraBold, white, every line the same size, centred in the panel: OWN THE / INCIDENT / ROOM. One word sits on a `semantic-high` bar, in `dark-ground` type.
- **Guest line:** "with <Guest Name>" in DM Sans, `on-dark-body`, under the title.
- **Nothing at the foot of the panel:** the endorsement there clashed with the portraits' shoulders (Al, 3 Dec). The brand now rides at the top.
- **Removed from Riverside's version:**
  - EPISODE 01 and PODCAST in all four corners: clutter, and the number was wrong.
  - "NEW EPISODE EVERY WEEK. LISTEN NOW.": not true of guest episodes, and not checked copy.
  - Riverside's condensed and Roboto faces: off brand.

## Earlier layout (A to D, rejected 3 Dec)

**Portraits.**
- Host on the left, guest on the right.
- Each is cut from the SAME recording frame, faces forward, and scaled to 640px tall.
- They bleed off the outer and bottom edges.
- Head and shoulders only: the body fades into the ground from 60 per cent of the portrait's height. The inner edge fades over 70px, so the straight split of a side-by-side frame never shows.
- **Keyline:** 15px, round, around the head and shoulders, fading with them.

**Title, centred between the faces in a column 560px wide.**
- 3 to 5 words, caps, stacked one per line, each line fitted to the column (at most 200px).
- One small connector line at 64px is allowed ("THE", "YOUR").
- Exactly ONE word sits on the highlight bar, in `dark-ground` type. It is the word that does the work ("INCIDENT", "EMPOWER").
- The block is centred vertically.

**Brand.**
- `METRICS & MAYHEM · SIGNAL DROP` in Space Mono Bold, `teal-bright`, top centre.
- `FROM MASTERING OBSERVABILITY` (`lockup.endorsement.youtube_thumbnail`, never typed) in Space Mono, `on-dark-soft`, bottom centre.

**Safe areas.** Nothing important bottom-right, where YouTube's duration stamp sits (only the guest's shoulder is there). All text inside 48px of the edges.

## The treatments (Al picks one)

| | Portraits | Keyline | Bar | From |
|---|---|---|---|---|
| **A** | colour | white | `semantic-high` | "Empower your incident commander" |
| **B** | black and white | `semantic-high` | `semantic-high` | "Own the incident room" |
| **D** (fallback) | colour | white | `teal-bright` | fully on the house palette, no yellow |

**C** is A with a second title, to prove the system flexes.

## Title copy

- The thumbnail line is NOT the episode title. It is the click line, 3 to 5 words.
- It comes from the episode itself and is checked by Voice Codex like any other on-asset copy.
- Benchmark lines: "OWN THE INCIDENT ROOM" and "EMPOWER YOUR INCIDENT COMMANDER" (Riverside's suggestions; both still need Emma's pass).

## Gates (every render)

1. **One-second test:** the render reads at 160x90. The benchmark sheet shows it.
2. Both heads complete, with headroom; faces the brightest things on the card; no straight cut edge visible; no mirrored portrait (§24.15).
3. One highlighted word, one show line, one endorsement.

## Tooling (CODE, Al 3 Dec: "this now has to be programmatic")

The canonical builder makes it: `tools/thumbnail_builder.py` v1.8.0, the `--two-up` mode. One builder, per codex §19.6 and the one-tool ruling GR-2026-10-28-02.

```
python3 tools/thumbnail_builder.py --two-up --episode 0 \
  --title "OWN THE/[INCIDENT]/ROOM" \
  --headshot "03_Podcast/Thumbnail_System/Portraits/host_allan_mann_bw.png" \
  --guest-headshot guest.png --guest-name "Guest Name" \
  --outdir "03_Podcast/Episodes/<folder>" [--ship]
```

**It matches the approved card.** Every number in `CONFIG["two_up"]` is measured off the approved season-opener card. Given that card's own portraits, the builder reproduces it, and the remaining difference is text anti-aliasing:

| Check | Result |
|---|---|
| Pixels differing by more than 30 levels | 1.2 per cent |
| Mean difference | 5.7 levels |
| Comparison sheet | `_builder_vs_approved.png` |

**Portraits.**
- **Host:** the same file every episode, `Portraits/host_allan_mann_bw.png`. It is Al's portrait from the approved card, already cut out.
- **Guest:** a head-and-shoulders photo. With transparency it is used as it is; without, the builder cuts it out with rembg (`isnet-general-use`).
- **Placement:** both are scaled to the benchmark's head heights (676 and 665px) and placed on its head centres (x 210.8 and 1067).
- **Edges:** an edge is softened only when it is a straight crop that shows on the canvas. Natural silhouettes stay crisp, as on the approved card.

**Type:** on the benchmark's baselines and sizes.

**Gates.**
- Exactly one `[highlighted]` line.
- No portrait may cover more than 0.4 per cent of a title line's box.
- The QA sheet shows full size and 160x90.

## Changes this needs elsewhere (routed through Control)

- **Codex §19.6 (Emma):** allow cut-out portraits with a keyline on two-person thumbnails.
- **`Hero_Thumbnail_Standard.md`:** strike the yellow ban. Its palette (#0a0e17, #64ffda) also predates tokens 3.x.
- **`YouTube_Thumbnail_Standard.md`:** point two-person episodes here.
