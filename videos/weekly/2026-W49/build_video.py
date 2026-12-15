#!/usr/bin/env python3
"""Build OpenAirship Weekly 2026-W49 slides, narration, subtitles and
(with --assemble) scene clips + final MP4. Media-first per VIDEOGENERATION.md.

Window 2026-11-30..2026-12-06 (ISO W49). Run 2026-12-15 by owner request.
Overlap disclosure: the W50 episode was a baseline backfill covering
2026-11-28..12-13, so slipstream-rudder (2026-11-30) and CBDI (2026-12-02)
items here were first reported there; this episode covers the W49-dated
items and says so in sources.json/README.md. Pontryagin guidance paper is
new this run (closed access; publisher-CDN figures gr1/gr2/gr4 inspected,
link-only local embed with credit). No video B-roll was obtainable for
this week's paper-only items (Tier-1 operator pages had no W49 posts).

Font: Nimbus Mono PS Bold (OTF), Pillow-usable equivalent of Courier 10
Pitch Bold (fc-match resolves to Type1 .pfb). TTS: Piper en_US-amy-medium.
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
ASSETS49 = os.path.join(REPO, "research", "assets-local", "2026-W49")
ASSETS50 = os.path.join(REPO, "research", "assets-local", "2026-W50")
LZ_HERO = os.path.join(REPO, "examples", "LZ127GrafZeppelin", "renders", "01_hero.png")
LZ_SIDE = os.path.join(REPO, "examples", "LZ127GrafZeppelin", "renders", "02_side_starboard.png")
FONT_PATH = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"
MODEL = os.path.expanduser("~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx")
W, H = 1920, 1080
BG = (14, 48, 78)
INK = (245, 245, 240)
ACCENT = (255, 199, 64)
ARCH_BG = (240, 234, 210)
ARCH_INK = (42, 36, 24)
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 1060, 238, 780, 545
WEEK_LABEL = "OpenAirship Weekly 2026-W49 | 2026-11-30 to 2026-12-06"


def a49(name):
    return os.path.join(ASSETS49, name)


def a50(name):
    return os.path.join(ASSETS50, name)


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
    draw.text((80, 1002), WEEK_LABEL, font=f, fill=INK)
    tw = draw.textlength(right_text, font=f)
    assert tw <= 900, f"footer overflow ({tw:.0f}px): {right_text}"
    draw.text((W - 80 - tw, 1002), right_text, font=f, fill=ACCENT)


def paste_contain(img, path, box, backing=(255, 255, 255), border=INK):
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
    from PIL import Image
    x, y, w, h = box
    im = Image.open(path).convert("RGB")
    scale = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)))
    left, top = (im.width - w) // 2, (im.height - h) // 2
    img.paste(im.crop((left, top, left + w, top + h)), (x, y))


def draw_slipstream_panel(draw, ink):
    """Recreated side-view schematic (same panel as W50 s04)."""
    x0, y0, x1, y1 = PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H
    draw.rectangle([x0, y0, x1, y1], outline=ink, width=3)
    f = load_font(27)
    tag = "SCHEMATIC - RECREATED"
    draw.text((x1 - 20 - draw.textlength(tag, font=f), y0 + 14), tag, font=f, fill=ACCENT)
    draw.ellipse([1350, 345, 1800, 480], outline=ink, width=5)
    draw.text((1485, 395), "ENVELOPE", font=f, fill=ink)
    draw.rectangle([1500, 485, 1620, 520], outline=ink, width=4)
    draw.polygon([(1360, 380), (1260, 300), (1265, 385)], outline=ink, width=4)
    draw.polygon([(1360, 445), (1260, 525), (1265, 440)], outline=ink, width=4)
    draw.ellipse([1218, 320, 1242, 505], outline=ACCENT, width=5)
    draw.text((1120, 285), "PROPELLER", font=f, fill=ACCENT)
    for ly in (375, 412, 449):
        draw.line([(1218, ly), (1100, ly)], fill=ACCENT, width=4)
        draw.polygon([(1100, ly - 8), (1100, ly + 8), (1082, ly)], fill=ACCENT)
    draw.text((1370, 550), "SLIPSTREAM", font=f, fill=ACCENT)
    draw.polygon([(1105, 355), (1075, 405), (1075, 475), (1105, 455)], fill=ACCENT)
    draw.text((1075, 525), "RUDDER", font=f, fill=ink)
    draw.text((1075, 620), "yaw authority at", font=f, fill=ink)
    draw.text((1075, 653), "near-zero airspeed", font=f, fill=ink)
    return y1


def draw_media_panel(img, draw, media, ink):
    f = load_font(25)
    if media["kind"] == "image":
        assert os.path.isfile(media["path"]), f"media missing: {media['path']}"
        bottom = paste_contain(img, media["path"], (PANEL_X, PANEL_Y, PANEL_W, PANEL_H))
    elif media["kind"] == "slipstream":
        bottom = draw_slipstream_panel(draw, ink)
    else:
        raise ValueError(media["kind"])
    y = bottom + 14
    for block in media["credit"]:
        for wl in wrap(draw, block, f, PANEL_W):
            assert y < 965, f"credit overflow at y={y}: {block}"
            draw.text((PANEL_X, y), wl, font=f, fill=ACCENT if ink == INK else ink)
            y += 34
        y += 4
    return y


def draw_agenda_thumbs(img, draw, y, ink):
    from PIL import ImageDraw
    thumbs = [a49("2026-W49-001.jpg"), a50("2026-W50-003.png"), a49("2026-W49-004.jpg")]
    tw, th, gap = 540, 200, 30
    x = 110
    for p in thumbs:
        assert os.path.isfile(p), f"agenda thumb missing: {p}"
        paste_cover(img, p, (x, y, tw, th))
        ImageDraw.Draw(img).rectangle([x, y, x + tw, y + th], outline=ink, width=2)
        x += tw + gap
    return y + th + 16


def render_slide(idx, spec, suffix="", media_override=None):
    from PIL import Image, ImageDraw
    media = media_override if media_override is not None else spec.get("media")
    archival = spec.get("archival", False)
    kind = spec.get("kind", "")
    img = Image.new("RGB", (W, H), ARCH_BG if archival else BG)
    draw = ImageDraw.Draw(img)
    ink = ARCH_INK if archival else INK
    has_media = media is not None
    text_x = 110
    text_w = 900 if has_media else W - 200
    body_font = load_font(36) if has_media else load_font(38)

    if kind == "title_photo":
        paste_cover(img, media["path"], (0, 0, W, H))
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 178))
        img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
        draw = ImageDraw.Draw(img)
        y = 290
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
        draw_center(draw, text_x + text_w // 2 if has_media else W // 2, y, line, load_font(54),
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
    for note in spec.get("notes", []):
        for wl in wrap(draw, note, load_font(30), text_w):
            draw.text((text_x, y), wl, font=load_font(30), fill=ACCENT if not archival else ARCH_INK)
            y += 44
        y += 6
    if kind == "agenda_thumbs":
        y = draw_agenda_thumbs(img, draw, y, ink)
    if has_media:
        draw_media_panel(img, draw, media, ink)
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


def img_media(path, credit):
    return dict(kind="image", path=path, credit=credit)


SLIPSTREAM_NARRATION = ("An all-moving rudder partly immersed in the propeller slipstream is predicted to give yaw moment "
    "augmentation ratios greater than one, peaking at twenty point five five. Net longitudinal propulsive force is "
    "predicted to fall by up to eleven percent. Matched scale indoor flight tests against a bow propeller baseline "
    "showed yaw manoeuvrability at near zero airspeed, and a thirteen point seven percent reduction in mean peak "
    "horizontal acceleration during startup. Closed loop performance still remains to be assessed.")
CBDI_NARRATION = ("A preprint dated the 2nd of December 2026 proposes unified, constraint embedded dynamic inversion "
    "for multi envelope trajectory tracking of unmanned airships. Its figures compare three dimensional trajectories "
    "under the proposed controller against baselines, nominally and in a transient gust test.")

SLIDES = {
    1: dict(kind="title_photo", title=["OPENAIRSHIP WEEKLY", "2026-W49"],
            body=["2026-11-30 to 2026-12-06",
                  "AI-generated research summary",
                  "Run date: 2026-12-15 | Agent: Muse Ember 1.1 Free",
                  "Background: historical example LZ 127 (repo render)"],
            footer="AI-generated summary",
            media=img_media(LZ_HERO, [])),
    2: dict(kind="agenda_thumbs", title=["AGENDA"],
            body=["3 external research items",
                  "This repository this week + deep dive",
                  "Risks and next week",
                  "History: Meusnier, Dec 1783",
                  "Sources and caveats"],
            footer="2026-W49"),
    3: dict(title=["1 - SLIPSTREAM RUDDER"],
            body=["All-moving rudder in propeller slipstream",
                  "Yaw augmentation peaks at 20.55x baseline",
                  "Propulsive force: up to 11% reduction",
                  "Tests: yaw at near-zero airspeed",
                  "Closed-loop performance: to be assessed"],
            footer="Aeronautical Journal | 2026-11-30",
            media=dict(kind="slipstream", path=None,
                       credit=["Schematic recreated from the abstract;",
                               "publisher full text unavailable."])),
    4: dict(title=["2 - TRAJECTORY TRACKING", "(PREPRINT)"],
            body=["Unified constraint-embedded dynamic",
                  "inversion, multi-envelope tracking",
                  "Nominal and gust trajectory comparisons",
                  "shown in sequence (next image = gust)"],
            footer="arXiv:2612.04255v1 | 2026-12-02"),
    5: dict(title=["3 - DIFFERENTIAL-THRUST", "TURNING GUIDANCE"],
            body=["Guidance for turning a stratospheric",
                  "airship by differential thrust (T1/T2)",
                  "Pontryagin maximum-principle method",
                  "Trajectories Tra0-Tra4 compared on screen",
                  "Scope B; title/figures only this run"],
            footer="Adv. Space Research | 2026-12"),
    6: dict(title=["THIS REPOSITORY", "THIS WEEK"],
            body=["No commits 30 Nov - 6 Dec 2026",
                  "Repository initialised 8 Dec (after)",
                  "W50 baseline backfill: 13 Dec (not counted)",
                  "Checklist movement: none this window"],
            footer="git log | 2026-11-30 to 2026-12-06",
            media=img_media(LZ_SIDE,
                            ["Historical example: LZ 127 Graf",
                             "Zeppelin (repo render), not this",
                             "project's vehicle."])),
    7: dict(title=["DEEP DIVE: TURNING", "HEADING HISTORIES"],
            body=["Heading histories, 0-4500 s (paper fig.)",
                  "Tra0 peaks near 40 deg at ~2700 s",
                  "Others step via ~28 deg, ~15 deg",
                  "Proposed variant: not claimed (no caption)",
                  "Descriptive reading of the plot only"],
            footer="Paper figure | Adv. Space Research 2026-12",
            media=img_media(a49("2026-W49-003.jpg"),
                            ["Paper figure: heading angle vs time,",
                             "trajectories Tra0-Tra4.",
                             "Yao et al., Adv. Space Research 2026"])),
    8: dict(title=["RISKS AND", "NEXT WEEK"],
            body=["Envelope, buoyancy margin, propulsion",
                  "Regulation, material cost, weather",
                  "Helium supply, hangar, envelope ageing",
                  "Certification, thermal control, handling",
                  "Concept phase: scope A/B undecided"],
            footer="checklist.md risks (summary)"),
    9: dict(archival=True, title=["THIS WEEK IN AIRSHIP HISTORY", "3 DEC 1783"],
            body=["Meusnier reads memoir on equilibrium",
                  "of aerostatic machines to the Academy",
                  "Design: 84 m envelope, inner ballonet,",
                  "3 propellers, boat gondola, rudder",
                  "Lesson: trim + streamlined hull + aft",
                  "propulsion still our baseline shape"],
            footer_left="AIRSHIP_HISTORY.md (repo calendar)",
            footer="Encyclopaedia / Sci. Biography; Wikipedia",
            media=img_media(a49("2026-W49-004.jpg"),
                            ["Meusnier's dirigible design.",
                             "Public domain, via Wikimedia",
                             "Commons (Meusnier de La Place)."])),
    10: dict(title=["SOURCES AND CAVEATS"],
             body=["Slipstream rudder: Aeronaut. J., 2026-11-30",
                   "Tracking: arXiv:2612.04255v1, 2026-12-02",
                   "Turning guidance: Adv. Space Res., 2026-12",
                   "History: Meusnier, Dec 1783 (slide 9)",
                   "Repo: git log (no commits this window)"],
             notes=["Items 1-2 first reported in W50 baseline;",
                    "media credits on each slide.",
                    "Caveats: concept phase, nothing certified,",
                    "scope A/B undecided; estimates only."],
             footer="Full links in episode notes"),
}

SLIDESHOWS = {
    4: [img_media(a50("2026-W50-003.png"),
                  ["Fig. 2 - 3D trajectory comparison, nominal.",
                   "Liang & Hassanalian, arXiv:2612.04255v1."]),
        img_media(a50("2026-W50-004.png"),
                  ["Fig. 14 - 3D trajectory comparison,",
                   "transient gust test.",
                   "Liang & Hassanalian, arXiv:2612.04255v1."])],
    5: [img_media(a49("2026-W49-001.jpg"),
                  ["Paper figure: differential-thrust",
                   "turning schematic (thrusters T1/T2).",
                   "Yao et al., Adv. Space Research 2026"]),
        img_media(a49("2026-W49-002.jpg"),
                  ["Paper figure: trajectory comparison,",
                   "Tra0-Tra4 (x/y in km).",
                   "Yao et al., Adv. Space Research 2026"])],
}

PLACED_MEDIA = [
    ("2026-W49-001.jpg", ASSETS49), ("2026-W49-002.jpg", ASSETS49),
    ("2026-W49-003.jpg", ASSETS49), ("2026-W49-004.jpg", ASSETS49),
    ("2026-W50-003.png", ASSETS50), ("2026-W50-004.png", ASSETS50),
]

NARRATION = {
    1: "OpenAirship Weekly, week 49. An A I generated research summary, 30 November to 6 December 2026. Run date 15 December 2026, by Muse Ember 1.1 Free.",
    2: "Agenda. Three external research items, then this repository this week, a deep dive on differential thrust turning, risks and next week, this week in airship history, and sources and caveats.",
    3: SLIPSTREAM_NARRATION,
    4: CBDI_NARRATION,
    5: "A December 2026 paper in Advances in Space Research proposes a guidance method for turning a stratospheric airship by differential thrust, based on Pontryagin's maximum principle. The paper's diagrams are shown on screen: two side thrusters, T 1 and T 2, and compared trajectories labelled T R A 0 to T R A 4. This is scope B material, at title and figure level only this run, with no abstract available.",
    6: "This repository this week, from committed git history only. There were no commits between the 30th of November and the 6th of December. The repository was initialised on the 8th of December, after this window closed, and the week 50 baseline backfill was reported on the 13th of December. Neither is counted as week 49 progress.",
    7: "Deep dive: turning by differential thrust. The heading histories compare five trajectory variants over forty five hundred seconds. One variant, the green T R A 0 curve, overshoots to about forty degrees near twenty seven hundred seconds. The others step through plateaus near twenty eight degrees, then fifteen. Without the paper's caption, which variant is the proposed method is not claimed here. Treat this as a simulation comparison only: stratospheric turning is a slow, minutes long guidance problem.",
    8: "Risks tracked in the checklist include envelope failure, insufficient buoyancy margin, propulsion failure, regulatory delay, material cost overruns, weather variability, helium supply and cost, hangar infrastructure, envelope ageing, certification uncertainty, thermal and altitude control, and ground handling accidents. Next week, watch the slipstream rudder closed loop question, and progress towards phase four to six tasks.",
    9: "This week in airship history, December 1783. Jean Baptiste Marie Meusnier read his memoir on the equilibrium of aerostatic machines before the French Academy of Sciences. His dirigible design combined an elongated envelope about eighty four metres long, an internal ballonet for trim, three propellers, and a boat shaped gondola. Why it matters today: pressure trim, a streamlined hull, and aft propulsion with a rudder are still the configuration our helium baseline assumes.",
    10: "Sources in short form are on screen, with full links in the episode notes. Two of this week's items were first reported in the week 50 baseline backfill, and say so in the notes. Caveats: concept phase, nothing certified, scope A versus B undecided, and materials are estimates, not design allowables.",
}

TITLES = {
    1: "Title - OpenAirship Weekly - 2026-W49 (LZ 127 render background)",
    2: "Agenda - 3 external items + repo + deep dive + history (thumbnails)",
    3: "External 1 - Slipstream rudder (Aeronautical Journal, 2026-11-30) + schematic",
    4: "External 2 - Trajectory tracking CBDI (arXiv, 2026-12-02) + Figs.2/14 slideshow",
    5: "External 3 - Differential-thrust turning guidance (Adv. Space Research, 2026-12) + figs slideshow",
    6: "This repository this week (no commits in window) + LZ 127 render",
    7: "Deep dive - differential-thrust turning heading histories (paper figure)",
    8: "Risks and next week",
    9: "History - Meusnier Academy memoir/design, Dec 1783 + PD engraving",
    10: "Sources and caveats",
}

VISUALS = {
    1: "title slide frames/s01.png: darkened historical LZ 127 render background (repo, captioned on slide)",
    2: "agenda slide frames/s02.png + thumbnail strip (assets 2026-W49-001/-004, 2026-W50-003)",
    3: "slide frames/s03.png + recreated slipstream schematic (labelled; also reported in W50 baseline)",
    4: "slideshow frames/s04.png (2026-W50-003 Fig.2) -> frames/s04b.png (2026-W50-004 Fig.14); assets harvested in W50 baseline, reused here",
    5: "slideshow frames/s05.png (2026-W49-001 gr1 differential thrust) -> frames/s05b.png (2026-W49-002 gr2 trajectories), link-only closed-access local embed with credit",
    6: "slide frames/s06.png + LZ 127 repo render panel (captioned historical example)",
    7: "slide frames/s07.png + media panel asset 2026-W49-003 (heading histories gr4, link-only local embed)",
    8: "generated slide frames/s08.png",
    9: "archival-card slide frames/s09.png + media panel asset 2026-W49-004 (Meusnier engraving, public domain)",
    10: "generated slide frames/s10.png (short source list + overlap/caveat notes)",
}

MEDIA_FILES = {
    1: ["examples/LZ127GrafZeppelin/renders/01_hero.png"],
    2: ["media/2026-W49-001.jpg", "media/2026-W50-003.png", "media/2026-W49-004.jpg"],
    3: [],
    4: ["media/2026-W50-003.png", "media/2026-W50-004.png"],
    5: ["media/2026-W49-001.jpg", "media/2026-W49-002.jpg"],
    6: ["examples/LZ127GrafZeppelin/renders/02_side_starboard.png"],
    7: ["media/2026-W49-003.jpg"],
    8: [],
    9: ["media/2026-W49-004.jpg"],
    10: [],
}

MEDIA_CREDIT = {
    1: "Background: historical example LZ 127 Graf Zeppelin, repo render (captioned on slide).",
    3: "No media embedded: publisher full text unavailable (abstract only); schematic recreated and labelled. First reported in 2026-W50 baseline episode.",
    4: "Figures: Liang & Hassanalian, arXiv:2612.04255v1 Figs. 2/14 (assets 2026-W50-003/004, harvested in W50 baseline); local embed with credit, not committed/published.",
    5: "Figures: Yao, Miao & Zhou, Advances in Space Research (Elsevier) 2026, doi:10.1016/j.asr.2026.08.060, Elsevier CDN gr1/gr2; closed access (link-only), local embed with credit, not committed/published.",
    6: "Image: historical example LZ 127 Graf Zeppelin, repo render (captioned on screen).",
    7: "Figure: Yao et al., Adv. Space Research 2026, Elsevier CDN gr4 (heading histories); link-only local embed. Caption unavailable: slide text is descriptive only.",
    9: "Image: Meusnier dirigible design engraving, public domain via Wikimedia Commons (File: Airship designed by Jean-Baptiste Marie Meusnier de La Place).",
}

SOURCE_IDS = {
    1: [], 2: [],
    3: ["doi:10.1017/aer.2026.10276"],
    4: ["arxiv:2612.04255"],
    5: ["doi:10.1016/j.asr.2026.08.060"],
    6: [], 7: ["doi:10.1016/j.asr.2026.08.060"],
    8: [],
    9: ["history:meusnier-1783-12-03"],
    10: [],
}

N_SCENES = 10


def write_json_docs():
    scenes = []
    for i in range(1, N_SCENES + 1):
        entry = {
            "id": f"s{i}", "title": TITLES[i], "narration": NARRATION[i],
            "visual": VISUALS[i], "source_ids": SOURCE_IDS[i],
            "wav": [f"audio/s{i:02d}.wav"],
            "media_files": MEDIA_FILES[i],
            "media_credit": MEDIA_CREDIT.get(i, ""),
        }
        if i in SLIDESHOWS:
            entry["slideshow_frames"] = [f"frames/s{i:02d}.png", f"frames/s{i:02d}b.png"]
        scenes.append(entry)
    with open(os.path.join(BASE, "scenes.json"), "w") as f:
        json.dump(scenes, f, indent=2, ensure_ascii=False)
        f.write("\n")
    accessed = "2026-12-15"
    sources = [
        {"id": "doi:10.1017/aer.2026.10276",
         "title": "Slipstream rudder configuration for airships: design, interference analysis, and flight validation",
         "publisher": "The Aeronautical Journal (Cambridge)", "date": "2026-11-30",
         "url": "https://doi.org/10.1017/aer.2026.10276",
         "date_accessed": accessed,
         "access_basis": "Peer-reviewed; abstract fetched via Crossref in the 2026-W50 baseline run (2026-12-13). First reported in the W50 baseline episode; covered again here as a W49-dated item per owner-requested W49 run 2026-12-15. Publisher full text purchase unavailable (checked 2026-12-15).",
         "why_it_matters": "Yaw augmentation >1 (peak 20.55), up to 11% predicted net propulsive force reduction, near-zero-airspeed yaw in tests; closed-loop unassessed (T2.4/T1.2).",
         "asset_ids": [], "rights_status": "n/a (no figure embedded; s03 schematic recreated and labelled)"},
        {"id": "arxiv:2612.04255",
         "title": "Unified Constraint-Embedded Dynamic Inversion for Multi-Envelope Trajectory Tracking of Unmanned Airships",
         "publisher": "arXiv", "date": "2026-12-02",
         "url": "https://arxiv.org/abs/2612.04255v1",
         "date_accessed": accessed,
         "access_basis": "Preprint; abstract via arXiv API and figure captions/URLs in arXiv HTML (2026-W50 baseline run 2026-12-13). First reported in W50 baseline; W49 episode reuses the same harvested figures (assets 2026-W50-003/004).",
         "why_it_matters": "Multi-envelope trajectory tracking (T3.2/T2.4) with nominal vs gust comparisons (Fig.2/Fig.14).",
         "asset_ids": ["2026-W50-003", "2026-W50-004"],
         "rights_status": "link-only (Figs. 2/14 shown in local episode slideshow s04 with credit; not committed/published)",
         "license": "unknown - arXiv licence unconfirmed"},
        {"id": "doi:10.1016/j.asr.2026.08.060",
         "title": "Pontryagin Maximum Principle–Based guidance method for differential thrust turning stratospheric airships",
         "publisher": "Advances in Space Research (Elsevier)", "date": "2026-12 (month precision; Crossref)",
         "url": "https://doi.org/10.1016/j.asr.2026.08.060",
         "date_accessed": accessed,
         "access_basis": "Peer-reviewed, closed access: title/authors (Yao, Miao, Zhou) via Crossref; no abstract in Crossref/Semantic Scholar; ScienceDirect landing bot-walled 2026-12-15. Figures gr1/gr2/gr4 fetched from publisher CDN (ars.els-cdn.com 1-s2.0-S0273117726011968-*) and inspected 2026-12-15; paper captions not retrieved — on-screen text is descriptive from in-image labels only.",
         "why_it_matters": "Scope B (stratospheric) turning guidance by differential thrust (T1/T2 side thrusters in the schematic) — a slow minutes-long guidance problem (T3.2/T2.4); title/figure-level evidence only in this episode.",
         "asset_ids": ["2026-W49-001", "2026-W49-002", "2026-W49-003"],
         "rights_status": "link-only (closed access, no CC licence found; figures shown unmodified in local episode with credit s05/s07, not committed/published)",
         "license": "unknown — all rights reserved (Crossref carries only Elsevier TDM licences)"},
        {"id": "history:meusnier-1783-12-03", "type": "history", "historical_date": "1783-12-03",
         "title": "Jean-Baptiste-Marie Meusnier presents his aerostatic memoir/design to the French Academy of Sciences",
         "publisher": "Repository calendar AIRSHIP_HISTORY.md; Complete Dictionary of Scientific Biography (encyclopedia.com); Wikipedia, Jean Baptiste Meusnier",
         "date": "1783-12-03 (exact day per repo calendar; month/year cross-checked)",
         "url": "https://en.wikipedia.org/wiki/Jean_Baptiste_Meusnier",
         "date_accessed": accessed,
         "access_basis": "Repo calendar row (DOY 337) gives 3 Dec 1783. Encyclopedia.com biography opened 2026-12-15: 'In December 1783 he read before the Academy his Memoire sur l'equilibre des machines aerostatiques' (detailed dirigible plans followed in the Nov 1784 precis). Design details (84 m elliptical envelope, internal ballonet, three propellers powered by 80 men, boat gondola) per Wikipedia Meusnier page opened 2026-12-15. Slide/narration wording follows those bases.",
         "why_it_matters": "Ballonet pressure trim, streamlined envelope, stern rudder/propulsion and suspended gondola — the baseline dirigible configuration our checklist (T1/T2) still assumes, articulated in 1783-84.",
         "asset_ids": ["2026-W49-004"], "rights_status": "cleared-to-commit (public domain engraving via Wikimedia Commons; shown s09 with credit)",
         "license": "Public domain"},
    ]
    with open(os.path.join(BASE, "sources.json"), "w") as f:
        json.dump(sources, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"wrote scenes.json ({N_SCENES} scenes) and sources.json ({len(sources)} entries)")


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


def zoompan_filter(frames, fade_in=True, fade_out_st=None):
    f = (f"zoompan=z='min(1+0.0009*on,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
         f":d={frames}:s=1920x1080:fps=30")
    if fade_in:
        f += ",fade=t=in:st=0:d=0.4"
    if fade_out_st is not None:
        f += f",fade=t=out:st={fade_out_st:.3f}:d=0.4"
    return f + ",format=yuv420p"


def build_clip(i, dur):
    frames = round(dur * 30)
    wav = os.path.join(AUDIO, f"s{i:02d}.wav")
    out = os.path.join(CLIPS, f"c{i:02d}.mp4")
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30",
           "-c:a", "aac", "-b:a", "160k"]
    if i in SLIDESHOWS:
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
    clips = [build_clip(i, durations[i]) for i in range(1, N_SCENES + 1)]
    concat_list = os.path.join(CLIPS, "concat.txt")
    with open(concat_list, "w") as f:
        for c in clips:
            f.write(f"file '{c}'\n")
    raw = os.path.join(BASE, "raw-concat.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", concat_list,
         "-c", "copy", raw])
    out = subprocess.run(
        ["ffmpeg", "-i", raw, "-vn", "-af", "loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = re.search(r"\{\s*\"input_i\".*?\}", out.stderr, re.S)
    meas = json.loads(m.group(0))
    print("loudnorm measured:", meas)
    final = os.path.join(BASE, "openairship-weekly-2026-W49.mp4")
    ln = (f"loudnorm=I=-14:TP=-1.8:LRA=11:measured_I={meas['input_i']}:"
          f"measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
          f"measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
    ass_rel = os.path.join(BASE, "subtitles.ass").replace("\\", "/").replace(":", "\\:")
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


def prepare_media():
    os.makedirs(FRAMES, exist_ok=True)
    os.makedirs(MEDIA_DIR, exist_ok=True)
    placed = [n for n, _ in PLACED_MEDIA]
    for name, srcdir in PLACED_MEDIA:
        src = os.path.join(srcdir, name)
        assert os.path.isfile(src), f"placed media missing (run fetch_assets.py --week): {src}"
        shutil.copy2(src, os.path.join(MEDIA_DIR, name))
    for p in (LZ_HERO, LZ_SIDE):
        assert os.path.isfile(p), f"repo render missing: {p}"
    return placed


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
    prepare_media()
    write_json_docs()
    for i in range(1, N_SCENES + 1):
        if i in SLIDESHOWS:
            render_slide(i, SLIDES[i], media_override=SLIDESHOWS[i][0])
            render_slide(i, SLIDES[i], suffix="b", media_override=SLIDESHOWS[i][1])
        else:
            render_slide(i, SLIDES[i])
    durations, cues = {}, []
    t_cursor = 0.0
    for i in range(1, N_SCENES + 1):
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
