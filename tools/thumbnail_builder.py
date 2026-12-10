#!/usr/bin/env python3
"""Metrics & Mayhem canonical thumbnail builder.

Codified per Voice Codex v1.9.16 (section 19.6) and v1.9.20 (section 19.7).
Builder v1.3.0 (2026-07-06, ID-2026-07-03-03): guaranteed square-art title/numeral
clearance (holds at 64px) + the coordinated YouTube tight-face crop. See the dated
changelog line at the bottom of this file for the full note.
One command produces every episode surface from a single source headshot:

  NN_thumbnail_youtube.png  1280x720, headshot variant
  NN_thumbnail_og.png       1200x630, no-headshot Signal Drop template
  NN_episode_art.jpg        3000x3000 square Spotify episode art, giant-numeral
                            concept (duotone portrait, mint episode number)
  bookend_intro_<slug>.png  1080x1920 vertical clip intro (1.0s pre-roll),
                            no CTA (section 19.7)
  bookend_outro_<slug>.png  1080x1920 vertical clip outro (1.5s post-roll),
                            four locked CTA blocks (section 19.7)
  NN_thumbnail_qa.png       QA comparison sheet (candidate vs Ep 17 reference,
                            full size and 160x90, plus the square art at
                            240/160/64; the section 19.6 eyeball gate)
  bookend_qa_<slug>.png     QA sheet for the vertical bookend pair at preview
                            and one-second-test size (section 19.7 eyeball gate)

The vertical bookends replace the retired Node kit (mo_visual_kit.js bookends):
one canonical builder, one config block, no drift. Bookends use the same brand
family (fonts, palette, lens mark) as the thumbnails.

Layout family is locked to the Ep 17 canonical exemplar
(03_Podcast/Episodes/17_Position_Before_the_Page/17_thumbnail_youtube.png).
Every layout parameter lives in CONFIG below; there are no magic numbers in
the drawing code. Any change to typography, palette, or layout requires a
BUILDER_VERSION bump and a codex bump in the same patch.

Usage:
  python3 thumbnail_builder.py --episode 19 \
      --title "THE CAVE / YOU WON'T / INSTRUMENT." \
      --subtitle "The dashboard you won't build." \
      --quote "Avoidance is the signal." \
      --headshot "/path/to/19_headshot.png" \
      --outdir "/path/to/03_Podcast/Episodes/19_The_Cave_You_Wont_Instrument" \
      [--ship]

Default run writes to <outdir>/_staging/ plus the QA sheet. --ship writes the
finals into <outdir> directly. "/" in --title forces explicit line breaks.
--src-crop l,t,r,b (fractions 0..1) isolates the portrait region of a concept
frame; clean NN_headshot.png sources need no crop. --gaze left|right|camera
drives the section 24.15 placement table; the portrait is never mirrored.

Fonts are cached in 06_Brand_Assets/fonts/ (OFL licensed); the builder never
falls back to system fonts. Logo is rendered from 06_Brand_Assets SVGs via
cairosvg. Determinism: identical inputs produce identical pixels; the config
hash and builder version are embedded in the PNG metadata.
"""

import argparse
import hashlib
import io
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from PIL.PngImagePlugin import PngInfo

BUILDER_VERSION = "1.9.0"

# GAZE / EXPRESSION CAPTURE IS A HUMAN PROCESS HABIT, NOT CODE (ID-2026-07-03-03,
# codex 24.15): capture a look-left / look-right gaze-still and a calm-direct
# expression frame at each Riverside sit-down. The builder only places what it is
# given (--gaze flips layout; the portrait is never mirrored); it cannot generate a
# gaze, so this stays a per-episode capture habit at the shoot, not a code change.

# Project-relative paths only. Never hardcode session mounts (see the
# 2026-06-08 watcher incident). MM_PROJECT_ROOT overrides for runs from a
# scratch copy when the OneDrive mount serves a stale file (recurring hazard,
# see workspace-consolidation memory 2026-06-11).
_CC_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.environ.get("MM_PROJECT_ROOT") or os.path.dirname(_CC_DIR)
BRAND_DIR = os.path.join(_PROJECT_ROOT, "06_Brand_Assets")
FONT_DIR = os.path.join(BRAND_DIR, "fonts")

# The single read path for brand tokens. mo_tokens.py lives in the producer
# home, not beside this file, so its directory is put on the path explicitly
# rather than relying on the cwd. MO_TOKENS still wins inside mo_tokens for an
# out-of-tree token file.
sys.path.insert(0, os.path.join(BRAND_DIR, "Design_Standards", "producers"))
from mo_tokens import T  # noqa: E402  (needs BRAND_DIR, so it cannot sit up top)
REFERENCE_YT = os.path.join(
    _PROJECT_ROOT, "03_Podcast", "Episodes",
    "17_Position_Before_the_Page", "17_thumbnail_youtube.png")

# Canonical short on-card strings derived from Codex 26.1 / 26.2. Cards are
# video frames, not clickable, so the short display form is used (the resolved
# URLs themselves live in the show notes and 26.1). Any change is a codex bump.
BOOK_TITLE = "Metrics & Mayhem"
BOOK_FREE_CHAPTER = "Free chapter at masteringobservability.com"

# =====================================================================
# CONFIG: the single source of layout truth (Codex section 19.6).
# All sizes in px on the target canvas. Colours are hex sRGB.
# =====================================================================
# ---------------------------------------------------------------------
# PALETTE: resolved from design-tokens.json at import. No hex lives here.
#
# This block used to carry eight literal hexes. Four are retired under v3:
# the three old navy gradient stops and the old mint accent, plus the old mid
# teal on the footer. Every card this builder has ever produced therefore
# shipped off-palette. Repointed 2026-09-18 on Al's ruling (repoint all
# surfaces, re-render on next use).
#
# The role NAMES are unchanged, so no call site moves. What changes is where
# their values come from. Two maps: the dark roles for the podcast and video
# surfaces, which are correctly dark under v3, and the light roles for The
# Signal masthead, which is writing and therefore renders light.
#
# The grid and glow knobs are DELETED rather than repointed. v3 replaces the
# gradient, the grid and the glow with a flat ground plus ONE radial teal
# wash, whose opacity lives in structure.wash. Those were retired concepts,
# not merely retired values.
# ---------------------------------------------------------------------
def _dark_roles():
    d = T.dark
    return {
        "navy_0": d["dark-ground"],      # flat ground (was gradient stop 0.0)
        "navy_1": d["dark-motif"],       # structural tint (was stop 0.6)
        "navy_2": d["dark-panel"],       # panel (was stop 1.0)
        "bar":    d["dark-motif"],       # bottom bar fill
        "mint":   d["teal-bright"],      # accent on dark
        "teal_mid": d["on-dark-soft"],   # footer label
        "grey":   d["on-dark-soft"],     # bookend subtitle / CTA detail
        "border": d["dark-border"],      # hairline rules
        "ink":    "#FFFFFF",             # the dark set has no pure-white token
    }


def _light_roles():
    lt = T.light
    return {
        "navy_0": lt["ground"],          # flat ground
        "navy_1": lt["tint"],
        "navy_2": lt["panel"],
        "bar":    lt["tint"],            # bottom bar fill
        "mint":   lt["teal"],            # accent on light
        "teal_mid": lt["teal-deep"],     # label / issue line
        "grey":   lt["soft"],
        "border": lt["border"],          # hairline rules
        "ink":    lt["ink"],
    }


