# Design Standards Index

**One line per standard. History lives in the changelog, not here.**

Updated 2026-12-04 (podcast and video rows, by Control on Design's DS-2026-12-03-03 and DS-2026-12-04-01; the rest as at 2026-09-11). Owner: Growth. Canonical tokens: `design-tokens.json`. Canonical system: `Brand_Design_System_v3.md`.

## Foundations

| Standard | Covers |
|---|---|
| `Brand_Design_System_v3.md` | **v3.1.0, ratified 2026-09-11.** Tokens, modes, type, structure, motion. Supersedes v2.0 and every palette table in the files below. |
| `design-tokens.json` | Machine-readable tokens. Every producer reads this. Never hand-edit a producer palette. |
| `Logo_and_Marks_Standard.md` | Ring mark, crosshair, lens wash, lockup by lane. |
| `Contrast_Audit_2026-09-11.md` | Every pairing measured against WCAG AA. Re-run on any colour change. |
| `producers/mo-tokens.js` · `producers/mo_tokens.py` | The read path. A producer that defines a hex is a defect. |

## Web, email and documents

| Standard | Covers |
|---|---|
| `Email_Standard.md` | Beehiiv HTML email, 600px single column, dark-mode handling. |
| `Email_Signature_Standard.md` | Outlook signature, text only. |
| `Long_Form_PDF_Standard_v2.md` | Ebooks, lead magnets, client deliverables. A4, dark cover, light interior. |
| `../Slide_System/Slide_Design_System.md` | Eleven deck masters, running order, dark-slide budget. |
| Pull-quote block | `07_Website/08_SEO_Improvement_Plan/23_PULL_QUOTE_STANDARD_PROPOSAL_2026-07-16.md` |

## Diagrams

| Standard | Covers |
|---|---|
| `Diagram_Standard.md` | Families 1 and 2, eighteen-pattern catalogue, arrow grammar, theme flag. |
| `Architecture_Diagram_Standard.md` | Family 3. C4 and OTel, four modes, line-icon language. |
| Shared QA gate | Fourteen points, carried verbatim in both files. Neither is ahead of the other. |

## Social, static

| Standard | Covers |
|---|---|
| `Blog_Thumbnail_Standard.md` | Blog and byte-size OG cards, 1200x630. |
| `OG_Card_Standard.md` | Episode OG cards. Not the blog card. |
| `The_Signal_Card_Standard.md` | Newsletter masthead, 1200x630, continuing issue number. |
| `Carousel_Standard.md` | LinkedIn and Instagram, 1080x1350, 5 to 7 slides. |
| `Quote_Card_Standard.md` | 1080x1080. Verbatim body line, producer-built. |

## Podcast and video

| Standard | Covers |
|---|---|
| `Episode_Launch_Pack_Standard.md` | What ships with an episode. |
| `Tech_Tuesday_Standard.md` | Series identity, terminal motif, TUE chip. |
| Square episode art | 3000x3000 both series. Waveform = Signal Drop, terminal = Tech Tuesday. **Guest episodes (Al, 2026-12-04): series `guest_spot`**, the waveform square with a SUN chip, label GUEST SPOT, no episode number, foot WITH <GUEST>. Producer `producers/mo_episode_square.js` 1.1.0. |
| `YouTube_Thumbnail_Standard.md` | 1280x720, three approved variants. Solo episodes; two-person guest episodes use the Two-Up standard below. |
| `YouTube_Thumbnail_TwoUp_Standard.md` | **v1.1 draft, 2026-12-03 (Design).** Two-person guest episodes, 1280x720. Benchmark: the season-opener card (on G:), approved by Al on 3 Dec as reported by Design. Producer `tools/thumbnail_builder.py` 1.9.0 (registered 2026-12-09; was 1.8.0), `--two-up`. Open: Codex §19.6 wording still says no cut-out, and that change is the Voice Codex lane's. |
| `Shortform_Bookend_Standard.md` | Generic 9:16 intro and outro, plus the generic END bookend for shorts in 9:16 and 1:1 (added 2026-12-09, DS-2026-12-09-02; approved by Al on 9 Dec as reported by Design). Producer `tools/thumbnail_builder.py` 1.9.0, `--end-bookends` with `--ghost c3` (default) or `a1`; outputs `bookend_end_9x16.png`, `bookend_end_1x1.png` and `bookend_end_qa.png` in `Shortform 9-16 viid/bookends/`. Intro and outro bookends are reported by Design as pixel-identical to 1.8.0. Open: Codex §19.7 bump and copy check are the Voice Codex lane's; Al has not ruled on retiring the old centred outro. |
| `Video_Card_System_Standard.md` | Four burned card types, SRT timing. |
| `Podcast_Intro_Standard.md` | Cold open, 7s. |
| `MM_Guest_Bumper_Standard.md` | **v2.0, Al approved 2026-12-03.** Guest-episode bumper, about 11s, 16:9 and 9:16, the house signal line animated. Producer `render_mm_guest_bumper.py` 2.0.0. |
| `MM_Guest_Episode_Furniture_Standard.md` | **v1.1, Design-blessed 2026-12-04.** Guest-episode name card, quote card and chapter card. Reference frames from `render_mm_furniture_ref.py` in `samples/mm_furniture/`; the Podcast lane's producer renders the burn and must match them. |
| `MM_Outro_Standard.md` | **v1.0, Al approved 2026-12-03.** Long-form YouTube end card, 20s, one outro for all long-form shows. Producer `render_mm_outro.py` 1.0.0. Supersedes `Podcast_Outro_Standard.md`. |
| `Podcast_Signal_Check_Standard.md` | Q&A bumper, 2.4s. Supersedes the Q&A transition. |
| `Hero_Thumbnail_Standard.md` | **PARKED POC.** Not production. |

## Production

| Standard | Covers |
|---|---|
| `Thumbnail_Producer_Routing.md` | Which producer builds what. |
| `Blog_Newsletter_Folder_Standard.md` | Where assets are filed. |
| `Shortform_Video_Publishing_Standard.md` | Clip publishing and packs. |

## Stamped as superseded, pending edit

`07_Website/Web_Design_Best_Practices.md` — superseded on tokens by v3. Not yet stamped. Add the supersession line at the top and strip lines 65 to 70.

## Retired

`Brand_Design_System_v2.md` (tokens superseded by v3) · `Long_Form_PDF_Standard.md` v1.0 (pre-v2.0 palette, retired wholesale 2026-09-11) · `Podcast_QA_Transition_Standard.md` (superseded by Signal Check) · `Podcast_Outro_Standard.md` (superseded by `MM_Outro_Standard.md`, 2026-12-03) · `Canva_Brand_Kit_Setup.md` and `Canva_Library_Audit_2026-07-01.md` (Canva retired 2026-09-11; quote card and carousel move to producers) · all `*.bak` files (move to `_archive/`, versioning is the changelog's job).

## QA, applies to everything

Rendering is not shipping. Open it at full size and at the size it will actually be seen. Two passes minimum, fresh eyes on the second, an independent challenge for anything client-facing. Diagrams clear the fourteen-point gate. Codex §5 applies to every word on every asset.
