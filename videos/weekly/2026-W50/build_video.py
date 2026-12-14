#!/usr/bin/env python3
"""Build OpenAirship Weekly 2026-W50 slides, narration wav, SRT and ASS,
then (with --assemble) scene clips and the final MP4.

Media-first rebuild (2026-12-15, owner direction: include more images and
videos of the news items). v1 (2026-12-13/14) embedded no harvested media
because all 4 assets then harvested were link-only; the rebuild harvests
and places real media per item under the local-embed rule in
VIDEOGENERATION.md (credit + source on screen; binaries stay in gitignored
research/assets-local/ and episode media/, never committed):

- s01 title: Pathfinder photo 2026-W50-001 as darkened background
- s02 agenda: thumbnail strip (001, 006, 008, 003)
- s03 Pathfinder: muted LTA Research video panel (asset 005, 2025 Bay
  flight B-roll of the same airship, labelled with its true date) +
  route schematic; photo also on s01/s02
- s04 slipstream: labelled schematic (publisher full text unavailable)
- s05 fuzzy logic: labelled schematic (publisher site bot-walled)
- s06 Drones/RL: Fig. 15 path-planning graph 006 (CC BY)
- s07 arXiv tracking: slideshow Fig. 2 (003) -> Fig. 14 (004)
- s08 STRATOS: slideshow framework diagram 008 -> GUI screenshots 009 (CC BY)
- s09 docking: reference-frame diagram 010 (CC BY)
- s10 battery: slideshow system schematic 011 -> cell-voltage graphs 012
  (CC BY-NC-ND, shown unmodified)
- s11 repository: LZ 127 repo render (historical example, captioned)
- s12 deep dive: recreated bars (unchanged)
- s14 history: Haenlein engraving 013 (public domain)

Narration is unchanged except s08-s10 (their "metadata only" wording is
now false: the papers' figures are shown). Unchanged scenes reuse the
existing Piper wavs; changed scenes are re-rendered. Subtitle timings are
always re-derived from the probed wav durations.

Font: Nimbus Mono PS Bold (OTF), the Pillow-usable equivalent of the
preferred Courier 10 Pitch Bold (fc-match resolves to Type1 .pfb).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(BASE, "..", "..", ".."))
FRAMES = os.path.join(BASE, "frames")
AUDIO = os.path.join(BASE, "audio")
CLIPS = os.path.join(BASE, "clips")
MEDIA_DIR = os.path.join(BASE, "media")
ASSETS_LOCAL = os.path.join(REPO, "research", "assets-local", "2026-W50")
LZ_RENDER = os.path.join(REPO, "examples", "LZ127GrafZeppelin", "renders", "02_side_starboard.png")
FONT_PATH = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"
MODEL = os.path.expanduser("~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx")
W, H = 1920, 1080
BG = (14, 48, 78)          # dark sky-blue
INK = (245, 245, 240)
ACCENT = (255, 199, 64)
ARCH_BG = (240, 234, 210)  # archival card
ARCH_INK = (42, 36, 24)

# Media panel geometry (right side, below the title block)
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 1060, 238, 780, 545
VIDEO_PANEL = (1060, 238, 780, 439)      # 16:9 video rect inside the panel
VIDEO_SRC_MP4 = os.path.join(ASSETS_LOCAL, "2026-W50-005.mp4")
VIDEO_TRIM = (3.0, 31.0)                 # source seconds used for s03


def asset(name):
    return os.path.join(ASSETS_LOCAL, name)


def scene_num_from_asset(filename: str) -> int:
    """Fixed parsing: strip the extension BEFORE int().

    Old bug: int("2026-W50-001.jpg".split("-")[2]) -> int("001.jpg") ValueError.
    """
    stem = os.path.splitext(os.path.basename(filename))[0]
    return int(stem.rsplit("-", 1)[-1])


# --- self-test for the reported error -------------------------------------
assert scene_num_from_asset("2026-W50-001.jpg") == 1
assert scene_num_from_asset("2026-W50-004.png") == 4


def load_font(size):
    from PIL import ImageFont
    return ImageFont.truetype(FONT_PATH, size)


def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_center(draw, cx, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return w


def footer(draw, right_text):
    f = load_font(28)
    draw.line([(80, 990), (W - 80, 990)], fill=INK, width=2)
    draw.text((80, 1002), "OpenAirship Weekly 2026-W50 | 2026-11-28 to 2026-12-13", font=f, fill=INK)
    tw = draw.textlength(right_text, font=f)
    assert tw <= 900, f"footer overflow ({tw:.0f}px): {right_text}"
    draw.text((W - 80 - tw, 1002), right_text, font=f, fill=ACCENT)


def paste_contain(img, path, box, backing=(255, 255, 255), border=INK):
    """Fit image inside box (x, y, w, h) on a backing rect; return bottom y."""
    from PIL import Image, ImageDraw
    x, y, w, h = box
    im = Image.open(path).convert("RGB")
    im.thumbnail((w, h))
    ix, iy = x + (w - im.width) // 2, y + (h - im.height) // 2
    d = ImageDraw.Draw(img)
    d.rectangle([x, iy - 6, x + w, iy + im.height + 6], fill=backing, outline=border, width=3)
    img.paste(im, (ix, iy))
    return iy + im.height + 6


def paste_cover(img, path, box):
    """Center-crop image to fill box exactly."""
    from PIL import Image
    x, y, w, h = box
    im = Image.open(path).convert("RGB")
    scale = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)))
    left, top = (im.width - w) // 2, (im.height - h) // 2
    img.paste(im.crop((left, top, left + w, top + h)), (x, y))


def draw_media_panel(img, draw, spec, media, ink):
    """Draw the right-hand media panel (image/video schematics + credit)."""
    from PIL import Image, ImageDraw
    kind = media["kind"]
    if kind in ("image", "video_frame"):
        assert os.path.isfile(media["path"]), f"media missing: {media['path']}"
    if kind == "video_frame":
        # panel is exactly the overlay rectangle used in the clip (no zoompan
        # on this scene's base, so the rectangle stays registered)
        paste_cover(img, media["path"], VIDEO_PANEL)
        from PIL import ImageDraw as _ID
        _ID.Draw(img).rectangle([VIDEO_PANEL[0], VIDEO_PANEL[1],
                                 VIDEO_PANEL[0] + VIDEO_PANEL[2] - 1,
                                 VIDEO_PANEL[1] + VIDEO_PANEL[3] - 1], outline=ink, width=3)
        bottom = VIDEO_PANEL[1] + VIDEO_PANEL[3]
    elif kind == "image":
        bottom = paste_contain(img, media["path"], (PANEL_X, PANEL_Y, PANEL_W, PANEL_H))
    elif kind == "slipstream":
        bottom = draw_slipstream_panel(draw, ink)
    elif kind == "fuzzy":
        bottom = draw_fuzzy_panel(draw, ink)
    else:
        raise ValueError(f"unknown media kind {kind}")
    f = load_font(25)
    y = bottom + 14
    for block in media["credit"]:
        for wl in wrap(draw, block, f, PANEL_W):
            assert y < 965, f"credit overflow at y={y}: {block}"
            draw.text((PANEL_X, y), wl, font=f, fill=ACCENT if ink == INK else ink)
            y += 34
        y += 4
    return y


def draw_slipstream_panel(draw, ink):
    """Recreated side-view schematic: propeller slipstream onto a rudder."""
    x0, y0, x1, y1 = PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H
    draw.rectangle([x0, y0, x1, y1], outline=ink, width=3)
    f = load_font(27)
    tag = "SCHEMATIC - RECREATED"
    draw.text((x1 - 20 - draw.textlength(tag, font=f), y0 + 14), tag, font=f, fill=ACCENT)
    # hull (nose right, tail left) + gondola
    draw.ellipse([1350, 345, 1800, 480], outline=ink, width=5)
    draw.text((1485, 395), "ENVELOPE", font=f, fill=ink)
    draw.rectangle([1500, 485, 1620, 520], outline=ink, width=4)
    # tail fins
    draw.polygon([(1360, 380), (1260, 300), (1265, 385)], outline=ink, width=4)
    draw.polygon([(1360, 445), (1260, 525), (1265, 440)], outline=ink, width=4)
    # propeller disc (thin vertical ellipse left of the fins)
    draw.ellipse([1218, 320, 1242, 505], outline=ACCENT, width=5)
    draw.text((1120, 285), "PROPELLER", font=f, fill=ACCENT)
    # slipstream lines flowing left (backwards) onto the rudder
    for ly in (375, 412, 449):
        draw.line([(1218, ly), (1100, ly)], fill=ACCENT, width=4)
        draw.polygon([(1100, ly - 8), (1100, ly + 8), (1082, ly)], fill=ACCENT)
    draw.text((1370, 550), "SLIPSTREAM", font=f, fill=ACCENT)
    # all-moving rudder in the slipstream (filled fin, leftmost)
    draw.polygon([(1105, 355), (1075, 405), (1075, 475), (1105, 455)], fill=ACCENT)
    draw.text((1075, 525), "RUDDER", font=f, fill=ink)
    # annotation (well inside the panel)
    draw.text((1075, 620), "yaw authority at", font=f, fill=ink)
    draw.text((1075, 653), "near-zero airspeed", font=f, fill=ink)
    return y1


def draw_fuzzy_panel(draw, ink):
    """Recreated schematic: airship, slung payload, fuzzy-logic controller."""
    x0, y0, x1, y1 = PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H
    draw.rectangle([x0, y0, x1, y1], outline=ink, width=3)
    f = load_font(27)
    tag = "SCHEMATIC - RECREATED"
    draw.text((x1 - 20 - draw.textlength(tag, font=f), y0 + 14), tag, font=f, fill=ACCENT)
    # hull + attached tail fin
    draw.ellipse([1240, 335, 1760, 465], outline=ink, width=5)
    draw.polygon([(1255, 365), (1160, 315), (1165, 400)], outline=ink, width=4)
    draw.text((1440, 385), "AIRSHIP", font=f, fill=ink)
    # slung payload on two lines (pendulum), centred under the hull
    cx = 1480
    draw.line([(cx - 90, 460), (cx - 50, 575)], fill=ink, width=4)
    draw.line([(cx + 90, 460), (cx + 50, 575)], fill=ink, width=4)
    draw.rectangle([1355, 575, 1605, 640], outline=ACCENT, width=5)
    draw.text((1388, 596), "PAYLOAD", font=f, fill=ACCENT)
    # swing arc + label (left side, clear of the payload box)
    draw.arc([1300, 440, 1660, 600], start=205, end=335, fill=ACCENT, width=3)
    draw.text((1135, 515), "swing", font=f, fill=ACCENT)
    # controller box (text fits inside) + arrow payload -> controller
    draw.rectangle([1245, 675, 1645, 745], outline=ink, width=4)
    draw.text((1268, 698), "FUZZY LOGIC CONTROLLER", font=load_font(25), fill=ink)
    draw.line([(cx, 640), (cx, 670)], fill=ink, width=4)
    draw.polygon([(cx - 10, 658), (cx + 10, 658), (cx, 674)], fill=ink)
    # sensors feed: hull right side down into the controller box
    draw.line([(1755, 400), (1755, 710), (1645, 710)], fill=ink, width=4)
    draw.text((1630, 468), "sensors", font=f, fill=ink)
    return y1


def render_slide(idx, spec, suffix="", media_override=None):
    """Render one slide. suffix='' -> sXX.png; suffix='b' -> sXXb.png."""
    from PIL import Image, ImageDraw
    media = media_override if media_override is not None else spec.get("media")
    archival = spec.get("archival", False)
    kind = spec.get("kind", "")
    img = Image.new("RGB", (W, H), ARCH_BG if archival else BG)
    draw = ImageDraw.Draw(img)
    ink = ARCH_INK if archival else INK
    f_title, f_body, f_small = load_font(54), load_font(38), load_font(30)
    has_media = media is not None
    text_x = 110
    text_w = 900 if has_media else W - 200
    body_font = load_font(36) if has_media else f_body

    if kind == "title_photo":
        paste_cover(img, media["path"], (0, 0, W, H))
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 178))
        img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
        draw = ImageDraw.Draw(img)
        y = 300
        for line in spec["title"]:
            draw_center(draw, W // 2, y, line, load_font(72), ACCENT)
            y += 95
        y += 30
        for line in spec["body"]:
            draw_center(draw, W // 2, y, line, load_font(36), INK)
            y += 58
        assert y < 960, f"s{idx} title overflow"
        footer(draw, spec["footer"])
        out = os.path.join(FRAMES, f"s{idx:02d}{suffix}.png")
        img.save(out)
        print("slide", out)
        return out

    if archival:
        draw.rectangle([48, 48, W - 48, H - 48], outline=ink, width=4)
        draw.rectangle([66, 66, W - 66, 960], outline=ink, width=2)
    y = 120 if archival else 80
    for line in spec["title"]:
        draw_center(draw, text_x + text_w // 2 if has_media else W // 2, y, line, f_title,
                    ACCENT if not archival else ARCH_INK)
        y += 70
    y += 30
    for bullet in spec["body"]:
        wrapped = wrap(draw, bullet, body_font, text_w)
        assert len(wrapped) <= 2, f"s{idx} bullet wraps to {len(wrapped)} lines: {bullet}"
        for wl in wrapped:
            draw.text((text_x, y), ("- " if wl == wrapped[0] else "  ") + wl, font=body_font, fill=ink)
            y += 54
        y += 8
    if kind == "route":
        y = draw_route(draw, y, ink, text_x, text_x + text_w)
    elif kind == "bars":
        y = draw_bars(draw, y, ink)
    for note in spec.get("notes", []):
        for wl in wrap(draw, note, f_small, text_w):
            draw.text((text_x, y), wl, font=f_small, fill=ACCENT if not archival else ARCH_INK)
            y += 44
        y += 6
    if kind == "agenda_thumbs":
        y = draw_agenda_thumbs(img, draw, y, ink)
    if has_media:
        draw_media_panel(img, draw, spec, media, ink)
    assert y < 960, f"s{idx} content overflow: y={y}"
    if archival:
        f = load_font(28)
        draw.line([(110, 978), (W - 110, 978)], fill=ink, width=2)
        draw.text((110, 990), spec["footer_left"], font=f, fill=ink)
        tw = draw.textlength(spec["footer"], font=f)
        draw.text((W - 110 - tw, 990), spec["footer"], font=f, fill=ink)
    else:
        footer(draw, spec["footer"])
    out = os.path.join(FRAMES, f"s{idx:02d}{suffix}.png")
    img.save(out)
    print("slide", out, f"(content ends y={y})")
    return out


def draw_agenda_thumbs(img, draw, y, ink):
    from PIL import Image, ImageDraw
    thumbs = [asset("2026-W50-001.jpg"), asset("2026-W50-006.png"),
              asset("2026-W50-008.jpg"), asset("2026-W50-003.png")]
    tw, th, gap = 405, 175, 25
    x = 110
    for p in thumbs:
        assert os.path.isfile(p), f"agenda thumb missing: {p}"
        paste_cover(img, p, (x, y, tw, th))
        ImageDraw.Draw(img).rectangle([x, y, x + tw, y + th], outline=ink, width=2)
        x += tw + gap
    return y + th + 16


def draw_route(draw, y, ink, x0=110, x1=None):
    if x1 is None:
        x1 = W - 110
    f = load_font(27)
    draw.rectangle([x0, y, x1, y + 165], outline=ink, width=3)
    tag = "SCHEMATIC - NOT TO SCALE"
    draw.text((x1 - 16 - draw.textlength(tag, font=f), y + 12), tag, font=f, fill=ACCENT)
    cy = y + 95
    xa, xb = x0 + 110, x1 - 190
    for x, label in [(xa, "MOFFETT"), (xb, "CASTLE")]:
        draw.ellipse([x - 14, cy - 14, x + 14, cy + 14], fill=ACCENT)
        lw = draw.textlength(label, font=f)
        draw.text((x - lw / 2, cy + 24), label, font=f, fill=ink)
    draw.line([(xa + 14, cy), (xb - 14, cy)], fill=ink, width=5)
    mid = "east across the Carquinez Strait"
    draw.text(((x0 + x1 - draw.textlength(mid, font=f)) / 2, cy - 48), mid, font=f, fill=ink)
    return y + 190


def draw_bars(draw, y, ink):
    f_label, f_val = load_font(32), load_font(36)
    metrics = [
        ("Yaw augmentation, peak (x baseline)", 1.0, "20.55x"),
        ("Net propulsive force reduction", 0.11, "up to 11% predicted"),
        ("Startup peak acceleration reduction", 0.137, "13.7% in tests"),
    ]
    x0, x1 = 110, W - 110 - 430
    for label, frac, val in metrics:
        draw.text((x0, y), label, font=f_label, fill=ink)
        y += 46
        draw.rectangle([x0, y, x1, y + 44], outline=ink, width=2)
        draw.rectangle([x0, y, x0 + int((x1 - x0) * frac), y + 44], fill=ACCENT)
        draw.text((x1 + 24, y + 4), val, font=f_val, fill=ink)
        y += 78
    return y + 6


F_LTA = "LTA Research | 2026-12-08"

def img_media(path, credit):
    return dict(kind="image", path=path, credit=credit)


SLIDES = {
    1: dict(kind="title_photo", title=["OPENAIRSHIP WEEKLY", "2026-W50"],
            body=["2026-11-28 to 2026-12-13 (baseline backfill)",
                  "AI-generated research summary",
                  "Run date: 2026-12-13 | Agent: Muse Ember 1.1 Free"],
            footer="AI-generated summary",
            media=img_media(asset("2026-W50-001.jpg"), [])),
    2: dict(kind="agenda_thumbs", title=["AGENDA"],
            body=["8 external research items",
                  "This repository this week + deep dive",
                  "Risks and next week",
                  "History: Haenlein, 13 Dec 1872",
                  "Sources and caveats"],
            footer="2026-W50"),
    3: dict(kind="route", title=["1 - PATHFINDER 1", "TO CASTLE AIRPORT"],
            body=["7 Dec 2026: Moffett Federal Airfield to",
                  "Castle Airport, Merced County, California",
                  "Farthest Pathfinder 1 had flown over land",
                  "Drier air: more lift and fin force"],
            notes=["Route schematic recreated. Video panel (right):"],
            footer=F_LTA,
            media=dict(kind="video_frame", path=None,  # filled in main() from the source clip
                       credit=["Video: Pathfinder 1 in flight —",
                               "LTA Research, 2025 (same airship,",
                               "not the Dec 2026 Castle flight)."])),
    4: dict(title=["2 - SLIPSTREAM RUDDER"],
            body=["All-moving rudder in propeller slipstream",
                  "Yaw augmentation peaks at 20.55x baseline",
                  "Propulsive force: up to 11% reduction",
                  "Tests: yaw at near-zero airspeed",
                  "Closed-loop performance: to be assessed"],
            footer="Aeronautical Journal | 2026-11-30",
            media=dict(kind="slipstream", path=None,
                       credit=["Schematic recreated from the abstract;",
                               "publisher full text unavailable."])),
    5: dict(title=["3 - FUZZY LOGIC", "SLUNG PAYLOAD"],
            body=["Uncrewed airship with slung payload",
                  "Fuzzy logic controller implementation",
                  "Title/metadata only this run",
                  "Abstract not fetched: no extra claims"],
            footer="DSA (Canadian Science Publishing) | 2026-11-28",
            media=dict(kind="fuzzy", path=None,
                       credit=["Schematic recreated from the title;",
                               "publisher site unavailable this run."])),
    6: dict(title=["4 - RL PATH-PLANNING", "(SCOPE B)"],
            body=["Adaptive-interval hierarchical",
                  "reinforcement learning path-planning",
                  "Stratospheric airship (scope B vehicle)",
                  "Open-access journal paper"],
            footer="Drones (MDPI) | 2026-12-10",
            media=img_media(asset("2026-W50-006.png"),
                            ["Fig. 15 — S-H-PPO path-planning results",
                             "(white actual, red dashed subgoals).",
                             "Ouyang et al., Drones 2026, CC BY 4.0",
                             "doi:10.3390/drones10120920"])),
    7: dict(title=["5 - TRAJECTORY TRACKING", "(PREPRINT)"],
            body=["Unified constraint-embedded dynamic",
                  "inversion, multi-envelope tracking",
                  "Nominal and gust trajectory comparisons",
                  "shown in sequence (next image = gust)"],
            footer="arXiv:2612.04255v1 | 2026-12-02"),
    8: dict(title=["6 - STRATOS TOOL"],
            body=["Software for rapid airship transformation",
                  "and optimised shaping",
                  "Architecture + GUI figures from the paper",
                  "shown in sequence (next image = GUI)"],
            footer="SoftwareX (Elsevier) | 2026-12"),
    9: dict(title=["7 - TETHERED DOCKING"],
            body=["Airship dynamics in a tethered",
                  "docking manoeuvre",
                  "Reference-frame diagram from the paper"],
            footer="Aerospace Sci. Tech. | 2026-12",
            media=img_media(asset("2026-W50-010.jpg"),
                            ["Paper figure: body/ground reference",
                             "frames for tethered docking.",
                             "Aerospace Sci. Tech. 2026, CC BY 4.0",
                             "doi:10.1016/j.ast.2026.113305"])),
    10: dict(title=["8 - BATTERY SOC/SOH", "(SCOPE B)"],
             body=["Multi-timescale joint estimation of",
                   "state of charge and state of health",
                   "Stratospheric airship batteries (DAEKF)",
                   "Schematic + results shown in sequence"],
             footer="Chin. J. Aeronautics | 2026-12"),
    11: dict(title=["THIS REPOSITORY", "THIS WEEK"],
             body=["2026-12-08: repository initialised",
                   "2026-12-13: video prompt committed",
                   "2026-12-13: PDF-still rule committed",
                   "This run's files: uncommitted (not counted)"],
             footer="git log | 2026-11-28 to 2026-12-13",
             media=img_media(LZ_RENDER,
                             ["Historical example: LZ 127 Graf",
                              "Zeppelin (repo render), not this",
                              "project's vehicle."])),
    12: dict(kind="bars", title=["DEEP DIVE: SLIPSTREAM", "RUDDER NUMBERS"],
             body=["Recreated from abstract values only"],
             notes=["Bars normalised per metric: lengths not comparable.",
                    "Open-loop evidence: closed-loop still to be assessed."],
             footer="Recreated | Aeronautical Journal 2026-11-30"),
    13: dict(title=["RISKS AND", "NEXT WEEK"],
             body=["Envelope, buoyancy margin, propulsion",
                   "Regulation, material cost, weather",
                   "Helium supply, hangar, envelope ageing",
                   "Certification, thermal control, handling",
                   "Concept phase: scope A/B undecided"],
             footer="checklist.md risks (summary)"),
    14: dict(archival=True, title=["THIS WEEK IN AIRSHIP HISTORY", "13 DEC 1872"],
             body=["Paul Haenlein: first internal-combustion",
                   "engine airship test, at Brunn (Brno)",
                   "Reached 19 km/h; engine ran on coal gas",
                   "from the envelope itself",
                   "Lesson: burning lift gas trades buoyancy",
                   "for thrust — still shapes safety cases"],
             footer_left="AIRSHIP_HISTORY.md (repo calendar)",
             footer="Wikipedia, Airship (Haenlein 1872)",
             media=img_media(asset("2026-W50-013.jpg"),
                             ["Engraving: Ballon von Haenlein.",
                              "Public domain, via Wikimedia",
                              "Commons (File: Luftschiff Haenlein)."])),
    15: dict(title=["SOURCES AND CAVEATS"],
             body=["Pathfinder 1: LTA Research, 2026-12-08",
                   "Slipstream rudder: Aeronaut. J., 2026-11-30",
                   "Fuzzy logic: DSA, 2026-11-28",
                   "RL path-planning: Drones, 2026-12-10",
                   "Tracking: arXiv:2612.04255v1, 2026-12-02",
                   "STRATOS: SoftwareX, 2026-12",
                   "Docking: Aerospace Sci. Tech., 2026-12",
                   "Battery: Chin. J. Aeronautics, 2026-12",
                   "History: Haenlein 1872 (see slide 14)"],
             notes=["Media credits on each slide; full asset manifest",
                    "in sources.json + research/assets.jsonl.",
                    "Caveats: concept phase, nothing certified, scope",
                    "A/B undecided, materials are estimates."],
             footer="Full links in episode notes"),
}

# Two-image slideshow scenes: (first, second) media with per-image credits.
SLIDESHOWS = {
    7: [img_media(asset("2026-W50-003.png"),
                  ["Fig. 2 — 3D trajectory comparison, nominal.",
                   "Liang & Hassanalian, arXiv:2612.04255v1."]),
        img_media(asset("2026-W50-004.png"),
                  ["Fig. 14 — 3D trajectory comparison,",
                   "transient gust test.",
                   "Liang & Hassanalian, arXiv:2612.04255v1."])],
    8: [img_media(asset("2026-W50-008.jpg"),
                  ["Paper figure: STRATOS framework",
                   "(input, SALOME/PyMeshLab, outputs).",
                   "SoftwareX 2026, CC BY 4.0",
                   "doi:10.1016/j.softx.2026.103036"]),
        img_media(asset("2026-W50-009.jpg"),
                  ["Paper figure: STRATOS GUI panels",
                   "(main window, airfoil/fin/wing/output).",
                   "SoftwareX 2026, CC BY 4.0",
                   "doi:10.1016/j.softx.2026.103036"])],
    10: [img_media(asset("2026-W50-011.jpg"),
                   ["Paper figure: stratospheric airship",
                    "energy-storage battery system schematic.",
                    "Chin. J. Aeronautics 2026, CC BY-NC-ND 4.0",
                    "doi:10.1016/j.cja.2026.104173"]),
         img_media(asset("2026-W50-012.jpg"),
                   ["Paper figure: cell voltage difference,",
                    "discharge (a) and charge (b) processes.",
                    "Chin. J. Aeronautics 2026, CC BY-NC-ND 4.0",
                    "doi:10.1016/j.cja.2026.104173"])],
}

# Files copied into episode media/ as the placed-media provenance set.
PLACED_MEDIA = [
    "2026-W50-001.jpg", "2026-W50-003.png", "2026-W50-004.png", "2026-W50-005.mp4",
    "2026-W50-006.png", "2026-W50-008.jpg", "2026-W50-009.jpg", "2026-W50-010.jpg",
    "2026-W50-011.jpg", "2026-W50-012.jpg", "2026-W50-013.jpg",
]

NARRATION = {
    1: "OpenAirship Weekly, week 50. An A I generated research summary, 28 November to 13 December 2026. Run date 13 December 2026, by Muse Ember 1.1 Free.",
    2: "Agenda. Eight external research items, then this repository this week, a deep dive on the slipstream rudder numbers, risks and next week, this week in airship history, and sources and caveats.",
    3: "On the 7th of December 2026, Pathfinder 1 left Moffett Federal Airfield and flew east across the Carquinez Strait to Castle Airport in Merced County, California. It was the farthest the airship had travelled over land to date. In drier air, the crew practised managing humidity effects: denser air increases static lift, and also increases hull and fin aerodynamic force at a given airspeed.",
    4: "An all-moving rudder partly immersed in the propeller slipstream is predicted to give yaw moment augmentation ratios greater than one, peaking at twenty point five five. Net longitudinal propulsive force is predicted to fall by up to eleven percent. Matched scale indoor flight tests against a bow propeller baseline showed yaw manoeuvrability at near zero airspeed, and a thirteen point seven percent reduction in mean peak horizontal acceleration during startup. Closed loop performance still remains to be assessed.",
    5: "A journal paper dated the 28th of November 2026 reports implementing a fuzzy logic controller for an uncrewed airship carrying a slung payload. Title and metadata only were fetched this run, so details beyond the title are not claimed here.",
    6: "An open access journal paper dated the 10th of December 2026 proposes an adaptive interval, hierarchical reinforcement learning, path planning method for a stratospheric airship. This is scope B material: a stratospheric vehicle, not the conventional scope A airship.",
    7: "A preprint dated the 2nd of December 2026 proposes unified, constraint embedded dynamic inversion for multi envelope trajectory tracking of unmanned airships. Its figures compare three dimensional trajectories under the proposed controller against baselines, nominally and in a transient gust test.",
    8: "A December 2026 journal paper describes STRATOS, a software tool for rapid airship transformation and optimised shaping. The paper's own architecture diagram and interface screenshots are shown on screen, under a C C B Y licence. No performance numbers are claimed here.",
    9: "A December 2026 paper in Aerospace Science and Technology studies airship dynamics during a tethered docking manoeuvre. Its reference frame diagram is shown on screen, under a C C B Y licence.",
    10: "A December 2026 Chinese Journal of Aeronautics paper addresses multi time scale joint estimation of battery state of charge and state of health for stratospheric airships, based on the D A E K F method. The system schematic and cell voltage results from the paper are shown on screen.",
    11: "This repository this week, from committed git history only. The repository was initialised on the 8th of December. On the 13th of December, the weekly video generation prompt and the cropped P D F still rule were committed. Research and video working tree files from this run are uncommitted, and are not counted as committed progress.",
    12: "Deep dive: the slipstream rudder numbers, recreated from the abstract. Yaw moment peaks at twenty point five five times the baseline. Predicted net propulsive force falls by up to eleven percent. Startup peak acceleration falls by thirteen point seven percent in tests. Each bar uses its own scale, so lengths are not directly comparable. The authors state closed loop performance remains to be assessed, so treat this as open loop evidence, not a flight ready controller.",
    13: "Risks tracked in the checklist include envelope failure, insufficient buoyancy margin, propulsion failure, regulatory delay, material cost overruns, weather variability, helium supply and cost, hangar infrastructure, envelope ageing, certification uncertainty, thermal and altitude control, and ground handling accidents. Next week, watch the slipstream rudder closed loop question, and progress towards phase four to six tasks.",
    14: "This week in airship history, the 13th of December 1872. Paul Haenlein tested the first airship powered by an internal combustion engine at Brunn, reaching nineteen kilometres per hour. The engine ran on coal gas taken from the envelope itself. Why it matters today: burning lift gas trades buoyancy for propulsion, a safety and mass budget lesson that still shapes our helium baseline and propulsion integration work.",
    15: "Sources in short form are on screen, with full links in the episode notes. Caveats: concept phase, nothing certified, scope A versus B undecided, and materials are estimates, not design allowables.",
}

TITLES = {
    1: "Title - OpenAirship Weekly - 2026-W50 (Pathfinder photo background)",
    2: "Agenda - external items + repo + deep dive + history (media thumbnails)",
    3: "External 1 - Pathfinder 1 Castle Airport flight (2026-12-07) + LTA video panel",
    4: "External 2 - Slipstream rudder (Aeronautical Journal, 2026-11-30) + schematic",
    5: "External 3 - Fuzzy Logic Controller, slung payload (DSA, 2026-11-28) + schematic",
    6: "External 4 - RL path-planning, stratospheric (Drones, 2026-12-10) + Fig.15",
    7: "External 5 - Trajectory tracking, CBDI (arXiv, 2026-12-02) + Figs.2/14 slideshow",
    8: "External 6 - STRATOS tool (SoftwareX, 2026-12) + framework/GUI slideshow",
    9: "External 7 - Tethered docking dynamics (AST, 2026-12) + reference-frame figure",
    10: "External 8 - Battery SOC/SOH, DAEKF (CJA, 2026-12) + schematic/results slideshow",
    11: "This repository this week (committed git history only) + LZ 127 render",
    12: "Deep dive - slipstream rudder numbers (recreated chart)",
    13: "Risks and next week",
    14: "History - Haenlein IC-engine test, 13 Dec 1872 + PD engraving",
    15: "Sources and caveats",
}

VISUALS = {
    1: "title slide frames/s01.png: full-bleed photo asset 2026-W50-001 (LTA Research, Castle Airport) darkened under the title",
    2: "agenda slide frames/s02.png + thumbnail strip (assets 001/006/008/003)",
    3: "slide frames/s03.png + route schematic (recreated, left) + VIDEO panel (right): asset 2026-W50-005, LTA Research 2025 Bay-flight video segment 0:03-0:31 muted (same airship; labelled not the Dec 2026 flight)",
    4: "slide frames/s04.png + recreated slipstream-rudder schematic panel (labelled; publisher full text unavailable, abstract only)",
    5: "slide frames/s05.png + recreated fuzzy-logic/slung-payload schematic panel (labelled; publisher site bot-walled this run)",
    6: "slide frames/s06.png + media panel asset 2026-W50-006 (Drones Fig. 15, CC BY 4.0, credit on screen)",
    7: "slideshow frames/s07.png (asset 003, Fig. 2 nominal) -> frames/s07b.png (asset 004, Fig. 14 gust), crossfade at narration midpoint",
    8: "slideshow frames/s08.png (asset 008, STRATOS framework) -> frames/s08b.png (asset 009, STRATOS GUI panels), both CC BY 4.0",
    9: "slide frames/s09.png + media panel asset 2026-W50-010 (docking reference frames, CC BY 4.0)",
    10: "slideshow frames/s10.png (asset 011, battery system schematic) -> frames/s10b.png (asset 012, cell-voltage results), both CC BY-NC-ND 4.0 shown unmodified",
    11: "slide frames/s11.png + LZ 127 Graf Zeppelin repo render panel (captioned historical example)",
    12: "slide frames/s12.png with recreated bar chart from abstract values (unchanged)",
    13: "generated slide frames/s13.png",
    14: "archival-card slide frames/s14.png + media panel asset 2026-W50-013 (Haenlein engraving, public domain)",
    15: "generated slide frames/s15.png (short source list + media-manifest note)",
}

MEDIA_FILES = {
    1: ["media/2026-W50-001.jpg"],
    2: ["media/2026-W50-001.jpg", "media/2026-W50-006.png", "media/2026-W50-008.jpg", "media/2026-W50-003.png"],
    3: ["media/2026-W50-005.mp4"],
    4: [],
    5: [],
    6: ["media/2026-W50-006.png"],
    7: ["media/2026-W50-003.png", "media/2026-W50-004.png"],
    8: ["media/2026-W50-008.jpg", "media/2026-W50-009.jpg"],
    9: ["media/2026-W50-010.jpg"],
    10: ["media/2026-W50-011.jpg", "media/2026-W50-012.jpg"],
    11: ["examples/LZ127GrafZeppelin/renders/02_side_starboard.png"],
    12: [],
    13: [],
    14: ["media/2026-W50-013.jpg"],
    15: [],
}

MEDIA_CREDIT = {
    1: "Photo: LTA Research (Pathfinder 1 at Castle Airport), via ltaresearch.com update 2026-12-08; local embed, not committed.",
    3: "Video: LTA Research, 'Pathfinder 1: First Flight Over the San Francisco Bay' (YouTube, 2025-10-21), segment 0:03-0:31 muted; same airship as the 2026-12-07 Castle flight — B-roll, not footage of that flight. Local embed with credit, not committed/published.",
    4: "No media embedded: publisher full text unavailable (abstract only); schematic recreated and labelled on screen.",
    5: "No media embedded: publisher site returned a bot-check page this run (CC BY OA PDF recorded in sources.json); schematic recreated and labelled on screen.",
    6: "Figure: Ouyang et al., Drones (MDPI) 2026, Fig. 15, CC BY 4.0, doi:10.3390/drones10120920.",
    7: "Figures: Liang & Hassanalian, arXiv:2612.04255v1, Figs. 2 and 14; local embed with credit per owner direction 2026-12-15, not committed/published.",
    8: "Figures: STRATOS authors, SoftwareX (Elsevier) 2026, CC BY 4.0, doi:10.1016/j.softx.2026.103036 (Elsevier CDN gr1/gr4 _lrg).",
    9: "Figure: Aerospace Science and Technology (Elsevier) 2026, doi:10.1016/j.ast.2026.113305, CC BY 4.0 (Elsevier CDN gr1 _lrg).",
    10: "Figures: Chinese Journal of Aeronautics (Elsevier) 2026, doi:10.1016/j.cja.2026.104173, CC BY-NC-ND 4.0 (Elsevier CDN gr1/gr2 _lrg), shown unmodified, local non-commercial embed.",
    11: "Image: historical example LZ 127 Graf Zeppelin, repo render examples/LZ127GrafZeppelin/renders/02_side_starboard.png (captioned on screen).",
    14: "Image: 'Ballon von Haenlein' engraving, public domain via Wikimedia Commons File:Luftschiff Haenlein.jpg.",
}

SOURCE_IDS = {
    1: [], 2: [],
    3: ["url:ltaresearch.com/updates/pathfinder-1-flies-inland-to-castle-airport"],
    4: ["doi:10.1017/aer.2026.10276"],
    5: ["doi:10.1139/dsa-2026-0037"],
    6: ["doi:10.3390/drones10120920"],
    7: ["arxiv:2612.04255"],
    8: ["doi:10.1016/j.softx.2026.103036"],
    9: ["doi:10.1016/j.ast.2026.113305"],
    10: ["doi:10.1016/j.cja.2026.104173"],
    11: [], 12: ["doi:10.1017/aer.2026.10276"],
    13: [],
    14: ["history:haenlein-1872-12-13"],
    15: [],
}


def write_json_docs():
    scenes = []
    for i in range(1, 16):
        entry = {
            "id": f"s{i}", "title": TITLES[i], "narration": NARRATION[i],
            "visual": VISUALS[i], "source_ids": SOURCE_IDS[i],
            "wav": [f"audio/s{i:02d}.wav"],
            "media_files": MEDIA_FILES[i],
            "media_credit": MEDIA_CREDIT.get(i, ""),
        }
        if i in SLIDESHOWS:
            entry["slideshow_frames"] = [f"frames/s{i:02d}.png", f"frames/s{i:02d}b.png"]
        if i == 3:
            entry["video_panel"] = {
                "file": "media/2026-W50-005.mp4",
                "source_start_s": VIDEO_TRIM[0], "source_end_s": VIDEO_TRIM[1],
                "rect_px": list(VIDEO_PANEL), "muted": True,
                "label": "LTA Research video, 2025 flight of the same airship (not the 2026-12-07 Castle flight)",
            }
        scenes.append(entry)
    with open(os.path.join(BASE, "scenes.json"), "w") as f:
        json.dump(scenes, f, indent=2, ensure_ascii=False)
        f.write("\n")
    common = {"date_accessed": "2026-12-13", "access_basis": "Fetched this run (research run 2026-12-13); see research/2026-W50.md digest"}
    media_note = ("Media harvest 2026-12-15 (media-first rebuild, owner direction): "
                  "figures/video below were downloaded and inspected 2026-12-15; see research/assets.jsonl 2026-W50-005..013")
    sources = [
        {"id": "url:ltaresearch.com/updates/pathfinder-1-flies-inland-to-castle-airport",
         "title": "Pathfinder 1 Flies Inland to Castle Airport", "publisher": "LTA Research",
         "date": "2026-12-08 (flight 2026-12-07)",
         "url": "https://ltaresearch.com/updates/pathfinder-1-flies-inland-to-castle-airport",
         **common, "access_basis": "Primary operator flight-test report, full text fetched 2026-12-13",
         "why_it_matters": "Farthest Pathfinder 1 overland flight to date (Moffett to Castle Airport across the Carquinez Strait); humidity/lift handling in drier air.",
         "asset_ids": ["2026-W50-001", "2026-W50-005"], "media_accessed": "2026-12-15",
         "rights_status": "001 link-only photo — local embed (title background/agenda thumb) with credit, not committed; 005 link-only video — muted local embed s03 segment 0:03-0:31 with credit+true-date label, not committed/published",
         "license": "unknown - website photo/video, no licence stated",
         "media_note": media_note + ". Video: LTA Research YouTube bMwrjb51lnI (2025-10-21), same airship, NOT footage of the 2026-12-07 flight; downloaded with yt-dlp 2026.12.12 (temp-dir binary)."},
        {"id": "doi:10.1017/aer.2026.10276",
         "title": "Slipstream rudder configuration for airships: design, interference analysis, and flight validation",
         "publisher": "The Aeronautical Journal (Cambridge)", "date": "2026-11-30",
         "url": "https://doi.org/10.1017/aer.2026.10276", **common,
         "access_basis": "Peer-reviewed; abstract fetched via Crossref 2026-12-13",
         "why_it_matters": "Yaw augmentation >1 (peak 20.55), up to 11% predicted net propulsive force reduction, near-zero-airspeed yaw in tests; closed-loop unassessed. Deep-dive chart recreated from these abstract values.",
         "asset_ids": [], "rights_status": "n/a (no figure embedded; s04 schematic recreated and labelled — publisher full text purchase unavailable 2026-12-15, abstract page only)"},
        {"id": "doi:10.1139/dsa-2026-0037",
         "title": "Implementation of a Fuzzy Logic Controller for an Uncrewed Airship with a Slung Payload",
         "publisher": "Canadian Science Publishing (DSA)", "date": "2026-11-28",
         "url": "https://doi.org/10.1139/dsa-2026-0037", **common,
         "access_basis": "Peer-reviewed; title/metadata via OpenAlex, abstract not fetched this run",
         "why_it_matters": "Control of uncrewed airship with slung payload (T3.2); title-level evidence only in this episode.",
         "asset_ids": [], "rights_status": "n/a (no figure embedded; s05 schematic recreated and labelled — publisher PDF/HTML returned Cloudflare bot-check 2026-12-15 despite CC BY gold OA via Semantic Scholar; retry next run)"},
        {"id": "doi:10.3390/drones10120920",
         "title": "Adaptive-Interval Hierarchical Reinforcement Learning Path-Planning Method for Stratospheric Airship",
         "publisher": "Drones (MDPI)", "date": "2026-12-10",
         "url": "https://doi.org/10.3390/drones10120920", **common,
         "access_basis": "Peer-reviewed open access; title/metadata via Crossref + OpenAlex",
         "why_it_matters": "Scope B (stratospheric) guidance/path-planning input (T3.2); not merged into scope A design.",
         "asset_ids": ["2026-W50-006", "2026-W50-007"], "media_accessed": "2026-12-15",
         "rights_status": "cleared-to-commit (CC BY 4.0, Crossref vor + PDF p.1; 006 shown s06, 007 agenda/slide candidate)",
         "license": "CC BY 4.0", "media_note": media_note},
        {"id": "arxiv:2612.04255",
         "title": "Unified Constraint-Embedded Dynamic Inversion for Multi-Envelope Trajectory Tracking of Unmanned Airships",
         "publisher": "arXiv", "date": "2026-12-02",
         "url": "https://arxiv.org/abs/2612.04255v1", **common,
         "access_basis": "Preprint; abstract via arXiv API; figure captions/URLs observed in arXiv HTML 2026-12-13",
         "why_it_matters": "Multi-envelope trajectory tracking (T3.2/T2.4) with nominal vs gust comparisons (Fig.2/Fig.14 captions).",
         "asset_ids": ["2026-W50-002", "2026-W50-003", "2026-W50-004"], "media_accessed": "2026-12-15",
         "rights_status": "link-only (Figs. 2/14 shown in local episode slideshow s07 with credit per owner direction 2026-12-15; not committed/published; Fig. 1 not placed)",
         "license": "unknown - arXiv licence unconfirmed", "media_note": media_note},
        {"id": "doi:10.1016/j.softx.2026.103036",
         "title": "STRATOS: Software-based tool for rapid airship transformation & optimized shaping",
         "publisher": "SoftwareX (Elsevier)", "date": "2026-12",
         "url": "https://doi.org/10.1016/j.softx.2026.103036", **common,
         "access_basis": "Peer-reviewed; title/metadata only (Crossref carries no abstract). Media harvest 2026-12-15 also retrieved the abstract via OpenAlex (open-source Python framework; SALOME/PyMeshLab/potential-flow outputs as labelled in Fig. gr1).",
         "why_it_matters": "Rapid shaping/optimisation tool relevant to hull geometry/CAD/simulation (T1.3, T4.1, T4.2); no performance numbers claimed.",
         "asset_ids": ["2026-W50-008", "2026-W50-009"], "media_accessed": "2026-12-15",
         "rights_status": "cleared-to-commit (CC BY 4.0 vor per Crossref; gr1 framework + gr4 GUI shown s08 slideshow)",
         "license": "CC BY 4.0", "media_note": media_note + ". ScienceDirect PDF bot-walled; figures taken from publisher CDN ars.els-cdn.com 1-s2.0-S2352711026005273-gr1/gr4_lrg.jpg and inspected; paper caption text not retrieved, on-screen captions are descriptive/in-image labels only."},
        {"id": "doi:10.1016/j.ast.2026.113305",
         "title": "Airship dynamics in a tethered docking maneuver",
         "publisher": "Aerospace Science and Technology (Elsevier)", "date": "2026-12",
         "url": "https://doi.org/10.1016/j.ast.2026.113305", **common,
         "access_basis": "Peer-reviewed; title/metadata only (Crossref carries no abstract)",
         "why_it_matters": "Docking/mooring dynamics (T3.5, T2.4); no details beyond the title/figure are claimed in narration.",
         "asset_ids": ["2026-W50-010"], "media_accessed": "2026-12-15",
         "rights_status": "cleared-to-commit (CC BY 4.0 vor per Crossref; gr1 reference-frame diagram shown s09)",
         "license": "CC BY 4.0", "media_note": media_note + ". Publisher CDN 1-s2.0-S1270963826016834-gr1_lrg.jpg inspected; caption descriptive from in-image labels."},
        {"id": "doi:10.1016/j.cja.2026.104173",
         "title": "Multi-time scale joint estimation of SOC-SOH for stratospheric airship energy storage battery systems based on DAEKF",
         "publisher": "Chinese Journal of Aeronautics (Elsevier)", "date": "2026-12",
         "url": "https://doi.org/10.1016/j.cja.2026.104173", **common,
         "access_basis": "Peer-reviewed; title/metadata only this run. Media harvest 2026-12-15 retrieved abstract via OpenAlex (parameter inconsistency + ground-station transmission constraints).",
         "why_it_matters": "Scope B battery state estimation (T3.1); method named DAEKF in title.",
         "asset_ids": ["2026-W50-011", "2026-W50-012"], "media_accessed": "2026-12-15",
         "rights_status": "cleared-to-commit licence is CC BY-NC-ND 4.0 (Crossref vor): figures shown unmodified in s10 slideshow, local non-commercial episode only — do not commit/publish without re-check",
         "license": "CC BY-NC-ND 4.0", "media_note": media_note + ". Publisher CDN 1-s2.0-S100093612600110X-gr1/gr2_lrg.jpg inspected; captions descriptive/in-image only."},
        {"id": "history:haenlein-1872-12-13", "type": "history", "historical_date": "1872-12-13",
         "title": "Paul Haenlein tests first internal-combustion-engine airship at Brunn",
         "publisher": "Repository calendar AIRSHIP_HISTORY.md; Wikipedia, Airship (history)",
         "date": "1872-12-13",
         "url": "https://en.wikipedia.org/wiki/Airship",
         "date_accessed": "2026-12-14",
         "access_basis": "Repo calendar row (DOY 347) opened 2026-12-14; IC-engine/coal-gas fact cross-checked on Wikipedia Airship 19th-century section opened 2026-12-14. Exact day/place/speed (13 Dec, Brunn, 19 km/h) per repo calendar.",
         "why_it_matters": "Burning envelope coal gas for thrust trades buoyancy for propulsion - enduring safety/mass lesson for propulsion integration (T1.2/T3.1) and the helium baseline safety case.",
         "asset_ids": ["2026-W50-013"], "media_accessed": "2026-12-15",
         "rights_status": "cleared-to-commit (public domain engraving via Wikimedia Commons; shown s14 with credit)",
         "license": "Public domain"},
    ]
    with open(os.path.join(BASE, "sources.json"), "w") as f:
        json.dump(sources, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"wrote scenes.json (15 scenes) and sources.json ({len(sources)} entries)")


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_format", path], capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


def fmt_srt(t):
    h, m, s = int(t // 3600), int((t % 3600) // 60), t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def fmt_ass(t):
    h, m, s = int(t // 3600), int((t % 3600) // 60), t % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


def run(cmd):
    print("+", " ".join(cmd[:6]), "..." if len(cmd) > 6 else "")
    subprocess.run(cmd, check=True)


def zoompan_filter(frames, fade_in=True, fade_out_st=None, zoom=True):
    zexpr = "'min(1+0.0009*on,1.08)'" if zoom else "1"
    f = (f"zoompan=z={zexpr}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
         f":d={frames}:s=1920x1080:fps=30")
    if fade_in:
        f += ",fade=t=in:st=0:d=0.4"
    if fade_out_st is not None:
        f += f",fade=t=out:st={fade_out_st:.3f}:d=0.4"
    return f + ",format=yuv420p"


def build_clip(i, dur):
    """Build clips/cXX.mp4 for scene i (still / slideshow / video panel)."""
    frames = round(dur * 30)
    wav = os.path.join(AUDIO, f"s{i:02d}.wav")
    out = os.path.join(CLIPS, f"c{i:02d}.mp4")
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30",
           "-c:a", "aac", "-b:a", "160k"]
    if i == 3:
        # still slide (with video-frame panel) + muted trimmed source video overlay
        x, y, w, h = VIDEO_PANEL
        vf = (f"[0:v]{zoompan_filter(frames, zoom=False)}[base];"
              f"[1:v]trim=start={VIDEO_TRIM[0]}:end={VIDEO_TRIM[1]},setpts=PTS-STARTPTS,"
              f"fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
              f"tpad=stop_mode=clone:stop_duration=30,trim=end_frame={frames},format=yuv420p[vp];"
              f"[base][vp]overlay={x}:{y}:shortest=0,fade=t=out:st={dur - 0.4:.3f}:d=0.4[v]")
        run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(FRAMES, "s03.png"),
             "-i", VIDEO_SRC_MP4, "-i", wav,
             "-filter_complex", vf, "-map", "[v]", "-map", "2:a",
             "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
    elif i in SLIDESHOWS:
        # xfade at midpoint: sub-clip frame counts absorb the 0.8 s transition
        trans = 24
        f1 = frames // 2 + trans // 2
        f2 = frames - f1 + trans
        mid = dur / 2
        vf = (f"[0:v]{zoompan_filter(f1, fade_in=True)}[s1];"
              f"[1:v]{zoompan_filter(f2, fade_in=False)}[s2];"
              f"[s1][s2]xfade=transition=fade:duration=0.8:offset={mid - 0.4:.3f},"
              f"fade=t=out:st={dur - 0.4:.3f}:d=0.4[v]")
        run(["ffmpeg", "-y", "-v", "error",
             "-i", os.path.join(FRAMES, f"s{i:02d}.png"),
             "-i", os.path.join(FRAMES, f"s{i:02d}b.png"), "-i", wav,
             "-filter_complex", vf, "-map", "[v]", "-map", "2:a",
             "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
    else:
        vf = f"[0:v]{zoompan_filter(frames, fade_out_st=dur - 0.4)}[v]"
        run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(FRAMES, f"s{i:02d}.png"),
             "-i", wav, "-filter_complex", vf, "-map", "[v]", "-map", "1:a",
             "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
    return out


def assemble(durations):
    os.makedirs(CLIPS, exist_ok=True)
    clips = [build_clip(i, durations[i]) for i in range(1, 16)]
    concat_list = os.path.join(CLIPS, "concat.txt")
    with open(concat_list, "w") as f:
        for c in clips:
            f.write(f"file '{c}'\n")
    raw = os.path.join(BASE, "raw-concat.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", concat_list,
         "-c", "copy", raw])
    # loudnorm pass 1 (measure)
    out = subprocess.run(
        ["ffmpeg", "-i", raw, "-vn", "-af", "loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = re.search(r"\{\s*\"input_i\".*?\}", out.stderr, re.S)
    meas = json.loads(m.group(0))
    print("loudnorm measured:", meas)
    # pass 2: linear loudnorm + burned ASS subtitles + final encode
    final = os.path.join(BASE, "openairship-weekly-2026-W50.mp4")
    ln = (f"loudnorm=I=-14:TP=-1.8:LRA=11:measured_I={meas['input_i']}:"
          f"measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
          f"measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
    ass_rel = os.path.join(BASE, "subtitles.ass").replace("\\", "/").replace(":", "\\:")
    # -ac 2: Piper wavs are mono; deliverable is a stereo stream (dual-mono upmix)
    run(["ffmpeg", "-y", "-v", "error", "-i", raw,
         "-vf", f"subtitles='{ass_rel}'", "-af", ln,
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ac", "2",
         "-movflags", "+faststart", final])
    total = sum(durations.values())
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{total * 0.25:.2f}", "-i", final,
         "-frames:v", "1", os.path.join(BASE, "thumbnail.png")])
    print(f"assembled {final} (narration total {total:.2f}s); thumbnail at 25%")
    return meas


def prepare_media_and_frames():
    os.makedirs(FRAMES, exist_ok=True)
    os.makedirs(MEDIA_DIR, exist_ok=True)
    for name in PLACED_MEDIA:
        src = asset(name)
        assert os.path.isfile(src), f"placed media missing (run fetch_assets / copy video): {src}"
        shutil.copy2(src, os.path.join(MEDIA_DIR, name))
    assert os.path.isfile(LZ_RENDER), f"LZ render missing: {LZ_RENDER}"
    # representative video still for the s03 slide panel (clip overlays motion)
    assert os.path.isfile(VIDEO_SRC_MP4), f"video asset missing: {VIDEO_SRC_MP4}"
    frame_jpg = os.path.join(MEDIA_DIR, "2026-W50-005-frame.jpg")
    run(["ffmpeg", "-y", "-v", "error", "-ss", "12", "-i", VIDEO_SRC_MP4,
         "-frames:v", "1", "-q:v", "2", frame_jpg])
    SLIDES[3]["media"] = dict(SLIDES[3]["media"], path=frame_jpg)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--assemble", action="store_true",
                    help="also build per-scene clips, concat, loudnorm pass and final MP4")
    args = ap.parse_args()
    if not os.path.isfile(FONT_PATH):
        sys.exit(f"font missing: {FONT_PATH}")
    if not os.path.isfile(MODEL):
        sys.exit(f"piper model missing: {MODEL}")
    os.makedirs(AUDIO, exist_ok=True)
    prepare_media_and_frames()
    write_json_docs()
    for i in range(1, 16):
        if i in SLIDESHOWS:
            render_slide(i, SLIDES[i], media_override=SLIDESHOWS[i][0])
            render_slide(i, SLIDES[i], suffix="b", media_override=SLIDESHOWS[i][1])
        else:
            render_slide(i, SLIDES[i])
    durations, cues = {}, []
    t_cursor = 0.0
    for i in range(1, 16):
        txt_path = os.path.join(AUDIO, f"s{i:02d}.txt")
        wav_path = os.path.join(AUDIO, f"s{i:02d}.wav")
        old_txt = None
        if os.path.isfile(txt_path):
            with open(txt_path) as f:
                old_txt = f.read()
        with open(txt_path, "w") as f:
            f.write(NARRATION[i] + "\n")
        if (os.path.isfile(wav_path) and os.path.getsize(wav_path) > 0
                and old_txt == NARRATION[i] + "\n"):
            print(f"s{i:02d}: reusing existing wav (narration unchanged)")
        else:
            subprocess.run(["piper", "-m", MODEL, "-i", txt_path, "-f", wav_path,
                            "--length-scale", "1.05", "--sentence-silence", "0.35"],
                           check=True, capture_output=True, text=True)
        dur = probe_duration(wav_path)
        durations[i] = dur
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", NARRATION[i]) if s.strip()]
        total_chars = sum(len(s) for s in sentences) or 1
        t = t_cursor
        for s in sentences:
            seg = dur * len(s) / total_chars
            cues.append((t, t + seg, s))
            t += seg
        t_cursor += dur
        print(f"s{i:02d}: {dur:.2f}s  sentences={len(sentences)}  chars={total_chars}")
    print(f"TOTAL narration: {t_cursor:.2f}s ({t_cursor/60:.2f} min)")
    with open(os.path.join(BASE, "subtitles.srt"), "w") as f:
        for n, (a, b, text) in enumerate(cues, 1):
            f.write(f"{n}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{text}\n\n")
    ass_header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,Nimbus Mono PS,30,&H00FFFFFF,&H000000FF,&H00000000,&HC0000000,"
        "-1,0,0,0,100,100,0,0,1,2,1,2,60,60,115,1\n\n[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    with open(os.path.join(BASE, "subtitles.ass"), "w") as f:
        f.write(ass_header)
        for a, b, text in cues:
            clean = text.replace("\\", "").replace("{", "").replace("}", "")
            f.write(f"Dialogue: 0,{fmt_ass(a)},{fmt_ass(b)},Default,,0,0,0,,{clean}\n")
    with open(os.path.join(AUDIO, "durations.json"), "w") as f:
        json.dump({f"s{i:02d}": durations[i] for i in durations}, f, indent=2)
    print("wrote subtitles.srt, subtitles.ass, audio/durations.json")
    if args.assemble:
        assemble(durations)


if __name__ == "__main__":
    main()