CONFIG = {
    "palette": _dark_roles(),
    "palette_light": _light_roles(),
    "fonts": {
        "title":    "Montserrat-ExtraBold.ttf",  # Proxima Nova Bold substitute
        "subtitle": "DMSans-Regular.ttf",
        "pill":     "DMSans-Bold.ttf",
        "mono":     "SpaceMono-Bold.ttf",
        "mono_light": "SpaceMono-Regular.ttf",  # issue line only (bot ink-coverage evidence 2026-09-18)
    },
    "margin": 60,                   # global left/right content margin
    "lockup": {                     # lens mark + wordmark, top corner
        "y": 30,                    # top of the lens mark
        "mark_px": 38,
        "gap_mark_to_text": 18,
        "wordmark": "METRICS & MAYHEM",
        "size": 17, "tracking": 5, "colour": "mint",
    },
    "badge": {                      # format badge beside the wordmark
        "gap_from_wordmark": 30,
        "size": 14, "tracking": 3,
        "pad_x": 14, "pad_y": 9, "radius": 3,
        "fill": "mint", "text_colour": "navy_0",   # filled style (Signal Drop)
        "outline_px": 2,                            # outlined style (Deep Dive)
    },
    "title": {
        "top": 138,                 # cap top of first line
        "max_width": 640,
        "size_by_lines": {1: 96, 2: 88, 3: 78, 4: 66},
        "line_height": 0.98,        # of font size
        "tracking": -1,
        "wrap_chars": 13,           # soft wrap when no explicit "/" breaks
        "colour": "ink",
    },
    "subtitle": {
        "gap_below_title": 28, "size": 24, "colour": "mint",
    },
    "pill": {                       # Hard Stop pull-quote, lower third
        "bottom_gap": 70,           # gap from pill bottom to bar top
        "height": 80, "border_px": 2,
        "border": "mint", "fill_rgba": (10, 20, 32, 184),
        "size": 28, "min_size": 20, "max_width": 760,   # font steps down to fit
        "pad_x": 38, "colour": "ink",
    },
    "footer": {
        "bar_height": 62, "rule_opacity": 0.08,
        "size": 13, "tracking": 4,
        "colour": "teal_mid", "bullet_colour": "mint",
        "text": "EPISODE {n} • ALLAN MANN • MASTERINGOBSERVABILITY.COM",
    },
    "headshot": {                   # section 19.6 integration rules
        "slab_from_x": 620,         # inner edge of the portrait slab (1280 canvas)
        "feather_width": 300,       # alpha ramp 0 to 1, inner edge only
        "saturation": 0.78,         # graded toward the navy slate
        "brightness": 0.95,
        "navy_tint": 0.14,          # blend toward navy_1 (Ep 17 slate grade)
        "v_anchor": 0.30,           # vertical overflow bias toward the crown
    },
    "yt": {"w": 1280, "h": 720,
        # ID-2026-07-03-03: coordinated "tight face" mode (opt-in via --tight-face
        # or the _thumbnail_tight_face sidecar / _clip_overrides "_THUMBNAIL_TIGHT_FACE").
        # A tighter face crop (~+15-18%) reads better at feed scale, but the enlarged
        # head reaches further into the text column, so it is NOT a standalone crop:
        # the quote pill is shrunk + its max width pulled in, and the title column is
        # narrowed, so neither collides with the face. All three move together.
        "tight_face": {
            "zoom": 1.16,               # +16% portrait zoom (within the 15-18% ask)
            "v_anchor": 0.24,           # bias the extra height toward the crown a touch more
            "pill_max_width": 560,      # was 760; pull the quote box in so it clears the face
            "pill_size": 26,            # slightly smaller quote text to match the narrower box
            "title_max_width": 560,     # was 640; narrow the title column to match
        },
    },
    "og": {                         # 1200x630, no headshot (section 19.6)
        # OG Composition Standard (GR-2026-07-11, "layout B — centred", Al-approved):
        # two columns share ONE optical axis. Left column = the episode title
        # (white hero), vertically centred in the content band. A mint vertical
        # DIVIDER at 58% anchors the two columns. Right column = "Allan's Hard Stop"
        # (mint payoff), centred in its own column AND vertically centred to the same
        # band centre, so neither column floats. Top band = lockup + badge; bottom
        # band = full-width footer + watermark.
        "w": 1200, "h": 630,
        "title_max_width": 600,     # left column runs margin(60)..660
        "size_by_lines": {1: 92, 2: 84, 3: 76, 4: 64},
        "band": {"top": 140, "bottom": 500},   # both columns centre on this band's midpoint
        "divider": {"x": 700, "top": 150, "bottom": 500,
                    "colour": "mint", "opacity": 0.32, "width": 1},
        "quote_block": {            # right column, centred (layout B)
            "cx": 933,              # optical centre of the divider..right-margin column
            "label": "ALLAN'S HARD STOP", "label_size": 14, "label_tracking": 3,
            "label_colour": "teal_mid",
            "gap_label_to_rule": 17, "rule_w": 34, "rule_h": 3, "gap_rule_to_quote": 28,
            # Short Hard Stops used to let the label sag because the whole compact
            # block was mathematically centred. Keep their internal rhythm tighter
            # and cap the label near the left title's visual start instead.
            "short_max_lines": 3,
            "short_gap_label_to_rule": 12,
            "short_gap_rule_to_quote": 22,
            "max_top_below_title": 17,
            "size": 32, "line_height": 1.3, "colour": "mint", "wrap_chars": 17,
        },
        "accent_line": {"width": 64, "height": 4, "gap": 22},
        "watermark": {"px": 88, "opacity": 0.45, "inset": 60},  # 40 to 60 percent per 24.11
        "footer_left": "EPISODE {n} • ALLAN MANN",
        "footer_right": "MASTERINGOBSERVABILITY.COM",
    },
    "signal": {                     # 1200x630 The Signal newsletter masthead card (no headshot)
        # The Signal Card Standard (2026-08-21, Al): the MASTER brand (MASTERING
        # OBSERVABILITY) is the lockup on this cross-property surface, NOT "Metrics &
        # Mayhem" (that is reserved for the book + podcast). THE SIGNAL masthead + a
        # "The weekly observability newsletter" descriptor so it is never mistaken for
        # the Signal Drop podcast; issue number + date; the week's lead headline as the
        # hero. Same dark navy + mint surface + fonts as the OG/episode cards.
        # Continuing counter: the 2026-08-21 rebrand is ISSUE 101, never "01".
        # See Design_Standards/The_Signal_Card_Standard.md.
        "w": 1200, "h": 630,
        # No "house" string: the wordmark is resolved through T.lockup_for(),
        # which raises for a surface in neither lockup lane. A literal here is a
        # literal somebody can edit into the wrong brand.
        "masthead": "THE SIGNAL",
        "descriptor": "The weekly observability newsletter",
        "kicker": "THIS WEEK'S LEAD",
        # TYPE SCALE, corrected 2026-09-18. THE NAMEPLATE IS THE HERO, not the
        # lead headline. This block was inherited wholesale from the dark
        # v1.4.0 card, where the headline WAS the hero at 90-100px against a
        # 58px nameplate. The 2026-09-18 repoint changed the palette, the mode,
        # the mark and the lockup and NEVER TOUCHED THE TYPE SCALE, so the card
        # rendered with its hierarchy inverted: the masthead of the publication
        # was the third-largest thing on its own masthead card.
        #
        # These values are the ratified mockup on the MO Design System page,
        # measured at 1200x630: nameplate 92, issue 22, descriptor 26,
        # kicker 19, headline 52 at two lines. The nameplate must stay LARGER
        # than the largest headline step; assert_signal_hierarchy() enforces it.
        # GEOMETRY reconciled to the ratified mockup 2026-09-18 (second pass).
        # The type SIZES were corrected earlier today; the PLACEMENT was not, and
        # was still the dark episode card's. Five divergences, all measured off
        # the mockup on the MO Design System page rather than judged by eye:
        #   margin 60 -> 80          (mockup padding is 64px 80px)
        #   issue line right-margin  -> baseline-adjacent, 28px after the plate
        #   rule full-width at 0.35  -> 150px solid teal
        #   accent tick after the headline -> deleted; the 150px rule IS the tick
        #   filled footer band + watermark -> hairline rule, EVERY FRIDAY copy
        # ABSOLUTE Y POSITIONS, measured off the ratified mockup's live DOM at
        # 1200x630 on 2026-09-18 (third pass). The second pass matched sizes and
        # order but derived each y from the previous element's height as
        # size * 1.2 - the mockup's line boxes are ~1.65x, so the whole stack
        # crept upward cumulatively: rule 28px high, headline 36px high. Pixel-
        # scanning the rendered PNG against DOM getBoundingClientRect measurements
        # is what caught it; absolute values remove the whole error class.
        "margin": 80,
        # v1.6.2: values re-tuned from the bot's pixel-diff of the v1.6.1 render
        # against the mockup (vertical deltas -7..-17, widening down the stack;
        # line pitch measured 64 vs 57 rendered). Vertical numbers only - the
        # bot's own caveat: horizontal extents from a 2.04x screenshot are not
        # trustworthy, issue_size excepted because monospace advance is
        # arithmetic (378 mockup = size 20 at tracking 3).
        "lockup_y": 64, "lockup_mark_px": 40, "lockup_gap": 18, "lockup_text_size": 21,
        "nameplate_y": 111, "nameplate_size": 92, "nameplate_tracking": -3,
        "issue_size": 20, "issue_tracking": 3, "issue_gap": 28, "issue_gap_min": 16,
        "descriptor_y": 239, "descriptor_size": 26,
        "rule_y": 310, "rule_len": 150, "rule_width": 2,
        "kicker_y": 342, "kicker_size": 19, "kicker_tracking": 5,
        "headline_y": 392,
        "footer_size": 19, "footer_tracking": 4, "footer_rule_y": 517, "footer_text_y": 539,
        "footer_text": "EVERY FRIDAY · MASTERINGOBSERVABILITY.COM",
        "headline_upper": False,
        "headline_max_width": 1040,
        # Refit to the v1.6.2 envelope: headline_y 392 to footer rule 517 minus
        # 8px, at the measured line-height 1.23. The bot's numbers kept 36/28,
        # which OVERFLOW that envelope (3-line @36 ends 516 vs limit 509) - the
        # collision assert would refuse every 3-line lead. 34/24 fit with 1/6px
        # clearance. The mockup is a 2-line lead; 52 is its exact setting.
        "size_by_lines": {1: 58, 2: 52, 3: 34, 4: 24},
        "headline_min_size": 24,
        "headline_line_height": 1.23, "headline_tracking": -1, "wrap_chars": 24,
        # accent_line, watermark, footer_left and footer_right were DELETED at
        # v1.6.0, not merely left unused: keeping them implied this card has a
        # ring watermark and a two-part footer bar, which is what the mockup
        # does not have. A dead config key reads as a spec.
    },
    "art": {                        # square Spotify episode art ("giant numeral", v1.9.17)
        "size": 3000,               # 1:1, JPEG sRGB; Spotify min 640, Apple min 1400
        "jpeg_quality": 90,
        "duotone": {"black": (8, 11, 18), "mid": (70, 95, 110), "white": (235, 245, 245)},
        "portrait_min_h_frac": 0.92,    # portrait covers full width, at least this height
        "fade_from": 0.50, "fade_span": 0.32,   # bottom gradient into navy
        "strip_h": 140, "strip_fill": (13, 20, 32),     # top wordmark strip
        "strip_font": 56, "strip_tracking": 20,
        "numeral_size": 1050, "numeral_tracking": -20,  # mint episode number, bottom-right
        "numeral_opacity": 224, "numeral_margin_x": 120, "numeral_margin_y": 80,
        "title_x": 210, "title_max_width_frac": 0.60,
        "title_size": 330, "title_min_size": 160, "title_line_height": 1.05,
        "title_last_baseline": 2700,
        "art_title_max_chars": 16,  # default art title derivation cutoff
        # ID-2026-07-03-03: real clearance between the title block and the giant
        # numeral. The title's longest line is capped so its right edge stays at
        # least this many px clear of the numeral's left edge, and the title font
        # steps down until it fits. 120px on the 3000 canvas = ~2.6px at the 64px
        # QA size, so the two never touch even at list-scan scale (the numeral
        # collision that shipped on 2-digit episodes like Ep 22 "SIX-WEEK").
        "numeral_title_clearance": 120,
    },
    "two_up": {                     # 1280x720 guest-episode YouTube thumbnail (v1.8.0)
        # Two-Up Standard (Al, 3 Dec 2026). THE BENCHMARK is the approved season-opener
        # card (on G: in 03_Podcast/Thumbnail_System/YT_Two_Up_Benchmark_2026-12-03/).
        # Every number below is MEASURED off that card, so the builder reproduces it:
        # given the benchmark's own portraits it matches the approved layout, and any
        # other pair of portraits is normalised to the same head height and centres.
        "w": 1280, "h": 720,
        "panel": {"x0": 335, "x1": 940, "y0": 109, "y1": 652},
        "brand_line": "MASTERING OBSERVABILITY",   # Al, 3 Dec: above the show line
        "brand_baseline": 44, "brand_size": 17, "brand_tracking": 4,
        "show_line": "METRICS & MAYHEM PODCAST",
        "show_baseline": 84, "show_size": 26, "show_tracking": 3,
        "centre_x": 638,
        "title": {"col_w": 500, "start_size": 150, "min_size": 60, "step": 2,
                  "cap": 0.72, "gap": 0.30,      # of size: cap height, line gap
                  "top": 175, "bottom": 555,     # the title stack centres in this band
                  "bar_pad_x": 20, "bar_pad_y": 14},
        "guest": {"size": 36, "below_gap": 26, "prefix": "with "},
        "portrait": {
            # measured off the benchmark: cut-out height and head centre per side
            "host_h": 676, "host_head_x": 210.8,
            "guest_h": 665, "guest_head_x": 1067.0,
            "bottom_bleed": 0,        # cut-outs sit on the bottom edge
            "feather": 90,            # px alpha ramp, ONLY on an edge that is a straight
                                      # crop (e.g. a split recording frame) or that lands
                                      # inside the canvas; natural silhouettes stay crisp
            "straight_run": 0.25,     # share of rows solid at an edge = a straight crop
            "alpha_floor": 48,        # matting noise below this alpha is dropped
            "contrast": 1.0, "brightness": 1.0,     # benchmark portraits are pre-graded
            "rembg_model": "isnet-general-use",     # only if a portrait has no alpha
            "max_title_overlap": 0.004,             # share of a title line's box a face may cover
        },
    },
    "bookend": {                    # vertical clip bookends, 1080x1920 (section 19.7)
        "w": 1080, "h": 1920,
        "safe_top": 200,            # keep all text within the central band;
        "safe_bottom": 1720,        # platform UI covers the extremes (19.7)
        "wordmark_y": 150, "wordmark_size": 24, "wordmark_tracking": 6,
        "mark_px": 110, "mark_y": 250,          # lens mark, centred under wordmark
        "mark_opacity_intro": 0.30, "mark_opacity_outro": 0.18,
        "footer_y": 1772, "footer_size": 18, "footer_tracking": 4,
        "footer_text": "MASTERINGOBSERVABILITY.COM",
        "intro": {
            "badge_y": 620, "badge_size": 24, "badge_tracking": 4,
            "badge_pad_x": 24, "badge_pad_y": 13, "badge_radius": 4,
            "title_top": 760, "title_max_width": 940,
            "size_by_lines": {1: 150, 2: 132, 3: 104, 4: 84},
            "wrap_chars": 14, "line_height": 1.04, "tracking": -1,
            "subtitle_gap": 56, "subtitle_size": 38,
            "marker_gap": 54, "marker_size": 26, "marker_tracking": 6,
        },
        "outro": {
            "head_top": 372, "head_size": 112, "head_line_gap": 120,
            "cta_top": 720, "cta_step": 236, "cta_max_width": 960,
            "rule_w": 64, "rule_h": 5,
            "label_gap": 38, "label_size": 24, "label_tracking": 5,
            "line1_gap": 92, "line1_size": 42,
            "line2_gap": 142, "line2_size": 26,
        },
    },
    # v1.9.0 (2026-12-09, Design): the END bookend for shorts, 9:16 and 1:1, in the
    # Metrics & Mayhem motion family (MM_Outro_Standard.md held frame): flat
    # dark-ground, one teal wash, the 80px teal grid at 12 per cent, left-aligned
    # eyebrow, "More signals soon." and the signal-line divider, then the four
    # locked section 19.7 CTA blocks. Generic and evergreen (PI-2026-07-30-03).
    "bookend_end": {
        # Podcast-lane lockup (design-tokens lockup.podcast_lane: bookend): the
        # ring mark resolved by name, then the METRICS & MAYHEM wordmark. No
        # endorsement (lockup.endorsement.bookend = null). 72px keeps the mark
        # over the 24px floor at a ~390pt phone render (72 x 0.36 = 26).
        "lockup": {"mark_px": 72, "gap": 30},
        # Ghost ring mark entering from the bottom right (Al, 2026-12-09). The
        # ring mark's own geometry (viewBox 24: rings r 10.5 and 6, centre r 2.4,
        # stroke 1) scaled up, ONE colour per marks.ring_mark.mono_rule (the
        # watermark case), in dark-motif: the token for ghost elements behind
        # type, or teal at the grid's own 12 per cent. Sits under the grid;
        # cx/cy are its centre as a fraction of W/H, d its outer diameter in px.
        # Two presets, both APPROVED by Al 2026-12-09 from the option sheet:
        #   c3 (DEFAULT): cut by the right edge, teal at 12 per cent
        #   a1:           deep in the bottom-right corner, dark-motif at 50 per cent
        "ghost_default": "c3",
        "ghost": {
            "c3": {"9x16": {"cx": 1.00, "cy": 0.70, "d": 1100, "colour": "teal", "opacity": 0.12},
                   "1x1": {"cx": 1.00, "cy": 0.62, "d": 760, "colour": "teal", "opacity": 0.12}},
            "a1": {"9x16": {"cx": 1.05, "cy": 1.00, "d": 1700, "colour": "dark-motif", "opacity": 0.5},
                   "1x1": {"cx": 1.06, "cy": 1.06, "d": 1200, "colour": "dark-motif", "opacity": 0.5}},
        },
        "grid": {"cell": 80, "alpha": 0.12},
        "wash": {"cx": 0.30, "cy": 0.32, "r": 1.0},
        "divider": {"h": 8},
        # The four locked blocks (section 19.7, v1.9.20 order). Generic copy: the
        # bookend names no episode, and the show is tech episodes and guest
        # conversations, so no block may assume either. Cadence ruled by Al
        # 2026-12-09: new every fortnight, tech and conversations. Voice Codex
        # check before ship.
        "blocks": [
            ["THE BOOK", "Metrics & Mayhem", "Free chapter at masteringobservability.com"],
            ["FULL EPISODE", "Hear it in full", "On Spotify & Apple"],
            ["NEXT EPISODE", "New every fortnight", "Tech and conversations"],
            ["FOLLOW THE SHOW", "Metrics & Mayhem", "Wherever you get your podcasts"],
        ],
        "9x16": {
            "w": 1080, "h": 1920, "x": 96, "max_w": 820,     # right edge clear of TikTok/Reels/Shorts buttons
            "eyebrow_y": 300, "eyebrow_size": 28, "eyebrow_tracking": 7,
            "head_top": 412, "head_size": 124, "head_lh": 1.02, "head_lines": [["More signals", "ink"], ["soon.", "mint"]],
            "divider_gap": 40, "divider_w": 380,
            "cta_gap": 92, "row_gap": 64, "cols": 1, "col_gap": 0,
            "label_size": 26, "label_tracking": 6,
            "line1_size": 50, "line1_gap": 46, "line2_size": 32, "line2_gap": 0,
            "safe": [220, 1600],   # clear of the top bar and the caption/handle zone
        },
        "1x1": {
            "w": 1080, "h": 1080, "x": 80, "max_w": 920,
            "eyebrow_y": 92, "eyebrow_size": 26, "eyebrow_tracking": 6,
            "head_top": 196, "head_size": 92, "head_lh": 1.0, "head_lines": [["More signals ", "ink"], ["soon.", "mint"]],
            "head_one_line": True,
            "divider_gap": 34, "divider_w": 360,
            "cta_gap": 56, "row_gap": 30, "cols": 1, "col_gap": 0,
            "label_size": 20, "label_tracking": 5,
            "line1_size": 38, "line1_gap": 34, "line2_size": 25, "line2_gap": 0,
            "safe": [80, 1000],
        },
    },
}


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
_ACTIVE = "dark"


def set_mode(m):
    """Switch the active palette. The dark surfaces keep the default;
    compose_signal sets light. Role names are identical in both maps, so no
    call site changes and no composer reads the wrong map by accident."""
    global _ACTIVE
    if m not in ("light", "dark"):
        raise ValueError("thumbnail_builder: mode must be light or dark, got %r" % m)
    _ACTIVE = m


def palette():
    return CONFIG["palette"] if _ACTIVE == "dark" else CONFIG["palette_light"]


def hx(name):
    p = palette()
    if name not in p:
        raise KeyError(
            "thumbnail_builder: no palette role %r in the %s map. Roles: %s"
            % (name, _ACTIVE, ", ".join(sorted(p)))
        )
    return T.rgb(p[name])


def font(role, size):
    path = os.path.join(FONT_DIR, CONFIG["fonts"][role])
    if not os.path.isfile(path):
        sys.exit("FATAL: brand font missing: %s (cache fonts in 06_Brand_Assets/fonts/)" % path)
    return ImageFont.truetype(path, size)


