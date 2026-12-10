# Explainer One-Pager Standard

**v0.1 draft, 2026-12-09 (Design).** Pattern captured on Al's ask: "put this into the design system for the future". No producer exists yet (see Open items), so this is a pattern to build from, not a template to hand-build from. Tokens: `design-tokens.json` 3.6.0. System: `Brand_Design_System_v3.md`.

## What it is for

One page that explains one model, framework or taxonomy well enough that a reader can use it without the post or the talk around it. Use it for a framework from the book or a Tech Tuesday deep-dive, a lead magnet, a conference or meetup handout, a LinkedIn document post, or a website resource.

Not for: a news item, a list of tips, or anything without a single model at its centre. Those are carousels or quote cards.

## Reference

The pattern was taken from a third-party explainer one-pager: the Thoughtworks Technology Radar explainer, which Al shared on 9 Dec 2026. The image is kept privately on G: at `06_Brand_Assets/Reference_Patterns/2026-12-09_explainer_onepager_reference.png`. **Never put it in this public repo, and never copy its wording, icons, diagram or proportions one for one.** We keep the pattern, not the page.

## The pattern, in seven rules

1. **One diagram carries the model.** Everything else on the page explains the diagram. If the model cannot be drawn, it is not this format.
2. **The legend is the diagram.** Every colour or marker in the diagram appears again, identically, beside the text that names it. The reader decodes the code once.
3. **Three columns answer three questions.** Left: what it covers (the parts). Middle: what to do (the levels or actions, and the column that carries the legend). Right: why it matters (the outcomes).
4. **One item grammar throughout.** Each item is an icon or a legend dot, a bold heading of 1 to 3 words, and a description of 20 words or fewer. Every column has the same number of items: four by default, three to five allowed.
5. **Each column header carries a gloss.** It's the column title plus a plain-English line saying what the column is for.
6. **Hero row: diagram left, purpose right.** It's a square diagram beside a panel of three purpose items, using the same item grammar.
7. **One dark band closes the page.** It shows the name and the one-line promise on the left, and the URL and how often it's updated on the right.

```
+-----------------------------------------------------------+
| DISPLAY TITLE                         [ring] MASTERING OBS |
| One-sentence standfirst, two lines at most.               |
| +----------------------+  +-----------------------------+ |
| |                      |  | PURPOSE                     | |
| |   THE DIAGRAM        |  | (icon) Heading  description | |
| |   (square)           |  | (icon) Heading  description | |
| |                      |  | (icon) Heading  description | |
| +----------------------+  +-----------------------------+ |
| +-----------------+ +-----------------+ +---------------+ |
| | WHAT IT COVERS  | | WHAT TO DO      | | WHY IT MATTERS| |
| | gloss           | | gloss           | | gloss         | |
| | (icon) item x4  | | (dot) item x4   | | (icon) item x4| |
| +-----------------+ +-----------------+ +---------------+ |
|###########################################################|
|# Name · promise                       URL · cadence      #|
+-----------------------------------------------------------+
```

## Mastering Observability build

**Mode: light.** Writing renders light under the v3 mode rule, and this is a document. A dark version is not part of this standard.

| Element | Token or rule |
|---|---|
| Ground | `ground` #F6F8F7, one radial teal wash at 12 per cent (`structure.wash.light`), centred behind the diagram |
| Panels | `tint` #EAF6F3, radius 8px (`panel_large`), no shadow, no border |
| Title | Montserrat 800, `ink`, tracking -1.5px or tighter |
| Standfirst and descriptions | DM Sans 400, `muted` #3B5257 |
| Item and column headings | Montserrat 800, `ink` |
| Column gloss and eyebrows | Space Mono 700 uppercase, `teal-deep`, tracked. This replaces the quoted italic gloss in the reference, because the house has no italic display style. |
| Icons | One line style at one stroke weight, `teal-deep`, sitting in `tint` icon discs on white `panel` (the `tint` row in v3 §3 names icon discs) |
| Lockup | House lane, top right: ring mark plus MASTERING OBSERVABILITY. Podcast-lane content uses METRICS & MAYHEM instead, per `lockup.podcast_lane`. |
| Footer band | `navy` #0D2127, text `on-dark-body`, URL in `teal-bright`. This is the only dark area on the page. |

**Colour in the diagram (the rule that differs most from the reference).** The reference uses four unrelated hues, one per quadrant. The house has no categorical palette, and inventing one in a producer is failure mode F7. So:

- **Ordered levels** (rings, stages, maturity steps) use a teal ramp: `teal-deep` at the core, then `teal`, then `tint`, with `neutral-series` outermost if a fourth step is needed.
- **Levels that carry a meaning** use the semantic pair for the mode: `semantic-low` for safe or adopt, and `semantic-high` for caution or hold, and only where the level really means that.
- **Unordered categories** (quadrants, domains) are shown by position, a label and a 1px `border` rule, never by a new hue. A real need for a categorical palette is a token change, which only Al can approve, not a producer decision.
- Colour is never the only carrier: every dot in the legend sits beside its word.

**Canvas.** The master is A4 portrait, following `Long_Form_PDF_Standard_v2.md` for margins and print rules. Export a PDF for print and LinkedIn document posts, and a PNG at 2480x3508 for the web. A 1080x1350 social crop is a separate layout, not a resize, and is out of scope for v0.1.

**Type at A4.** Title 40pt, column titles 20pt, item headings 15pt, body 12pt (the `type.minimums.print` floor), gloss 9pt Space Mono tracked. That gloss is the one size under 12pt, allowed because it is a label and not body text. If the copy does not fit at 12pt, cut the copy; never shrink the type.

## Copy

Voice Codex §5 applies to every word. UK English, no em dashes. Headings are 1 to 3 words, descriptions 20 words or fewer, and the standfirst is one sentence. Parallel grammar inside each column: if one heading is a verb, all of them are.

## QA

Rendering is not shipping. Check it at A4 print size and at LinkedIn feed width (about 552px), where the title, diagram and legend must still read. Check the legend dots against the diagram colours by sampling, not by eye. Run a contrast check (AA) on every text and ground pairing, and confirm no hue on the page is missing from `design-tokens.json`.

## Open items

1. **Producer.** None yet. Build `producers/mo_explainer.js` reading `mo-tokens.js` when the first real one-pager is commissioned. Until then, nothing in this format is published by hand (failure mode F8).
2. **Icon set.** The estate has no icon set. Pick one open-licence line set and register it in the marks manifest before the first build. That's Design's proposal, and Al decides.
3. **Index row.** Control to add this standard to `00_Design_Standards_Index_v2.md` under Web, email and documents.
