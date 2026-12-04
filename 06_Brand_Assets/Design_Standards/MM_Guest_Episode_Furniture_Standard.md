# Metrics & Mayhem Guest-Episode On-Screen Furniture Standard

**Status: v1.1 DESIGN-BLESSED 2026-12-04 (Design, Will), pending Control registration.**
- v1.0 was proposed by the Podcast lane (John) on 3 Dec.
- Al approved the direction and liked the quote card. He left two notes for Design, on panel opacity and on transitions; both are ruled below.
- This repo copy is canonical. The G: copy in `06_Brand_Assets/Design_Standards/` is not.

**First use:** the season opener, Sun 6 Dec 2026. Its card plan lives in the episode folder on G:.

**Reference frames:** `samples/mm_furniture/mm_furniture_{name,quote,quote_long,chapter}_v1.1.png`.
- Drawn by `render_mm_furniture_ref.py`, a Design reference, not the producer.
- The Podcast lane's producer scripts render the burn and must match these frames.

## The three pieces

They are built on the `Video_Card_System_Standard` v2.0 geometry and `design-tokens.json`. No colour or face outside the system. Fonts come from `06_Brand_Assets/fonts/`.

### 1. Name card (lower third)

**Strip:**
- `dark-ground` at **95 per cent**, running from y 880 to the bottom edge of the frame. No sliver of picture below it.
- A 4px `teal` rule on its top edge.
- The ring mark centred on (120, 965).

**Text column x 200:**

| Line | Type | Colour | Baseline |
|---|---|---|---|
| Kicker (the episode title) | Space Mono Bold 22px, tracking 0.31em | `teal-bright` | 926 |
| Name | Montserrat ExtraBold 60px, tracking -1.5px | white | 988 |
| Descriptor | DM Sans 30px, one line | `on-dark-body` | 1026 (the action-safe line) |

**Use:**
- The guest at their first appearance and again out of the bumper.
- The host once, early.
- The descriptor is a claim about a person, so the guest or Emma (codex) confirms it before the burn.

### 2. Quote overlay

**Panel:**
- `dark-ground` at **85 per cent**.
- A 10px `teal` rule on the left edge.
- Starts at x 120; its bottom sits on the safe line, y 1026, and it grows upward.
- It hugs the quote: the widest line plus 64px, never full-width.

**Quote mark:** the typographic open quote, Montserrat ExtraBold 68px, `teal-bright`, hung left of the column at x 136.

**Quote:**
- Space Mono 44px, white, column x 200, measure 1180px (about 45 characters), leading 58px.
- **Two lines at most.** A quote that needs three is cut at a breath or dropped, never shrunk.
- VERBATIM from the final transcript, burned at the exact SRT timestamp; never a paraphrase.

**Attribution:** the name in Space Mono Bold 22px, tracking 0.31em, `teal-bright`, then 24px, then the context in DM Sans 28px, `on-dark-body`. Both on **one baseline**, 50px under the last quote line.

**Limit:** four per episode.

### 3. Chapter break card (full-frame interstitial)

- **Ground and grid, the same room as the bumper and outro:** `dark-ground`, one teal wash at `structure.wash.dark`, and the grid at teal 12 per cent on 80px cells.
- **Kicker:** `CHAPTER NN` in Space Mono Bold 28px, tracking 0.31em, `teal-bright`. NN is the chapter's number in the YouTube description, not a count of the cards.
- **Title:** Montserrat ExtraBold 88px, tracking -2px, white, centred.
- **Lens dot:** `teal`, 20px across, 62px under the title.
- **Use:** natural seams only (big topic turns); three per hour is the ceiling.

## Panel opacity (ruled 2026-12-04)

There are two values and no third:

| Panel | Opacity | Why |
|---|---|---|
| Name strip | 95 per cent | A label, so solid. |
| Quote panel | 85 per cent | A voice, so lighter. |

85 per cent is safe: over pure white video, the worst case, the panel composites to #314247. Against that, white text is 10.4:1, `teal-bright` 6.4:1 and `on-dark-body` 7.7:1, all WCAG AA.

## Motion (ruled 2026-12-04, from tokens 3.6.0 at 30 fps)

| Piece | In | Hold | Out |
|---|---|---|---|
| Name card, quote | Rise-fade, 320 ms (10 frames), 12px rise, easing `enter` | On at the line; off 1.5 s after it ends (`motion.reveal.card`) | Fade, 160 ms (`quick`, 5 frames), no movement |
| Chapter card | Dissolve, 320 ms | 2.2 s at full | Dissolve, 320 ms |

Never a hard cut to the chapter card.

**ffmpeg burn** (tested 2026-12-04). T0 is the cue and DUR is the time on screen:

```
-loop 1 -t DUR -framerate 30 -i card.png
[1:v]format=rgba,fade=t=in:st=0:d=0.333:alpha=1,fade=t=out:st=DUR-0.167:d=0.167:alpha=1,setpts=PTS+T0/TB[q];
[0:v][q]overlay=x=0:y='12*pow(1-min(1\,max(0\,(t-T0)/0.333))\,3)':eval=frame:enable='between(t,T0,T0+DUR)'
```

## Rules

- **Restraint is part of the standard.** This is conversation furniture, not wallpaper. Per episode: 2 to 3 name cards, at most 4 quotes, at most 3 chapter breaks.
- The name card and a quote never share the screen: both live bottom-left.
- Names and quotes come from the final-export transcript and SRT.
- **Ownership:**
  - The Podcast lane builds each episode's card set from this standard.
  - The standard itself and any change of style are Design's.

## History

- **v1.0 (John, 3 Dec):** proposed, with three samples.
- **v1.1 (Will, 4 Dec):**
  - Opacity and motion ruled.
  - Label tracking cut from about 0.75em to the token's 0.31em.
  - The name strip runs to the bottom edge.
  - One text column at x 200.
  - A typographic quote mark.
  - The quote panel hugs its text.
  - A two-line wrap rule.
  - One shared attribution baseline.
  - The wash, and a 12 per cent grid, on the chapter card.