def tracked_width(fnt, text, tracking):
    w = 0
    for ch in text:
        w += fnt.getbbox(ch)[2] + tracking
    return max(0, w - tracking)


def draw_tracked(draw, xy, text, fnt, fill, tracking):
    """Draw text with manual letterspacing. Returns the end x."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += fnt.getbbox(ch)[2] + tracking
    return x - tracking


def draw_centered(draw, cx, y, text, fnt, fill):
    """Draw plain text horizontally centred on cx. Returns the bottom y."""
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def draw_centered_tracked(draw, cx, y, text, fnt, fill, tracking):
    """Draw letterspaced text horizontally centred on cx."""
    w = tracked_width(fnt, text, tracking)
    draw_tracked(draw, (cx - w / 2, y), text, fnt, fill, tracking)
    return y + fnt.size


def config_hash():
    return hashlib.sha1(json.dumps(CONFIG, sort_keys=True).encode()).hexdigest()[:12]


def make_canvas(w, h, wash_cx_frac):
    """Flat ground plus ONE radial teal wash, per v3.

    Was a three-stop diagonal gradient, a faint mint grid and a mint glow:
    three separate retired treatments on one canvas. v3 is a flat ground and a
    single wash, so the gradient stops, the grid and the glow are deleted
    rather than repointed.

    The wash opacity comes from structure.wash and is mode-dependent, 20 per
    cent on dark and 12 on light. A producer that hardcodes it is the same
    defect as one that hardcodes a hex."""
    ground = np.array(hx("navy_0"), dtype=float)
    teal = np.array(T.rgb(T.mode(_ACTIVE)["teal"]), dtype=float)
    yy, xx = np.mgrid[0:h, 0:w]
    img = np.zeros((h, w, 3), dtype=float) + ground
    cx, cy = w * wash_cx_frac, float(h)     # centred on the bottom edge
    r = h * 1.15
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    fall = np.clip(1 - d / r, 0, 1) ** 2 * T.wash(_ACTIVE)
    img = img * (1 - fall[..., None]) + teal * fall[..., None]
    return Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB")


def render_logo(px, opacity=1.0, on_dark=None):
    """The ring mark, resolved by NAME from the marks manifest.

    Was a logo resolved BY FILENAME from the brand folder root, the on-dark and
    on-light stems. Both of those files are the RETIRED eye mark and carry four
    non-v3 hexes, so every card this builder has produced embedded them. The
    old stems are deliberately not spelled out here: a future grep for them
    must not match the comment that documents their removal, which is how a
    cleaned estate still greps dirty. design-tokens.json is explicit that no producer
    resolves a logo by filename, because a search of the brand folder returns
    marks that predate the ring mark. T.ring_mark also applies the 40px
    crossover, so a small mark gets the small variant rather than hairlines
    that vanish at that size."""
    mode = _ACTIVE if on_dark is None else ("dark" if on_dark else "light")
    svg = T.ring_mark(mode, px)
    try:
        import cairosvg
        png = cairosvg.svg2png(url=svg, output_width=px, output_height=px)
        im = Image.open(io.BytesIO(png)).convert("RGBA")
    except (ImportError, OSError):
        # Windows production fallback: CairoSVG may be installed without its
        # native Cairo DLL. Use the cached raster beside the manifest SVG.
        raster = os.path.splitext(svg)[0] + ".png"
        if not os.path.isfile(raster):
            raise RuntimeError(
                "logo renderer unavailable and raster fallback missing: %s. "
                "Generate it from the manifest SVG; do not substitute another "
                "file." % raster)
        im = Image.open(raster).convert("RGBA").resize((px, px), Image.LANCZOS)
    if opacity < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * opacity))
        im.putalpha(a)
    return im


def wrap_words(text, wrap_chars):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if cur and len(cur + " " + wd) > wrap_chars:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    if cur:
        lines.append(cur)
    return lines


def title_lines(title, wrap_chars, upper=True):
    """upper=False preserves the author's case.

    This function has ALWAYS uppercased, unconditionally. That is right for the
    episode cards, whose headline is a shouted title, and wrong for The Signal,
    whose mockup sets the lead in sentence case as running prose. I previously
    told Al the uppercase came from his input string; it did not, it came from
    this line."""
    title = title.strip()
    if upper:
        title = title.upper()
    if "/" in title:
        return [seg.strip() for seg in title.split("/") if seg.strip()]
    return wrap_words(title, wrap_chars)


def headshot_slab(path, canvas_w, canvas_h, side, src_crop=None, tight=False):
    """Portrait slab per Codex 19.6: full bleed top/bottom/outer, graded,
    feathered on the inner edge only. Never crops the head: the source is
    scaled to cover and vertical overflow is biased toward the crown.

    ID-2026-07-03-03: when `tight` is set, an extra zoom (yt.tight_face.zoom,
    ~+16%) is applied on top of the cover scale for a tighter face crop, with a
    slightly higher crown bias (yt.tight_face.v_anchor). The text-side layout is
    pulled in to match by compose_youtube — this is a coordinated pass, never a
    standalone crop."""
    hcfg = CONFIG["headshot"]
    tcfg = CONFIG["yt"].get("tight_face", {}) if tight else {}
    im = Image.open(path).convert("RGB")
    if src_crop:
        l, t, r, b = src_crop
        W0, H0 = im.size
        im = im.crop((int(l * W0), int(t * H0), int(r * W0), int(b * H0)))
    slab_x = hcfg["slab_from_x"]
    slab_w = canvas_w - slab_x
    cw, ch = im.size
    scale = max(canvas_h / ch, slab_w / cw)
    if tight:
        scale *= tcfg.get("zoom", 1.16)           # tighter face crop (+~16%)
    im = im.resize((int(round(cw * scale)), int(round(ch * scale))), Image.LANCZOS)
    sw, sh = im.size
    ox = (sw - slab_w) // 2
    v_anchor = tcfg.get("v_anchor", hcfg["v_anchor"]) if tight else hcfg["v_anchor"]
    oy = int((sh - canvas_h) * v_anchor)
    im = im.crop((ox, oy, ox + slab_w, oy + canvas_h))
    # grade toward the navy slate
    im = ImageEnhance.Color(im).enhance(hcfg["saturation"])
    im = ImageEnhance.Brightness(im).enhance(hcfg["brightness"])
    tint = hcfg["navy_tint"]
    navy = Image.new("RGB", im.size, hx("navy_1"))
    im = Image.blend(im, navy, tint)
    # inner-edge feather
    fw = hcfg["feather_width"]
    alpha = np.ones((canvas_h, slab_w), dtype=float) * 255
    ramp = np.linspace(0, 255, fw)
    alpha[:, :fw] = ramp[None, :]
    layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    im = im.convert("RGBA")
    im.putalpha(Image.fromarray(alpha.astype(np.uint8), "L"))
    if side == "right":
        layer.paste(im, (slab_x, 0), im)
    else:
        im = Image.merge("RGBA", [c.transpose(Image.FLIP_LEFT_RIGHT) for c in im.split()])
        layer.paste(im, (0, 0), im)
    return layer


def draw_lockup_and_badge(draw, canvas, badge_text, badge_style, x_anchor, right_align, w):
    lk, bd, m = CONFIG["lockup"], CONFIG["badge"], CONFIG["margin"]
    mono_lk = font("mono", lk["size"])
    mono_bd = font("mono", bd["size"])
    mark = render_logo(lk["mark_px"])
    wordmark_w = tracked_width(mono_lk, lk["wordmark"], lk["tracking"])
    badge_w = tracked_width(mono_bd, badge_text, bd["tracking"]) + 2 * bd["pad_x"]
    badge_h = bd["size"] + 2 * bd["pad_y"]
    total = lk["mark_px"] + lk["gap_mark_to_text"] + wordmark_w + bd["gap_from_wordmark"] + badge_w
    x = (w - m - total) if right_align else m
    y_mark = lk["y"]
    canvas.paste(mark, (int(x), y_mark), mark)
    x += lk["mark_px"] + lk["gap_mark_to_text"]
    # Centre the visible glyphs on the lens mark, not the nominal font size.
    # Space Mono's top bearing otherwise leaves the wordmark five pixels low.
    mark_box = mark.getchannel("A").getbbox() or (0, 0, lk["mark_px"], lk["mark_px"])
    text_box = mono_lk.getbbox(lk["wordmark"])
    mark_cy = y_mark + (mark_box[1] + mark_box[3] - 1) / 2
    text_cy = (text_box[1] + text_box[3] - 1) / 2
    text_y = round(mark_cy - text_cy)
    draw_tracked(draw, (x, text_y), lk["wordmark"], mono_lk, hx(lk["colour"]), lk["tracking"])
    x += wordmark_w + bd["gap_from_wordmark"]
    by = y_mark + (lk["mark_px"] - badge_h) // 2
    if badge_style == "filled":
        draw.rounded_rectangle([x, by, x + badge_w, by + badge_h],
                               radius=bd["radius"], fill=hx(bd["fill"]))
        tcol = hx(bd["text_colour"])
    else:
        draw.rounded_rectangle([x, by, x + badge_w, by + badge_h],
                               radius=bd["radius"], outline=hx(bd["fill"]),
                               width=bd["outline_px"])
        tcol = hx(bd["fill"])
    draw_tracked(draw, (x + bd["pad_x"], by + bd["pad_y"] - 1), badge_text, mono_bd, tcol, bd["tracking"])


def draw_title_block(draw, title, subtitle, size_by_lines, max_width, x, w, right_align):
    tcfg, scfg = CONFIG["title"], CONFIG["subtitle"]
    lines = title_lines(title, tcfg["wrap_chars"])
    size = size_by_lines.get(len(lines), min(size_by_lines.values()))
    fnt = font("title", size)
    while size > 40 and any(tracked_width(fnt, ln, tcfg["tracking"]) > max_width for ln in lines):
        size -= 2
        fnt = font("title", size)
    asc, _ = fnt.getmetrics()
    pitch = int(size * tcfg["line_height"])
    y = tcfg["top"]
    for ln in lines:
        lx = x if not right_align else (w - CONFIG["margin"] - tracked_width(fnt, ln, tcfg["tracking"]))
        draw_tracked(draw, (lx, y - int(asc * 0.22)), ln, fnt, hx(tcfg["colour"]), tcfg["tracking"])
        y += pitch
    y_after = y - pitch + size  # bottom of last line, approx
    sub_f = font("subtitle", scfg["size"])
    sy = y_after + scfg["gap_below_title"]
    sx = x if not right_align else (w - CONFIG["margin"] - draw.textlength(subtitle, font=sub_f))
    draw.text((sx, sy), subtitle, font=sub_f, fill=hx(scfg["colour"]))
    return sy + scfg["size"]


def draw_pill(im, draw, quote, h, x, w, right_align, max_width=None, start_size=None):
    # ID-2026-07-03-03: max_width / start_size overrides let compose_youtube pull the
    # quote pill in for the coordinated tight-face crop, so the shrunk box clears the
    # enlarged portrait. Both default to the standard CONFIG["pill"] values.
    pcfg, fcfg = CONFIG["pill"], CONFIG["footer"]
    pill_max = max_width if max_width is not None else pcfg["max_width"]
    size = start_size if start_size is not None else pcfg["size"]
    fnt = font("pill", size)
    while (draw.textlength(quote, font=fnt) + 2 * pcfg["pad_x"] > pill_max
           and size > pcfg["min_size"]):
        size -= 1
        fnt = font("pill", size)
    tw = int(draw.textlength(quote, font=fnt))
    pw = tw + 2 * pcfg["pad_x"]
    bar_top = h - fcfg["bar_height"]
    y1 = bar_top - pcfg["bottom_gap"]
    y0 = y1 - pcfg["height"]
    px = x if not right_align else (w - CONFIG["margin"] - pw)
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([px, y0, px + pw, y1], fill=pcfg["fill_rgba"])
    im.alpha_composite(overlay)
    draw.rectangle([px, y0, px + pw, y1], outline=hx(pcfg["border"]), width=pcfg["border_px"])
    ty = y0 + (pcfg["height"] - size) // 2 - 2
    draw.text((px + pcfg["pad_x"], ty), quote, font=fnt, fill=hx(pcfg["colour"]))


def draw_footer(im, draw, ep_num, w, h, right_text=None, left_text=None):
    fcfg, m = CONFIG["footer"], CONFIG["margin"]
    bar_top = h - fcfg["bar_height"]
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([0, bar_top, w, h], fill=hx("bar") + (255,))
    ra = int(255 * fcfg["rule_opacity"])
    od.line([0, bar_top, w, bar_top], fill=hx("mint") + (ra,), width=1)
    im.alpha_composite(overlay)
    fnt = font("mono", fcfg["size"])
    text = (fcfg["text"] if left_text is None else left_text).format(n=ep_num)
    ty = bar_top + (fcfg["bar_height"] - fcfg["size"]) // 2 - 2
    x = m
    for seg in text.split("•"):
        x = draw_tracked(draw, (x, ty), seg, fnt, hx(fcfg["colour"]), fcfg["tracking"])
        if seg != text.split("•")[-1]:
            x = draw_tracked(draw, (x, ty), "•", fnt, hx(fcfg["bullet_colour"]), fcfg["tracking"])
    if right_text:
        rw = tracked_width(fnt, right_text, fcfg["tracking"])
        draw_tracked(draw, (w - m - rw, ty), right_text, fnt, hx(fcfg["colour"]), fcfg["tracking"])


# ---------------------------------------------------------------------
# Composers
# ---------------------------------------------------------------------
def compose_youtube(args, portrait_side):
    cfg = CONFIG["yt"]
    w, h = cfg["w"], cfg["h"]
    right_align = (portrait_side == "left")           # text block flips sides
    glow_cx = 0.74 if right_align else 0.26           # highlight behind the title (24.15)
    im = make_canvas(w, h, glow_cx).convert("RGBA")
    # ID-2026-07-03-03: coordinated tight-face crop. When enabled, the portrait
    # zooms in (~+16%) AND the title column + quote pill are pulled in together so
    # the enlarged face never collides with the text.
    tight = bool(getattr(args, "tight_face", False))
    tf = cfg.get("tight_face", {}) if tight else {}
    slab = headshot_slab(args.headshot, w, h, portrait_side,
                         src_crop=args.src_crop, tight=tight)
    im.alpha_composite(slab)
    draw = ImageDraw.Draw(im)
    draw_lockup_and_badge(draw, im, args.badge, args.badge_style,
                          CONFIG["margin"], right_align, w)
    title_max = tf.get("title_max_width", CONFIG["title"]["max_width"])
    draw_title_block(draw, args.title, args.subtitle,
                     CONFIG["title"]["size_by_lines"], title_max,
                     CONFIG["margin"], w, right_align)
    draw_pill(im, draw, args.quote, h, CONFIG["margin"], w, right_align,
              max_width=tf.get("pill_max_width"), start_size=tf.get("pill_size"))
    draw_footer(im, draw, args.episode, w, h)         # left only: bottom-right belongs to the duration stamp
    return im.convert("RGB")


def compose_og(args):
    """1200x630 OG / newsletter card, no portrait. OG Composition Standard
    (GR-2026-07-11, layout B). Two columns share one optical axis: the title
    (left, white hero) and the Hard Stop (right, mint, centred) are BOTH
    vertically centred on the content band's midpoint; a mint divider anchors
    them. See CONFIG["og"] + Design_Standards/OG_Card_Standard.md."""
    ocfg = CONFIG["og"]
    w, h = ocfg["w"], ocfg["h"]
    m = CONFIG["margin"]
    im = make_canvas(w, h, 0.85).convert("RGBA")
    draw = ImageDraw.Draw(im)
    draw_lockup_and_badge(draw, im, args.badge, args.badge_style, m, False, w)

    band = ocfg["band"]
    band_center = (band["top"] + band["bottom"]) // 2

    # -- LEFT column: episode title, vertically centred in the band --
    tcfg, scfg, al = CONFIG["title"], CONFIG["subtitle"], ocfg["accent_line"]
    lines = title_lines(args.title, tcfg["wrap_chars"])
    nominal_size = ocfg["size_by_lines"].get(
        len(lines), min(ocfg["size_by_lines"].values()))
    size = nominal_size
    fnt = font("title", size)
    while size > 40 and any(tracked_width(fnt, ln, tcfg["tracking"]) > ocfg["title_max_width"]
                            for ln in lines):
        size -= 2
        fnt = font("title", size)
    asc, _ = fnt.getmetrics()
    pitch = int(size * tcfg["line_height"])
    accent_gap = al["gap"]
    # Preserve the approved vertical register when a wide title has to step down
    # to clear the divider. Without this compensation, a two-line width fit gains
    # blank air above and below even though its horizontal fit is correct. Split
    # the lost title height between line rhythm and the accent gap so the block
    # keeps the nominal Episode 24 height without stretching any glyphs.
    nominal_pitch = int(nominal_size * tcfg["line_height"])
    nominal_title_h = nominal_pitch * (len(lines) - 1) + nominal_size
    fitted_title_h = pitch * (len(lines) - 1) + size
    height_deficit = max(0, nominal_title_h - fitted_title_h)
    if height_deficit and len(lines) > 1:
        pitch_slots = len(lines) - 1
        pitch_boost = round((height_deficit / 2) / pitch_slots)
        pitch += pitch_boost
        accent_gap += height_deficit - pitch_boost * pitch_slots
    elif height_deficit:
        accent_gap += height_deficit
    has_sub = bool(getattr(args, "subtitle", "") or "")
    block_h = pitch * (len(lines) - 1) + size + accent_gap + al["height"]
    if has_sub:
        block_h += scfg["gap_below_title"] + scfg["size"]
    y = band_center - block_h // 2
    left_top_y = y
    for ln in lines:
        draw_tracked(draw, (m, y - int(asc * 0.22)), ln, fnt, hx(tcfg["colour"]), tcfg["tracking"])
        y += pitch
    y = y - pitch + size                         # bottom of last title line
    y += accent_gap
    draw.rectangle([m, y, m + al["width"], y + al["height"]], fill=hx("mint"))
    y += al["height"]
    if has_sub:
        draw.text((m, y + scfg["gap_below_title"]), args.subtitle,
                  font=font("subtitle", scfg["size"]), fill=hx(scfg["colour"]))

    # -- DIVIDER: the anchor between the two columns --
    dv = ocfg["divider"]
    dov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(dov).line([dv["x"], dv["top"], dv["x"], dv["bottom"]],
                             fill=hx(dv["colour"]) + (int(255 * dv["opacity"]),),
                             width=dv["width"])
    im.alpha_composite(dov)
    draw = ImageDraw.Draw(im)

    # -- RIGHT column: Hard Stop, centred in its column + on the band axis --
    q = ocfg["quote_block"]
    cx = q["cx"]
    mono, qf = font("mono", q["label_size"]), font("pill", q["size"])
    qlines = wrap_words(args.quote, q["wrap_chars"])   # sentence case, as written
    short_quote = len(qlines) <= q["short_max_lines"]
    gap_label_to_rule = (q["short_gap_label_to_rule"] if short_quote
                         else q["gap_label_to_rule"])
    gap_rule_to_quote = (q["short_gap_rule_to_quote"] if short_quote
                         else q["gap_rule_to_quote"])
    lh = int(q["size"] * q["line_height"])
    total_h = (q["label_size"] + gap_label_to_rule + q["rule_h"]
               + gap_rule_to_quote + lh * (len(qlines) - 1) + q["size"])
    centred_qy = band_center - total_h // 2
    qy = min(centred_qy, left_top_y + q["max_top_below_title"])
    draw_centered_tracked(draw, cx, qy, q["label"], mono,
                          hx(q["label_colour"]), q["label_tracking"])
    qy += q["label_size"] + gap_label_to_rule
    draw.rectangle([cx - q["rule_w"] // 2, qy, cx + q["rule_w"] // 2, qy + q["rule_h"]],
                   fill=hx(q["label_colour"]))
    qy += q["rule_h"] + gap_rule_to_quote
    for ln in qlines:
        lw = draw.textlength(ln, font=qf)
        draw.text((cx - lw / 2, qy), ln, font=qf, fill=hx(q["colour"]))
        qy += lh

    wm = ocfg["watermark"]
    logo = render_logo(wm["px"], opacity=wm["opacity"])
    im.paste(logo, (w - wm["inset"] - wm["px"],
                    h - CONFIG["footer"]["bar_height"] - wm["inset"] // 2 - wm["px"]), logo)
    draw_footer(im, draw, args.episode, w, h,
                right_text=ocfg["footer_right"], left_text=ocfg["footer_left"])
    return im.convert("RGB")


def assert_signal_hierarchy():
    """The nameplate is the hero of the masthead card.

    Ratified on the MO Design System page: nameplate 92, headline 52 at two
    lines. The inverse shipped once, because the type scale was inherited from
    the dark episode card and never re-read when the surface became light.
    A gate that only checks colour cannot catch that, so this checks SIZE."""
    sc = CONFIG["signal"]
    plate = sc["nameplate_size"]
    biggest_headline = max(sc["size_by_lines"].values())
    if plate <= biggest_headline:
        raise AssertionError(
            "compose_signal: nameplate is %dpx but the largest headline step is "
            "%dpx. The masthead must be the largest type on its own card; this "
            "is the inversion that shipped on 2026-09-18." % (plate, biggest_headline))
    order = [("nameplate", plate), ("headline", biggest_headline),
             ("descriptor", sc["descriptor_size"]), ("issue", sc["issue_size"]),
             ("kicker", sc["kicker_size"])]
    for (an, a), (bn, b) in zip(order, order[1:]):
        if a <= b:
            raise AssertionError(
                "compose_signal: type scale out of order - %s (%dpx) must be "
                "larger than %s (%dpx)." % (an, a, bn, b))
    if min(sc["size_by_lines"].values()) < sc["headline_min_size"]:
        raise AssertionError(
            "compose_signal: a headline step is below headline_min_size, so the "
            "width-protection loop can never run for it.")
    return True


def compose_signal(args):
    """1200x630 The Signal newsletter masthead card, no portrait (The Signal Card
    Standard, 2026-08-21). House lockup = MASTERING OBSERVABILITY (the master brand,
    not Metrics & Mayhem); THE SIGNAL masthead + "The weekly observability newsletter"
    descriptor; issue number + date; the week's lead headline as the hero. --title is
    the lead headline, --episode is the issue number (continuing counter, never 01),
    --date is the display date. See CONFIG["signal"] + Design_Standards/The_Signal_Card_Standard.md."""
    # LIGHT, and light only (Al, 2026-09-18). The Signal is writing, so it
    # takes the website palette: the card and the page it opens are one
    # surface. The dark masthead that shipped issues 101 to 105 is RETIRED,
    # not a variant. variant_for refuses dark on this surface, so asking for
    # it raises rather than quietly rendering the old card.
    mode = T.variant_for("the_signal")      # returns light, or raises
    if mode != "light":
        raise AssertionError(
            "compose_signal: the_signal resolved to %r. This composer is light "
            "only; a dark masthead is retired, not a variant." % mode)
    set_mode(mode)

    # The issue number, validated through the token gate. It enforces the 101
    # anchor and the never-01 rule, and it is the SAME call the OG-card
    # eyebrow uses, so the masthead and the eyebrow cannot drift apart.
    eyebrow = T.eyebrow_for("the_signal", args.episode)
    if "ISSUE" not in eyebrow:
        raise AssertionError(
            "thumbnail_builder: the newsletter eyebrow is %r but this masthead "
            "renders ISSUE NNN. Al ruled one vocabulary on 2026-09-18; the "
            "token template and this composer have diverged." % eyebrow)
    issue_n = int(str(args.episode).strip())
    assert_signal_hierarchy()

    sc = CONFIG["signal"]
    w, h, m = sc["w"], sc["h"], sc["margin"]
    lk = CONFIG["lockup"]   # CONFIG["footer"] is the episode band; this card has none
    # Resolved, not read from CONFIG. A literal wordmark in a config block is a
    # literal that can be edited; lockup_for raises for a surface in neither
    # lane, so the house lockup is proved rather than trusted.
    house = T.lockup_for("the_signal")
    im = make_canvas(w, h, 0.18).convert("RGBA")
    draw = ImageDraw.Draw(im)

    # -- house lockup: ring mark + MASTERING OBSERVABILITY (master brand) --
    # Signal-local geometry, not CONFIG["lockup"]: that block is the episode
    # cards' (y 30, mark 38px) and 38px sits BELOW the ring mark's 40px
    # crossover, so the episode lockup takes the small single-ring variant.
    # The mockup places this card's mark at y 64 at 40px - ON the crossover -
    # so it takes the full concentric rings. One configured pixel was the
    # difference between the two variants.
    mark = render_logo(sc["lockup_mark_px"])
    im.paste(mark, (m, sc["lockup_y"]), mark)
    mono_lk = font("mono", sc["lockup_text_size"])
    mark_box = mark.getchannel("A").getbbox() or (0, 0, sc["lockup_mark_px"], sc["lockup_mark_px"])
    tb = mono_lk.getbbox(house)
    text_y = round((sc["lockup_y"] + (mark_box[1] + mark_box[3] - 1) / 2) - (tb[1] + tb[3] - 1) / 2)
    # soft, not accent: on light the wordmark is furniture, and teal here would
    # compete with the nameplate for the eye.
    draw_tracked(draw, (m + sc["lockup_mark_px"] + sc["lockup_gap"], text_y),
                 house, mono_lk, hx("grey"), lk["tracking"])

    # -- masthead nameplate: THE SIGNAL, with the issue line set on its baseline --
    np_y = sc["nameplate_y"]
    plate_f = font("title", sc["nameplate_size"])
    # ink, not accent. On dark the nameplate was mint because mint was the only
    # bright value; on light the nameplate is the loudest thing on the card and
    # takes ink, with teal kept for the rule.
    draw_tracked(draw, (m, np_y), sc["masthead"], plate_f,
                 hx("ink"), sc["nameplate_tracking"])
    plate_w = tracked_width(plate_f, sc["masthead"], sc["nameplate_tracking"])
    plate_bottom = np_y + sc["nameplate_size"]

    # The issue line sits 28px after the nameplate, sharing its BASELINE - not
    # pushed to the right margin, and not centred on the nameplate's box. Those
    # were the dark episode card's rules and they are what made this read as a
    # different object from the mockup. Baseline alignment needs real font
    # metrics, because a 92px face and a 22px face have different ascents.
    # The one lighter-weight element on the card: mono Regular, per ink-coverage
    # measurement (issue 0.174 regular vs 0.260 bold against mockup 0.159).
    issue_f = font("mono_light", sc["issue_size"])
    # Single spaces around the middot, matching the mockup; the double-spaced
    # version measured 22px wider than the DOM text at the same tracking.
    issue_txt = "ISSUE %d · %s" % (issue_n, (args.date or "").upper())
    iw = tracked_width(issue_f, issue_txt, sc["issue_tracking"])
    baseline = np_y + plate_f.getmetrics()[0]
    iy = baseline - issue_f.getmetrics()[0]
    gap = sc["issue_gap"]
    if m + plate_w + gap + iw > w - m:
        gap = sc["issue_gap_min"]
    ix = m + plate_w + gap
    if ix + iw > w - m:
        # Last resort rather than a silent overrun: a long date cannot run off
        # the card, but falling back IS a layout divergence and says so.
        ix = w - m - iw
        print("  WARN: issue line too wide to sit beside the nameplate; "
              "right-aligned instead (date %r)" % (args.date or ""))
    draw_tracked(draw, (ix, iy), issue_txt, issue_f, hx("teal_mid"), sc["issue_tracking"])

    # -- descriptor: says exactly what this is (never the podcast) --
    draw.text((m, sc["descriptor_y"]), sc["descriptor"],
              font=font("subtitle", sc["descriptor_size"]), fill=hx("grey"))

    # -- the masthead rule: 150px of solid teal, not a full-width wash --
    # One teal mark on the card. It was previously a 1080px line at 35 per cent
    # AND a second teal tick under the headline, so the card carried two
    # competing accents where the mockup has one.
    draw.rectangle([m, sc["rule_y"], m + sc["rule_len"], sc["rule_y"] + sc["rule_width"] - 1],
                   fill=hx("mint"))

    # -- kicker --
    kick_y = sc["kicker_y"]
    draw_tracked(draw, (m, kick_y), sc["kicker"], font("mono", sc["kicker_size"]),
                 hx("teal_mid"), sc["kicker_tracking"])

    # -- hero headline (white), sized by line count --
    lines = title_lines(args.title, sc["wrap_chars"], upper=sc["headline_upper"])
    size = sc["size_by_lines"].get(len(lines), min(sc["size_by_lines"].values()))
    fnt = font("title", size)
    tr = sc["headline_tracking"]
    # The floor was hardcoded at 44, which sat ABOVE three of the four new
    # headline steps - so the width-protection loop could never run and a long
    # headline would have overflowed the measure instead of shrinking.
    while size > sc["headline_min_size"] and any(
            tracked_width(fnt, ln, tr) > sc["headline_max_width"] for ln in lines):
        size -= 2
        fnt = font("title", size)
    asc, _ = fnt.getmetrics()
    pitch = int(size * sc["headline_line_height"])
    y = sc["headline_y"]
    for ln in lines:
        draw_tracked(draw, (m, y - int(asc * 0.22)), ln, fnt, hx("ink"), tr)
        y += pitch
    headline_bottom = y - pitch + size

    # -- footer: a hairline rule and one line of mono, per the mockup --
    # Was a filled tint band across the full width, plus a ring watermark, plus
    # "THE SIGNAL / ALLAN MANN" - none of which the mockup has. The band gave the
    # card a heavy foot that read as an episode asset rather than a masthead.
    ff = font("mono", sc["footer_size"])
    fy = sc["footer_text_y"]
    frule_y = sc["footer_rule_y"]
    if headline_bottom > frule_y - 8:
        raise AssertionError(
            "compose_signal: headline bottom %d collides with the footer rule at "
            "%d. %d lines at %dpx do not fit; shorten the title or add a step to "
            "size_by_lines." % (headline_bottom, frule_y, len(lines), size))
    draw.line([m, frule_y, w - m, frule_y], fill=hx("border"), width=1)
    draw_tracked(draw, (m, fy), sc["footer_text"], ff, hx("grey"), sc["footer_tracking"])
    out = im.convert("RGB")
    set_mode("dark")            # restore: this is the only light surface here
    return out


def default_art_title(title, max_chars):
    """Derive the short art title when --art-title is not given: the full
    title (slashes and trailing stop removed) if it fits, else the first
    explicit line segment."""
    flat = " ".join(seg.strip() for seg in title.split("/")).rstrip(".").strip()
    if len(flat) <= max_chars:
        return flat
    return title.split("/")[0].rstrip(".").strip()


def compose_art(args):
    """Square Spotify episode art, "giant numeral" concept (codex v1.9.17):
    full-bleed duotone portrait, top wordmark strip, title lower-left, the
    episode number as a large mint numeral bottom-right. The numeral is the
    list-scan differentiator; there is no badge pill on this surface."""
    from PIL import ImageOps
    acfg = CONFIG["art"]
    S = acfg["size"]
    im = make_canvas(S, S, 0.5).convert("RGB")
    # duotone portrait, cover full width, top anchored
    p = Image.open(args.headshot).convert("RGB")
    if args.src_crop:
        l, t, r, b = args.src_crop
        W0, H0 = p.size
        p = p.crop((int(l * W0), int(t * H0), int(r * W0), int(b * H0)))
    duo = acfg["duotone"]
    p = ImageOps.colorize(ImageOps.grayscale(p), black=duo["black"], mid=duo["mid"], white=duo["white"])
    cw, ch = p.size
    sc = max(S / cw, S * acfg["portrait_min_h_frac"] / ch)
    p = p.resize((int(cw * sc), int(ch * sc)), Image.LANCZOS)
    sw, sh = p.size
    p = p.crop(((sw - S) // 2, 0, (sw - S) // 2 + S, min(sh, S)))
    im.paste(p, (0, 0))
    # bottom gradient into navy
    grad = Image.new("L", (1, S))
    f0, span = acfg["fade_from"], acfg["fade_span"]
    for yy in range(S):
        v = 0 if yy < S * f0 else int(255 * min(1.0, (yy - S * f0) / (S * span)))
        grad.putpixel((0, yy), v)
    im = Image.composite(Image.new("RGB", (S, S), hx("navy_0")), im, grad.resize((S, S)))
    d = ImageDraw.Draw(im)
    # top wordmark strip
    d.rectangle([0, 0, S, acfg["strip_h"]], fill=acfg["strip_fill"])
    mono = font("mono", acfg["strip_font"])
    wm = CONFIG["lockup"]["wordmark"]
    ww = tracked_width(mono, wm, acfg["strip_tracking"])
    tb_y = (acfg["strip_h"] - acfg["strip_font"]) // 2
    draw_tracked(d, ((S - ww) // 2, tb_y), wm, mono, hx("mint"), acfg["strip_tracking"])
    # giant numeral, bottom-right, behind the title
    im = im.convert("RGBA")
    nf = font("title", acfg["numeral_size"])
    num = str(args.episode)
    nw = tracked_width(nf, num, acfg["numeral_tracking"])
    nasc, _ = nf.getmetrics()
    numeral_left = S - acfg["numeral_margin_x"] - nw   # ID-2026-07-03-03: left edge of the numeral glyph box
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    nd = ImageDraw.Draw(layer)
    draw_tracked(nd, (numeral_left, S - acfg["numeral_margin_y"] - nasc),
                 num, nf, hx("mint") + (acfg["numeral_opacity"],), acfg["numeral_tracking"])
    im.alpha_composite(layer)
    d = ImageDraw.Draw(im)
    # title lower-left, above the numeral layer
    lines = wrap_words(args.art_title.upper(), 8) if len(args.art_title) > 9 else [args.art_title.upper()]
    size = acfg["title_size"]
    fnt = font("title", size)
    # ID-2026-07-03-03: cap the title's longest line so its right edge stays clear
    # of the numeral by numeral_title_clearance px, then step the font down until it
    # fits that reserved column. This is a real clearance (holds at the 64px QA size),
    # not a nudge — it fixes the 2-digit-numeral collision (Ep 22 "SIX-WEEK" overran
    # the "22"). Falls back to the frac cap when the numeral is narrow (1-digit eps).
    clearance = acfg.get("numeral_title_clearance", 0)
    frac_max = int(S * acfg["title_max_width_frac"])
    max_w = min(frac_max, numeral_left - clearance - acfg["title_x"])
    if max_w < acfg["title_x"]:      # pathological guard: never go below a sane floor
        max_w = frac_max
    while size > acfg["title_min_size"] and any(tracked_width(fnt, ln, -2) > max_w for ln in lines):
        size -= 10
        fnt = font("title", size)
    pitch = int(size * acfg["title_line_height"])
    asc, _ = fnt.getmetrics()
    y = acfg["title_last_baseline"] - asc - pitch * (len(lines) - 1)
    for ln in lines:
        draw_tracked(d, (acfg["title_x"], y), ln, fnt, hx("ink"), -2)
        y += pitch
    return im.convert("RGB")


def bookend_base(mark_opacity):
    """Shared vertical canvas (section 19.7): navy gradient + grid + glow,
    centred wordmark top, lens mark beneath it, brand footer bottom. Returns
    the RGBA image, its draw, dimensions, and the horizontal centre."""
    bc = CONFIG["bookend"]
    W, H = bc["w"], bc["h"]
    im = make_canvas(W, H, 0.5).convert("RGBA")
    mark = render_logo(bc["mark_px"], opacity=mark_opacity)
    im.paste(mark, ((W - bc["mark_px"]) // 2, bc["mark_y"]), mark)
    draw = ImageDraw.Draw(im)
    cx = W / 2.0
    wf = font("mono", bc["wordmark_size"])
    draw_centered_tracked(draw, cx, bc["wordmark_y"], CONFIG["lockup"]["wordmark"],
                          wf, hx("mint"), bc["wordmark_tracking"])
    ff = font("mono", bc["footer_size"])
    draw_centered_tracked(draw, cx, bc["footer_y"], bc["footer_text"],
                          ff, hx("teal_mid"), bc["footer_tracking"])
    return im, draw, W, H, cx


def compose_clip_intro(args):
    """Vertical intro bookend (1.0s pre-roll, section 19.7): wordmark, format
    badge, episode title, subtitle, episode marker. No CTA: the viewer has not
    earned the right to be sold to yet."""
    bc, ic = CONFIG["bookend"], CONFIG["bookend"]["intro"]
    im, draw, W, H, cx = bookend_base(bc["mark_opacity_intro"])
    # format badge, centred (filled for Signal Drop, outlined for Deep Dive)
    bf = font("mono", ic["badge_size"])
    bw = tracked_width(bf, args.badge, ic["badge_tracking"]) + 2 * ic["badge_pad_x"]
    bh = ic["badge_size"] + 2 * ic["badge_pad_y"]
    bx0, by0 = cx - bw / 2, ic["badge_y"]
    if args.badge_style == "filled":
        draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh],
                               radius=ic["badge_radius"], fill=hx("mint"))
        tcol = hx("navy_0")
    else:
        draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh],
                               radius=ic["badge_radius"], outline=hx("mint"),
                               width=CONFIG["badge"]["outline_px"])
        tcol = hx("mint")
    draw_centered_tracked(draw, cx, by0 + ic["badge_pad_y"] - 1, args.badge,
                          bf, tcol, ic["badge_tracking"])
    # episode title, centred display, multi-line ("/" forces breaks)
    lines = title_lines(args.title, ic["wrap_chars"])
    size = ic["size_by_lines"].get(len(lines), min(ic["size_by_lines"].values()))
    fnt = font("title", size)
    while size > 56 and any(tracked_width(fnt, ln, ic["tracking"]) > ic["title_max_width"] for ln in lines):
        size -= 4
        fnt = font("title", size)
    pitch = int(size * ic["line_height"])
    y = ic["title_top"]
    for ln in lines:
        draw_centered_tracked(draw, cx, y, ln, fnt, hx("ink"), ic["tracking"])
        y += pitch
    # subtitle (grey) then episode marker (mono, mid teal)
    sy = y - pitch + size + ic["subtitle_gap"]
    draw_centered(draw, cx, sy, args.subtitle, font("subtitle", ic["subtitle_size"]), hx("grey"))
    my = sy + ic["subtitle_size"] + ic["marker_gap"]
    draw_centered_tracked(draw, cx, my, args.marker, font("mono", ic["marker_size"]),
                          hx("teal_mid"), ic["marker_tracking"])
    return im.convert("RGB")


def outro_cta_blocks(args):
    """The four locked outro CTA blocks (section 19.7, v1.9.20 order):
    THE BOOK / free chapter, FULL EPISODE, NEXT EPISODE teaser, FOLLOW THE
    SHOW. Each is (label, line1, line2). The book block is mandatory."""
    n = args.episode
    if args.next_title:
        nxt = (args.next_title, "Signal Drop %d, this Friday" % (n + 1))
    else:
        nxt = ("New Signal Drop every Friday", "")
    return [
        ("THE BOOK", BOOK_TITLE, BOOK_FREE_CHAPTER),
        ("FULL EPISODE", "Signal Drop %d" % n, "on Spotify & Apple"),
        ("NEXT EPISODE", nxt[0], nxt[1]),
        ("FOLLOW THE SHOW", "Metrics & Mayhem", "Wherever you get your podcasts"),
    ]


def compose_clip_outro(args):
    """Vertical outro bookend (1.5s post-roll, section 19.7): "More signals
    soon." echoing the locked audio outro, then the four locked CTA blocks."""
    bc, oc = CONFIG["bookend"], CONFIG["bookend"]["outro"]
    im, draw, W, H, cx = bookend_base(bc["mark_opacity_outro"])
    hf = font("title", oc["head_size"])
    draw_centered(draw, cx, oc["head_top"], "More signals", hf, hx("ink"))
    draw_centered(draw, cx, oc["head_top"] + oc["head_line_gap"], "soon.", hf, hx("mint"))
    y = oc["cta_top"]
    for label, line1, line2 in outro_cta_blocks(args):
        draw.rectangle([cx - oc["rule_w"] / 2, y, cx + oc["rule_w"] / 2, y + oc["rule_h"]],
                       fill=hx("mint"))
        draw_centered_tracked(draw, cx, y + oc["label_gap"], label,
                              font("mono", oc["label_size"]), hx("mint"), oc["label_tracking"])
        s1 = oc["line1_size"]
        l1f = font("pill", s1)
        while s1 > 26 and draw.textlength(line1, font=l1f) > oc["cta_max_width"]:
            s1 -= 2
            l1f = font("pill", s1)
        draw_centered(draw, cx, y + oc["line1_gap"], line1, l1f, hx("ink"))
        if line2:
            draw_centered(draw, cx, y + oc["line2_gap"], line2,
                          font("subtitle", oc["line2_size"]), hx("grey"))
        y += oc["cta_step"]
    return im.convert("RGB")


def _ghost_ring(img, W, H, g):
    """Draws the ring mark in dark-motif straight onto the float canvas, before
    the grid, antialiased by distance so the strokes hold at any scale."""
    # colour: dark-motif solid (default) or teal at a low alpha, the grid's own
    # treatment; "opacity" scales either
    if g.get("colour", "dark-motif") == "teal":
        motif = np.array(T.rgb(T.mode("dark")["teal"]), dtype=float)
    else:
        motif = np.array(T.rgb(T.mode("dark")["dark-motif"]), dtype=float)
    k = g["d"] / 21.0                       # outer ring r 10.5 in a 24 box
    cx, cy = W * g["cx"], H * g["cy"]
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    half = 0.5 * k                          # stroke 1 in the 24 box
    a = np.zeros((H, W))
    for ring in (10.5, 6.0):
        a = np.maximum(a, np.clip(half - np.abs(r - ring * k) + 0.5, 0, 1))
    a = np.maximum(a, np.clip(2.4 * k - r + 0.5, 0, 1)) * g.get("opacity", 1.0)
    return img * (1 - a[..., None]) + motif * a[..., None]


def _mm_family_canvas(W, H, wash, grid, ghost=None):
    """The Metrics & Mayhem motion-family ground (bumper and outro): flat
    dark-ground, ONE radial teal wash at structure.wash.dark, and the 80px teal
    grid at 12 per cent, as MM_Outro_Standard.md's held frame draws them."""
    ground = np.array(hx("navy_0"), dtype=float)
    teal = np.array(T.rgb(T.mode("dark")["teal"]), dtype=float)
    yy, xx = np.mgrid[0:H, 0:W]
    img = np.zeros((H, W, 3), dtype=float) + ground
    d = np.sqrt((xx - W * wash["cx"]) ** 2 + (yy - H * wash["cy"]) ** 2)
    fall = np.clip(1 - d / (max(W, H) * wash["r"]), 0, 1) ** 2 * T.wash("dark")
    img = img * (1 - fall[..., None]) + teal * fall[..., None]
    if ghost:
        img = _ghost_ring(img, W, H, ghost)
    c, a = grid["cell"], grid["alpha"]
    for gx in range(c, W, c):
        img[:, gx, :] = img[:, gx, :] * (1 - a) + teal * a
    for gy in range(c, H, c):
        img[gy, :, :] = img[gy, :, :] * (1 - a) + teal * a
    return Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB")


def _fit(draw, text, role, size, max_w, floor):
    f = font(role, size)
    while size > floor and draw.textlength(text, font=f) > max_w:
        size -= 2
        f = font(role, size)
    if draw.textlength(text, font=f) > max_w:
        sys.exit("FATAL: end bookend: %r does not fit %dpx at the %dpx floor" % (text, max_w, floor))
    return f


def _wrap_px(draw, text, fnt, max_w):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if draw.textlength(t, font=fnt) > max_w and line:
            out.append(line)
            line = w
        else:
            line = t
    if line:
        out.append(line)
    return out


def compose_end_bookend(fmt, blocks=None, ghost=None):
    """Lays out once to measure, then centres the content block vertically in
    the format's safe band, so neither format is top-heavy."""
    c = CONFIG["bookend_end"][fmt]
    ghost = ghost or CONFIG["bookend_end"]["ghost_default"]
    _, top, low = _compose_end(fmt, blocks, 0, ghost)
    lo, hi = c["safe"]
    shift = int(((lo + hi) - (top + low)) / 2)
    im, _, _ = _compose_end(fmt, blocks, shift, ghost)
    return im


def _compose_end(fmt, blocks, shift, ghost):
    """END bookend for shorts (section 19.7, 1.5s post-roll), v1.9.0: 9:16 or
    1:1, the Metrics & Mayhem family. Left-aligned like every house surface but
    YouTube channel art. Returns an RGB image."""
    ec = CONFIG["bookend_end"]
    c = ec[fmt]
    W, H, X, MW = c["w"], c["h"], c["x"], c["max_w"]
    im = _mm_family_canvas(W, H, ec["wash"], ec["grid"], ec["ghost"][ghost][fmt])
    draw = ImageDraw.Draw(im)
    c = dict(c, eyebrow_y=c["eyebrow_y"] + shift, head_top=c["head_top"] + shift)
    # the lockup: ring mark, then the wordmark centred on the mark's visible
    # glyph box (the draw_lockup_and_badge method, so the two never drift)
    lk = ec["lockup"]
    mark = render_logo(lk["mark_px"], on_dark=True)
    im.paste(mark, (X, c["eyebrow_y"]), mark)
    wm = CONFIG["lockup"]["wordmark"]
    wf = font("mono", c["eyebrow_size"])
    mb = mark.getchannel("A").getbbox() or (0, 0, lk["mark_px"], lk["mark_px"])
    tb = wf.getbbox(wm)
    ty = round(c["eyebrow_y"] + (mb[1] + mb[3] - 1) / 2 - (tb[1] + tb[3] - 1) / 2)
    draw_tracked(draw, (X + lk["mark_px"] + lk["gap"], ty), wm, wf, hx("mint"), c["eyebrow_tracking"])
    # headline: the locked audio close, "More signals soon." (section 19.5), "soon." in the accent
    hf = font("title", c["head_size"])
    if c.get("head_one_line"):
        full = "".join(t for t, _ in c["head_lines"])
        hf = _fit(draw, full, "title", c["head_size"], MW, 56)
        x = X
        for t, col in c["head_lines"]:
            draw.text((x, c["head_top"]), t, font=hf, fill=hx(col))
            x += draw.textlength(t, font=hf)
        bottom = c["head_top"] + hf.size
    else:
        size = min(_fit(draw, t, "title", c["head_size"], MW, 64).size for t, _ in c["head_lines"])
        hf = font("title", size)
        y = c["head_top"]
        for t, col in c["head_lines"]:
            draw.text((X, y), t, font=hf, fill=hx(col))
            y += int(size * c["head_lh"])
        bottom = y - int(size * c["head_lh"]) + size
    # the signal line, settled into the divider (the outro's end state)
    dy = bottom + c["divider_gap"]
    draw.rounded_rectangle([X, dy, X + c["divider_w"], dy + ec["divider"]["h"]],
                           radius=ec["divider"]["h"] // 2, fill=hx("mint"))
    # the four CTA blocks
    blocks = blocks or ec["blocks"]
    cols = c["cols"]
    col_w = (MW - c["col_gap"] * (cols - 1)) // cols
    y0 = dy + ec["divider"]["h"] + c["cta_gap"]
    # titles keep one size and wrap rather than shrink; rows take the height of
    # their tallest block, so a wrapped title never collides with the row below
    f1 = font("title", c["line1_size"])
    f2 = font("subtitle", c["line2_size"])
    l1h, l2h = int(c["line1_size"] * 1.12), int(c["line2_size"] * 1.3)
    laid = []
    for label, l1, l2 in blocks:
        t1 = _wrap_px(draw, l1, f1, col_w)
        t2 = _wrap_px(draw, l2, f2, col_w) if l2 else []
        h = c["line1_gap"] + len(t1) * l1h + (12 + len(t2) * l2h if t2 else 0)
        laid.append((label, t1, t2, h))
    y = y0
    lowest = y0
    for r in range(0, len(laid), cols):
        row = laid[r:r + cols]
        for k, (label, t1, t2, h) in enumerate(row):
            cx = X + k * (col_w + c["col_gap"])
            draw_tracked(draw, (cx, y), label, font("mono", c["label_size"]), hx("mint"), c["label_tracking"])
            ly = y + c["line1_gap"]
            for ln in t1:
                draw.text((cx, ly), ln, font=f1, fill=hx("ink"))
                ly += l1h
            ly += 12
            for ln in t2:
                draw.text((cx, ly - 6), ln, font=f2, fill=CONFIG_BODY())
                ly += l2h
        rh = max(b[3] for b in laid)   # one pitch for every row: an even rhythm even when a block has no detail line
        lowest = y + max(b[3] for b in row)
        y += rh + c["row_gap"]
    if shift and (lowest > c["safe"][1] or c["eyebrow_y"] < c["safe"][0]):
        sys.exit("FATAL: end bookend %s runs outside the safe band %s" % (fmt, c["safe"]))
    return im, c["eyebrow_y"], int(lowest)


def CONFIG_BODY():
    """on-dark-body for CTA detail lines: grey (on-dark-soft) is too dim at phone size."""
    return T.rgb(T.mode("dark")["on-dark-body"])


def end_bookend_qa(sq, vt, out_path):
    """The two end bookends at preview width and at feed-scroll size."""
    pad, lab = 16, 26
    fnt = font("mono", 14)
    a, b = sq.resize((360, 360), Image.LANCZOS), vt.resize((360, 640), Image.LANCZOS)
    sa, sb = sq.resize((120, 120), Image.LANCZOS), vt.resize((120, 213), Image.LANCZOS)
    W = pad * 5 + 360 * 2 + 120 * 2
    H = lab + 640 + pad * 2
    sheet = Image.new("RGB", (W, H), hx("navy_0"))
    d = ImageDraw.Draw(sheet)
    x = pad
    for img, small, name in ((b, sb, "END 9:16"), (a, sa, "END 1:1")):
        d.text((x, pad // 2), name, font=fnt, fill=hx("mint"))
        sheet.paste(img, (x, lab))
        x += img.size[0] + pad
        sheet.paste(small, (x, lab))
        x += small.size[0] + pad
    sheet.save(out_path, "PNG")
    return out_path


def bookend_qa_sheet(intro, outro, out_path):
    """Side-by-side intro and outro at preview width plus a feed-scroll size,
    the section 19.7 eyeball gate for the vertical pair."""
    pad, label_h, cw, sm = 16, 26, 300, 120
    fnt = font("mono", 14)

    def scaled(img, width):
        return img.resize((width, int(width * img.size[1] / img.size[0])), Image.LANCZOS)

    big_i, big_o = scaled(intro, cw), scaled(outro, cw)
    sm_i, sm_o = scaled(intro, sm), scaled(outro, sm)
    W = cw * 2 + pad * 3
    H = label_h + big_i.size[1] + pad * 2 + label_h + sm_i.size[1] + pad * 2
    sheet = Image.new("RGB", (W, H), hx("navy_0"))
    d = ImageDraw.Draw(sheet)
    y = pad
    d.text((pad, y), "INTRO 1080x1920", font=fnt, fill=hx("mint"))
    d.text((pad + cw + pad, y), "OUTRO 1080x1920", font=fnt, fill=hx("mint"))
    sheet.paste(big_i, (pad, y + label_h))
    sheet.paste(big_o, (pad + cw + pad, y + label_h))
    y += label_h + big_i.size[1] + pad * 2
    d.text((pad, y), "INTRO feed-scroll", font=fnt, fill=hx("mint"))
    d.text((pad + cw + pad, y), "OUTRO feed-scroll", font=fnt, fill=hx("mint"))
    sheet.paste(sm_i, (pad, y + label_h))
    sheet.paste(sm_o, (pad + cw + pad, y + label_h))
    sheet.save(out_path, "PNG")
    return out_path


def save_jpg(im, path):
    """Encode to memory, write bytes, report the ENCODED length.

    Was im.save(path) then os.path.getsize(path). On the G: Google Drive
    virtual filesystem getsize() returns 0 immediately after a write, because
    the file has not materialised yet, so every size report read 0KB and the
    2MB codex guard in save_png compared 0 against the limit on every single
    render. A guard that cannot fail is theatre. Measured 2026-09-18: a card
    reported as 0KB was 58,452 bytes on disk."""
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=CONFIG["art"]["jpeg_quality"], optimize=True)
    data = buf.getvalue()
    with open(path, "wb") as fh:
        fh.write(data)
    return len(data)


def save_png(im, path):
    """Encode to memory, write bytes, report the ENCODED length.

    See save_jpg: os.path.getsize() is unreliable on the G: virtual drive
    directly after a write, which silently disabled the 2MB guard below.
    len(data) is the real encoded size and is drive-independent.

    Also asserts the colour type, because acceptance for these cards is COLOUR
    TYPE, not file size (Blog_Thumbnail_Standard, 2026-09-15): PNG byte 25 is
    2 or 6 for truecolour, 3 for indexed. An indexed card means something
    quantised the palette and the brand colours are approximations."""
    meta = PngInfo()
    meta.add_text("mm_builder_version", BUILDER_VERSION)
    meta.add_text("mm_config_hash", config_hash())
    buf = io.BytesIO()
    im.save(buf, "PNG", pnginfo=meta, optimize=True)
    data = buf.getvalue()
    colour_type = data[25] if len(data) > 25 else None
    if colour_type not in (2, 6):
        raise AssertionError(
            "save_png: %s encoded with PNG colour type %r, expected 2 or 6. "
            "Type 3 is indexed, which means the palette was quantised and the "
            "brand colours shipped as approximations."
            % (os.path.basename(path), colour_type))
    with open(path, "wb") as fh:
        fh.write(data)
    size = len(data)
    if size > 2 * 1024 * 1024:
        print("  WARN: %s is %.1fMB (codex limit 2MB)" % (os.path.basename(path), size / 1048576))
    return size


def qa_sheet(yt, og, art, out_path):
    """Candidate vs the Ep 17 canonical reference, full-size pair plus the
    160x90 one-second-test pair, the OG render, and the square episode art
    at 240 / 160 / 64. Codex 19.6 gate: a human (or the operating agent)
    must eyeball this sheet before shipping."""
    ref = Image.open(REFERENCE_YT).convert("RGB") if os.path.isfile(REFERENCE_YT) else None
    pad, label_h = 16, 26
    cw = 480
    fnt = font("mono", 14)

    def scaled(img, width):
        return img.resize((width, int(width * img.size[1] / img.size[0])), Image.LANCZOS)

    pairs = [("CANDIDATE 1280x720", scaled(yt, cw)),
             ("EP 17 REFERENCE", scaled(ref, cw) if ref else None),
             ("CANDIDATE 160x90", yt.resize((160, 90), Image.LANCZOS)),
             ("REFERENCE 160x90", ref.resize((160, 90), Image.LANCZOS) if ref else None),
             ("CANDIDATE OG 1200x630", scaled(og, cw))]
    art_cell = None
    if art is not None:
        art_cell = Image.new("RGB", (cw, 256), hx("navy_0"))
        art_cell.paste(art.resize((240, 240), Image.LANCZOS), (0, 0))
        art_cell.paste(art.resize((160, 160), Image.LANCZOS), (256, 0))
        art_cell.paste(art.resize((64, 64), Image.LANCZOS), (256, 176))
    W = cw * 2 + pad * 3
    row_h = [max(p[1].size[1] for p in pairs[:2] if p[1]) + label_h,
             90 + label_h, pairs[4][1].size[1] + label_h]
    if art_cell is not None:
        row_h[2] = max(row_h[2], 256 + label_h)
    H = sum(row_h) + pad * 4
    sheet = Image.new("RGB", (W, H), hx("navy_0"))
    d = ImageDraw.Draw(sheet)
    y = pad
    cells = [(pairs[0], pairs[1]), (pairs[2], pairs[3]),
             (pairs[4], ("EPISODE ART 240 / 160 / 64", art_cell) if art_cell is not None else None)]
    for ri, (a, b) in enumerate(cells):
        x = pad
        for cell in (a, b):
            if cell and cell[1]:
                d.text((x, y), cell[0], font=fnt, fill=hx("mint"))
                sheet.paste(cell[1], (x, y + label_h))
            x += cw + pad
        y += row_h[ri] + pad
    sheet.save(out_path, "PNG")
    return out_path


# ---------------------------------------------------------------------
# Two-up guest thumbnail (v1.8.0)
# ---------------------------------------------------------------------
def _two_up_portrait(path, height):
    """Load a portrait, cut it out if it has no alpha, grade it black and white and
    scale it to the benchmark height. Faces are never retouched or mirrored."""
    cfg = CONFIG["two_up"]["portrait"]
    im = Image.open(path)
    has_alpha = im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 255
    if not has_alpha:
        try:
            from rembg import new_session, remove
        except ImportError:
            sys.exit("FATAL: --two-up needs cut-out portraits (PNG with transparency) "
                     "or `pip install rembg` so the builder can cut them out: %s" % path)
        im = remove(im.convert("RGB"), session=new_session(cfg["rembg_model"]))
    im = im.convert("RGBA")
    a = im.getchannel("A").point(lambda v: 0 if v < cfg["alpha_floor"] else v)
    im.putalpha(a)
    im = im.crop(a.getbbox())
    s = height / im.height
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    rgb = im.convert("L").convert("RGB")
    rgb = ImageEnhance.Brightness(ImageEnhance.Contrast(rgb).enhance(cfg["contrast"])).enhance(cfg["brightness"])
    out = rgb.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def _feather_edges(p, x0, canvas_w):
    """Soften an edge only if it is a straight crop or lands inside the canvas."""
    cfg = CONFIG["two_up"]["portrait"]
    A = np.array(p.getchannel("A"), dtype=float)
    x = np.arange(p.width, dtype=float)
    ramp = np.ones(p.width)
    left_straight = (A[:, 0] > 128).mean() > cfg["straight_run"]
    right_straight = (A[:, -1] > 128).mean() > cfg["straight_run"]
    tol = 3                                   # px: an edge within this of the frame edge bleeds off
    left_inside, right_inside = x0 > tol, x0 + p.width < canvas_w - tol
    # an edge is softened only when it is a straight crop AND it shows on the canvas;
    # natural silhouettes stay crisp, and an edge that bleeds off the frame is never touched
    if left_straight and left_inside:
        ramp *= np.clip(x / cfg["feather"], 0, 1)
    if right_straight and right_inside:
        ramp *= np.clip((p.width - 1 - x) / cfg["feather"], 0, 1)
    p.putalpha(Image.fromarray((A * ramp[None, :]).astype(np.uint8), "L"))
    return p


def _two_up_title(title):
    """'OWN THE/[INCIDENT]/ROOM' -> [(text, highlighted)]. Exactly one [word]."""
    lines = [l.strip() for l in title.split("/") if l.strip()]
    marks = sum(1 for l in lines if "[" in l)
    if marks != 1:
        sys.exit("FATAL: --two-up title needs exactly ONE [highlighted] line, got %d: %r" % (marks, title))
    return [(re.sub(r"[\[\]]", "", l).upper(), "[" in l) for l in lines]


def _head_centre_x(p):
    """Centre of the head: the alpha centroid of the top 30 per cent of the cut-out."""
    A = np.array(p.getchannel("A"), dtype=float)[: max(1, int(p.height * 0.30))]
    cols = A.sum(axis=0)
    return float((cols * np.arange(p.width)).sum() / max(cols.sum(), 1))


def _tracked_baseline(draw, cx, baseline, text, fnt, fill, tracking):
    """Letterspaced text centred on cx, sitting on a baseline (as the benchmark)."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * len(text)      # canvas letterSpacing trails every glyph
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, baseline), ch, font=fnt, fill=fill, anchor="ls")
        x += w + tracking


def compose_two_up(args):
    c = CONFIG["two_up"]
    W, H = c["w"], c["h"]
    d = T.dark
    im = Image.new("RGB", (W, H), T.rgb(d["dark-ground"]))
    draw = ImageDraw.Draw(im)
    P = c["panel"]
    draw.rectangle([P["x0"], P["y0"], P["x1"], P["y1"]], fill=T.rgb(d["dark-panel"]))
    cx = c["centre_x"]
    t, g, pc = c["title"], c["guest"], c["portrait"]

    # 1. lay the type out first, so the face gate tests the real text boxes
    lines = _two_up_title(args.title)
    size = t["start_size"]
    while size > t["min_size"]:
        f = font("title", size)
        if all(draw.textlength(s, font=f) <= t["col_w"] - (2 * t["bar_pad_x"] if hi else 0) for s, hi in lines):
            break
        size -= t["step"]
    f, fg = font("title", size), font("subtitle", g["size"])
    cap, gap = size * t["cap"], size * t["gap"]
    total = len(lines) * cap + (len(lines) - 1) * gap
    y = t["top"] + (t["bottom"] - t["top"] - total) / 2
    items, boxes = [], []
    for s, hi in lines:
        y += cap                                    # baseline
        w = draw.textlength(s, font=f)
        px, py = (t["bar_pad_x"], t["bar_pad_y"]) if hi else (0, 0)
        boxes.append((cx - w / 2 - px, y - cap - py, cx + w / 2 + px, y + py))
        items.append((s, hi, y))
        y += gap
    guest_line = (g["prefix"] + args.guest_name) if args.guest_name else None
    gy = y + g["below_gap"]
    if guest_line:
        gw = draw.textlength(guest_line, font=fg)
        boxes.append((cx - gw / 2, gy - g["size"] * 0.75, cx + gw / 2, gy + g["size"] * 0.25))

    # 2. portraits at the benchmark's head height and centres
    placed = []
    for path, h, hx_, zoom in ((args.headshot, pc["host_h"], pc["host_head_x"], args.host_zoom),
                               (args.guest_headshot, pc["guest_h"], pc["guest_head_x"], args.guest_zoom)):
        p = _two_up_portrait(path, h * zoom)
        x0 = round(hx_ - _head_centre_x(p))
        y0 = H - p.height + pc["bottom_bleed"]
        p = _feather_edges(p, x0, W)
        im.paste(p, (x0, y0), p)
        placed.append((p, x0, y0))
    draw = ImageDraw.Draw(im)

    # 3. gate: no face or shoulder under the type
    cover = np.zeros((H, W), dtype=float)
    for p, x0, y0 in placed:
        A = np.array(p.getchannel("A"), dtype=float) / 255
        xs, ys, xe, ye = max(0, x0), max(0, y0), min(W, x0 + p.width), min(H, y0 + p.height)
        cover[ys:ye, xs:xe] = np.maximum(cover[ys:ye, xs:xe], A[ys - y0:ye - y0, xs - x0:xe - x0])
    for bx0, by0, bx1, by1 in boxes:
        share = cover[int(by0):int(by1), int(bx0):int(bx1)].mean()
        if share > pc["max_title_overlap"]:
            sys.exit("FATAL: a portrait covers %.1f%% of a title line's box (limit %.1f%%); "
                     "lower --host-zoom / --guest-zoom" % (share * 100, pc["max_title_overlap"] * 100))

    # 4. type, on the benchmark's baselines
    _tracked_baseline(draw, cx, c["brand_baseline"], c["brand_line"],
                      font("mono_light", c["brand_size"]), T.rgb(d["teal-bright"]), c["brand_tracking"])
    _tracked_baseline(draw, cx, c["show_baseline"], c["show_line"],
                      font("mono_light", c["show_size"]), T.rgb(d["on-dark-soft"]), c["show_tracking"])
    for (s, hi, yb), box in zip(items, boxes):
        if hi:
            draw.rectangle(box, fill=T.rgb(d["semantic-high"]))
        draw.text((cx, yb), s, font=f, fill=T.rgb(d["dark-ground"]) if hi else hx("ink"), anchor="ms")
    if guest_line:
        draw.text((cx, gy), guest_line, font=fg, fill=T.rgb(d["on-dark-body"]), anchor="ms")
    return im


def two_up_qa(card, out_path):
    """Full size plus the 160x90 one-second test (codex 19.6 eyeball gate)."""
    pad = 16
    small = card.resize((160, 90), Image.LANCZOS)
    half = card.resize((640, 360), Image.LANCZOS)
    sheet = Image.new("RGB", (640 + 160 + pad * 3, 360 + pad * 2), hx("navy_0"))
    sheet.paste(half, (pad, pad))
    sheet.paste(small, (640 + pad * 2, pad))
    sheet.save(out_path, "PNG")
    return out_path


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------
def parse_crop(s):
    parts = [float(v) for v in s.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("expected l,t,r,b fractions")
    return parts


def main():
    ap = argparse.ArgumentParser(description="Metrics & Mayhem canonical thumbnail builder")
    ap.add_argument("--episode", type=int, required=True)
    ap.add_argument("--title", required=True, help='use "/" for explicit line breaks')
    ap.add_argument("--subtitle", required=False, default=None,
                    help="required for every surface except --signal-only")
    ap.add_argument("--quote", default=None,
                    help="Hard Stop pull-quote (pill text); required unless --bookends-only")
    ap.add_argument("--art-title", default=None,
                    help="short title for the square episode art (default: derived from --title)")
    ap.add_argument("--headshot", default=None,
                    help="clean portrait source (required unless --bookends-only)")
    ap.add_argument("--marker", default=None,
                    help="intro bookend episode marker (default: '<badge> <n>')")
    ap.add_argument("--next-title", default=None,
                    help="next episode title for the outro NEXT EPISODE teaser; omit for a generic teaser")
    ap.add_argument("--slug", default=None,
                    help="episode slug for bookend filenames (default: derived from --outdir)")
    ap.add_argument("--bookends-only", action="store_true",
                    help="emit only the vertical bookends (skip yt/og/art); use to re-render bookends for already-published episodes without touching their thumbnails")
    ap.add_argument("--end-bookends", dest="end_bookends", action="store_true",
                    help="v1.9.0: emit only the generic END bookends for shorts, 9:16 and 1:1, "
                         "in the Metrics & Mayhem family (bookend_end_9x16.png, bookend_end_1x1.png, qa)")
    ap.add_argument("--ghost", choices=sorted(CONFIG["bookend_end"]["ghost"]), default=None,
                    help="end bookends: the background ring-mark preset (default c3; a1 is the quiet corner)")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--badge", default="SIGNAL DROP")
    ap.add_argument("--badge-style", choices=["filled", "outlined"], default=None,
                    help="default: filled for SIGNAL DROP, outlined for DEEP DIVE")
    ap.add_argument("--gaze", choices=["left", "right", "camera"], default="camera",
                    help="portrait gaze per codex 24.15; layout flips, portrait never mirrors")
    ap.add_argument("--src-crop", type=parse_crop, default=None,
                    help="l,t,r,b fractions isolating the portrait region of a concept frame")
    ap.add_argument("--tight-face", dest="tight_face", action="store_true",
                    help="ID-2026-07-03-03: coordinated tight-face YouTube crop (~+16%% portrait "
                         "zoom) with the quote pill + title column pulled in to match, so the "
                         "enlarged face never collides with the text. Standalone crop is NOT enough.")
    ap.add_argument("--ship", action="store_true",
                    help="write finals into outdir (default: stage to outdir/_staging)")
    ap.add_argument("--og-only", action="store_true",
                    help="emit only the no-headshot OG (+ bookends); needs --quote, not --headshot")
    ap.add_argument("--signal-only", dest="signal_only", action="store_true",
                    help="emit only the 1200x630 The Signal newsletter masthead card; "
                         "needs --title (lead headline), --episode (issue number, continuing counter), --date")
    ap.add_argument("--date", default=None,
                    help='display date for the Signal card, e.g. "21 Aug 2026"')
    ap.add_argument("--two-up", dest="two_up", action="store_true",
                    help="emit only the 1280x720 two-up guest thumbnail (Two-Up Standard, v1.8.0): "
                         "--headshot is the host, --guest-headshot the guest; title like "
                         "'OWN THE/[INCIDENT]/ROOM' with exactly one [highlight]")
    ap.add_argument("--guest-headshot", default=None, help="two-up: guest portrait")
    ap.add_argument("--guest-name", default=None, help='two-up: shown as "with <name>"')
    ap.add_argument("--host-zoom", type=float, default=1.0, help="two-up: host portrait scale")
    ap.add_argument("--guest-zoom", type=float, default=1.0, help="two-up: guest portrait scale")
    args = ap.parse_args()

    if args.badge_style is None:
        args.badge_style = "outlined" if "DEEP DIVE" in args.badge.upper() else "filled"
    # 24.15 placement: gaze left -> portrait LEFT; gaze right -> portrait RIGHT;
    # camera -> right (the Ep 17 exemplar side).
    portrait_side = "left" if args.gaze == "left" else "right"

    # Gate this file against its own history. It carried five retired hexes
    # until 2026-09-18 and nothing ever checked; assert_no_retired reads whole
    # source, comments included, so a retired value cannot come back as
    # documentation either.
    with open(os.path.abspath(__file__), "r", encoding="utf-8") as _self:
        T.assert_no_retired(_self.read(), "thumbnail_builder.py")

    if getattr(args, "two_up", False):
        for need in ("headshot", "guest_headshot"):
            v = getattr(args, need)
            if not v or not os.path.isfile(v):
                sys.exit("FATAL: --two-up needs --%s (file not found: %r)" % (need.replace("_", "-"), v))
        os.makedirs(args.outdir, exist_ok=True)
        dest = args.outdir if args.ship else os.path.join(args.outdir, "_staging")
        os.makedirs(dest, exist_ok=True)
        if args.slug is None:
            base = os.path.basename(os.path.normpath(args.outdir))
            args.slug = re.sub(r"^(?:\d+|[Ss]\d+[Ee]\d+)_", "", base).lower()
        card = compose_two_up(args)
        card_path = os.path.join(dest, "thumbnail_youtube_%s.png" % args.slug)
        qa_path = os.path.join(dest, "thumbnail_youtube_%s_qa.png" % args.slug)
        s = save_png(card, card_path)
        two_up_qa(card, qa_path)
        print("thumbnail_builder v%s (config %s)" % (BUILDER_VERSION, config_hash()))
        print("  two-up: %s (%.0fKB)" % (card_path, s / 1024))
        print("  qa:     %s" % qa_path)
        print("  Eyeball the QA sheet (codex 19.6), then re-run with --ship."
              if not args.ship else "  SHIPPED to %s; eyeball before upload." % args.outdir)
        return

    if getattr(args, "end_bookends", False):
        os.makedirs(args.outdir, exist_ok=True)
        dest = args.outdir if args.ship else os.path.join(args.outdir, "_staging")
        os.makedirs(dest, exist_ok=True)
        g = args.ghost or CONFIG["bookend_end"]["ghost_default"]
        vt, sq = compose_end_bookend("9x16", ghost=g), compose_end_bookend("1x1", ghost=g)
        pv, ps = os.path.join(dest, "bookend_end_9x16.png"), os.path.join(dest, "bookend_end_1x1.png")
        qa = os.path.join(dest, "bookend_end_qa.png")
        s1, s2 = save_png(vt, pv), save_png(sq, ps)
        end_bookend_qa(sq, vt, qa)
        print("thumbnail_builder v%s (config %s)" % (BUILDER_VERSION, config_hash()))
        print("  end 9:16: %s (%.0fKB)" % (pv, s1 / 1024))
        print("  end 1:1:  %s (%.0fKB)" % (ps, s2 / 1024))
        print("  qa:       %s" % qa)
        print("  Eyeball the QA sheet (codex 19.7), then re-run with --ship."
              if not args.ship else "  SHIPPED to %s; eyeball before upload." % args.outdir)
        return

    if getattr(args, "signal_only", False):
        if not args.title or not args.date:
            sys.exit("FATAL: --signal-only requires --title (the lead headline) and --date")
        if not args.episode:
            sys.exit("FATAL: --signal-only requires --episode (the ISSUE number, "
                     "continuing counter, never 01). Issue 101 is 2026-08-21.")
        os.makedirs(args.outdir, exist_ok=True)
        dest = args.outdir if args.ship else os.path.join(args.outdir, "_staging")
        os.makedirs(dest, exist_ok=True)
        card = compose_signal(args)
        card_path = os.path.join(dest, "the-signal_issue-%d_1200x630.png" % int(args.episode))
        s = save_png(card, card_path)
        print("thumbnail_builder v%s (config %s)" % (BUILDER_VERSION, config_hash()))
        print("  signal card: %s (%.0fKB)" % (card_path, s / 1024))
        print("  Eyeball full size + fresh-eyes pass (codex 19.6), then re-run with --ship."
              if not args.ship else "  SHIPPED to %s; eyeball before upload." % args.outdir)
        return

    if not args.subtitle:
        sys.exit("FATAL: --subtitle is required (except with --signal-only)")

    n = args.episode
    if args.og_only:
        if not args.quote:
            sys.exit("FATAL: --quote is required for --og-only (the OG carries the Hard Stop quote block)")
    elif not args.bookends_only:
        if not args.headshot or not args.quote:
            sys.exit("FATAL: --headshot and --quote are required (omit only with --bookends-only or --og-only)")
        if not os.path.isfile(args.headshot):
            sys.exit("FATAL: headshot not found: %s" % args.headshot)
    os.makedirs(args.outdir, exist_ok=True)
    dest = args.outdir if args.ship else os.path.join(args.outdir, "_staging")
    os.makedirs(dest, exist_ok=True)

    # Bookend identity: slug for filenames (section 19.7) and the intro marker.
    if args.slug is None:
        base = os.path.basename(os.path.normpath(args.outdir))
        args.slug = re.sub(r"^(?:\d+|[Ss]\d+[Ee]\d+)_", "", base).lower()
    if args.marker is None:
        args.marker = "%s %d" % (args.badge.upper(), n)

    print("thumbnail_builder v%s (config %s)" % (BUILDER_VERSION, config_hash()))

    if args.og_only:
        og = compose_og(args)
        og_path = os.path.join(dest, "%d_thumbnail_og.png" % n)
        s2 = save_png(og, og_path)
        print("  og:  %s (%.0fKB)  [og-only, no headshot]" % (og_path, s2 / 1024))
    elif not args.bookends_only:
        if args.art_title is None:
            args.art_title = default_art_title(args.title, CONFIG["art"]["art_title_max_chars"])
        yt = compose_youtube(args, portrait_side)
        og = compose_og(args)
        yt_path = os.path.join(dest, "%d_thumbnail_youtube.png" % n)
        og_path = os.path.join(dest, "%d_thumbnail_og.png" % n)
        qa_path = os.path.join(dest, "%d_thumbnail_qa.png" % n)
        s1 = save_png(yt, yt_path)
        s2 = save_png(og, og_path)
        qa_sheet(yt, og, None, qa_path)   # 1.7.0: no square art; qa_sheet handles None
        print("  yt:  %s (%.0fKB)" % (yt_path, s1 / 1024))
        print("  og:  %s (%.0fKB)" % (og_path, s2 / 1024))
        print("  art: retired in 1.7.0. Build squares with 06_Brand_Assets/Design_Standards/producers/mo_episode_square.js")
        print("  qa:  %s" % qa_path)

    # Vertical clip bookends (section 19.7). Always emitted: one command keeps
    # every surface in sync. --bookends-only skips the thumbnails above.
    intro = compose_clip_intro(args)
    outro = compose_clip_outro(args)
    intro_path = os.path.join(dest, "bookend_intro_%s.png" % args.slug)
    outro_path = os.path.join(dest, "bookend_outro_%s.png" % args.slug)
    bqa_path = os.path.join(dest, "bookend_qa_%s.png" % args.slug)
    bi = save_png(intro, intro_path)
    bo = save_png(outro, outro_path)
    bookend_qa_sheet(intro, outro, bqa_path)
    print("  bookend intro: %s (%.0fKB)" % (intro_path, bi / 1024))
    print("  bookend outro: %s (%.0fKB)" % (outro_path, bo / 1024))
    print("  bookend qa:    %s" % bqa_path)

    if not args.ship:
        print("  STAGED. Eyeball the QA sheets (codex 19.6 / 19.7 gates), then re-run with --ship.")
    else:
        print("  SHIPPED to %s. QA sheets rendered; eyeball before upload per codex 19.6 / 19.7." % args.outdir)


if __name__ == "__main__":
    main()
# v1.8.0 (2026-12-03, Design): --two-up, the guest-episode YouTube thumbnail
#   (Two-Up Standard; Al's benchmark is the season-opener card). Host and guest
#   portraits in black and white, cut out with rembg when they carry no alpha,
#   over a centred dark-panel block; MASTERING OBSERVABILITY and METRICS &
#   MAYHEM PODCAST above it; a Montserrat stack with one semantic-high bar; the
#   guest line under it. Gates: exactly one highlighted line, and no face in
#   the title column. Pure addition: no other composer reads CONFIG["two_up"],
#   so their PIXELS are unchanged (config_hash, a provenance value, moves).
# v1.2.0: vertical clip bookends (intro + outro) per Codex 19.7, replacing the
# retired Node kit. One builder, one config block, no drift.
# v1.3.0 (2026-07-06, ID-2026-07-03-03): fix the two real episode-art / thumbnail
#   collisions, validated by render + eyeball (codex 19.6 gate, incl. 64px square).
#   (1) Square 3000x3000 art: the title's longest line is now measured and capped so
#       its right edge stays >= art.numeral_title_clearance (120px) clear of the giant
#       numeral's left edge, stepping the title font down to fit that reserved column.
#       This is a real, guaranteed clearance that holds down to the 64px list-scan size
#       for 1- and 2-digit numerals and multi-line titles (fixes the Ep 22 "SIX-WEEK"
#       overrunning the "22"). (2) YouTube 1280x720 "tight face": a coordinated pass,
#       not a standalone crop -- --tight-face zooms the portrait ~+16% (yt.tight_face)
#       AND pulls the quote pill (narrower max width, smaller size) and title column in
#       together, so the enlarged face never collides with or clips the text. Gaze /
#       expression capture stays a human shoot habit (see the note by BUILDER_VERSION),
#       not code. config_hash() ignores BUILDER_VERSION, so identical CONFIG still
#       yields identical pixels; determinism preserved.
# v1.3.1 (2026-07-26): preserve the nominal OG title-block height when a wide
#   title steps down to clear the divider, and tighten/top-cap three-line Hard
#   Stops so short quote blocks cannot sag below the left title. Episode 24
#   remains pixel-identical; Episode 25 is the regression case for both rules.
# v1.3.2 (2026-07-26): optically centre the top wordmark on the lens mark's
#   visible centreline and remove the duplicated site name from the OG footer's
#   left side. The site remains once, right-aligned; other surfaces are unchanged.
# v1.6.2 (2026-09-18): tuned from the bot's pixel-diff of the v1.6.1 render vs
#   the mockup. Nine vertical values (+7..+13 down the stack), line-height
#   1.1->1.23 (pitch measured 64, rendered 57), issue line to Space Mono
#   REGULAR at 20px - the only light-weight element on the card; size 20 is
#   arithmetic, not eyeballed (monospace advance 13.47, mockup line 378px).
#   The bot's 3/4-line steps (36/28) overflowed its own tightened envelope and
#   would have made the collision assert refuse every 3+ line lead; refit to
#   34/24 (clearance 1/6px), headline_min_size 28->24 to match. NOTE the foot
#   is now deliberately tight: 2-line clearance is 10px, 3-line is 1px. That
#   matches the mockup; a longer lead refuses to render rather than overlaps.
# v1.6.1 (2026-09-18): SIGNAL VERTICAL GEOMETRY MADE ABSOLUTE, measured off the
#   mockup's live DOM and cross-checked by pixel-scanning the v1.6.0 render.
#   v1.6.0 derived each y from the previous element's height as size*1.2; the
#   mockup's line boxes are ~1.65x, so the stack crept up cumulatively (rule
#   28px high, headline 36px). Also: the lockup was the EPISODE lockup (y 30,
#   38px mark) - and 38px is below the ring mark's 40px crossover, so the card
#   carried the small single-ring variant where the mockup's 40px mark carries
#   the full concentric rings. One pixel of config was the variant difference.
#   Signal-local lockup geometry added (y 64, 40px, gap 18, text 21). Issue
#   line middot single-spaced to match the DOM width. Footer pinned at rule 512
#   text 534. Headline steps refit to the 382..504 envelope: 3-line 36, 4-line
#   28; at the old steps a 3-line lead ended 24px past the footer rule.
# v1.6.0 (2026-09-18): SIGNAL LAYOUT RECONCILED TO THE RATIFIED MOCKUP. v1.5.2
#   fixed the type SIZES and left the PLACEMENT as the dark episode card's, so
#   the card still read as a different object. Five measured divergences, taken
#   off the mockup rather than judged by eye: margin 60->80; the issue line moved
#   from the right margin to 28px after the nameplate ON ITS BASELINE (real font
#   metrics, two faces with different ascents); the rule from 1080px at 35 per
#   cent to 150px of solid teal; the second teal tick under the headline DELETED,
#   because the card carried two competing accents where the mockup has one; and
#   the filled footer band plus ring watermark plus "THE SIGNAL / ALLAN MANN"
#   replaced by a hairline rule and EVERY FRIDAY. title_lines() gained upper=; it
#   had ALWAYS uppercased unconditionally, right for an episode title and wrong
#   for a newsletter lead set as prose. The 4-line step went 40->38: at 40 the
#   block ended 7px above the footer rule, inside the clearance the new collision
#   assert requires. That assert replaces the deleted tick as bottom protection.
# v1.5.2 (2026-09-18): THE SIGNAL TYPE SCALE WAS INVERTED. Nameplate 58px against
#   a 90px headline, so the masthead of the publication was the third-largest
#   thing on its own masthead card. CONFIG["signal"] had been inherited wholesale
#   from the dark v1.4.0 episode card, where the headline IS the hero; the v1.5.0
#   repoint changed palette, mode, mark and lockup and never re-read the type
#   scale. Corrected to the ratified mockup: nameplate 92, issue 22, descriptor
#   26, kicker 19, headline 52 at two lines. Also: the width-shrink floor was
#   hardcoded at 44, ABOVE three of the four new headline steps, so it could
#   never fire; it now reads headline_min_size. assert_signal_hierarchy() gates
#   the ordering on every render, because every gate in this file checked colour
#   and nothing checked SIZE.
# v1.5.1 (2026-09-18): save_png/save_jpg encode to memory and report len(data)
#   instead of os.path.getsize() after the write. On the G: Google Drive virtual
#   filesystem getsize() returns 0 straight after a save, so every size line
#   printed 0KB AND the 2MB codex guard compared 0 against the limit on every
#   render - dead since the day it was written, on that drive. Found by testing
#   the first real render: the card reported 0KB and was 58,452 bytes. save_png
#   now also ASSERTS PNG colour type 2 or 6, because acceptance for these cards
#   is colour type and nothing enforced it.
# v1.5.0 (2026-09-18): REPOINTED ONTO design-tokens.json via mo_tokens.py. Al's
#   ruling: repoint all surfaces, re-render on next use. Four things changed and
#   all of them were defects, not preferences.
#   1. CONFIG["palette"] held eight literal hexes, five of them retired under v3.
#      It is now two token-derived role maps, dark and light, with the same role
#      NAMES so no call site moved.
#   2. make_canvas drew a three-stop gradient, a mint grid and a mint glow. All
#      three are retired CONCEPTS, so they are deleted, not repointed: v3 is a
#      flat ground plus ONE radial teal wash at structure.wash.
#   3. render_logo resolved the logo BY FILENAME from the brand folder root.
#      Those files are the retired eye mark, carrying four non-v3 hexes, so
#      every card this builder ever produced embedded them. It now resolves the ring mark by NAME from
#      the marks manifest, with the 40px crossover applied.
#   4. compose_signal is LIGHT. The Signal is writing and light is the website
#      standard for writing; the dark masthead is retired, not a variant. The
#      issue number is validated through T.eyebrow_for, which enforces the 101
#      anchor, and the house lockup is resolved through T.lockup_for instead of
#      being read from a config string.
#   A retired-hex gate now runs against this file's own source on every
#   invocation. PIXELS CHANGE ON EVERY SURFACE. That is the point; issues 101 to
#   105 and previously shipped episode assets are not re-rendered.
# v1.4.0 (2026-08-21): add compose_signal() + CONFIG["signal"] + --signal-only, for
#   The Signal weekly newsletter masthead card (1200x630, no headshot): master-brand
#   lockup (MASTERING OBSERVABILITY, NOT Metrics & Mayhem, which is reserved for book +
#   podcast), THE SIGNAL masthead + "The weekly observability newsletter" descriptor,
#   continuing issue counter (the 2026-08-21 rebrand = ISSUE 101, never "01"), the
#   week's lead headline as the hero. Pure addition: the YouTube/OG/art/bookend
#   composers never read CONFIG["signal"], so their PIXELS are unchanged (the added
#   block does shift config_hash, a provenance value in PNG metadata, not the image).
#   --subtitle relaxed to optional but still guarded as required for every non-signal
#   surface. Companion to Design_Standards/The_Signal_Card_Standard.md.
# v1.9.0 (2026-12-09, Design): --end-bookends, the generic END bookend for shorts
#   in 9:16 and 1:1, redrawn in the Metrics & Mayhem family (MM_Outro_Standard.md):
#   flat ground, one wash, 12 per cent grid, left-aligned, "More signals soon.",
#   the signal-line divider and the four locked section 19.7 CTA blocks.
#   Opens on the podcast-lane lockup (ring mark + METRICS & MAYHEM), per
#   design-tokens lockup.podcast_lane, not a bare text eyebrow. Background
#   ring mark in two Al-approved presets (--ghost c3 default, a1). Copy ruled
#   by Al: "New every fortnight / Tech and conversations". The old
#   centred navy-gradient outro (compose_clip_outro) is untouched until Al rules.
