#!/usr/bin/env python3
"""Build OpenAirship Weekly 2026-W50 slides, narration wav, SRT and ASS.

Compliance notes (VIDEOGENERATION.md):
- All harvested assets 2026-W50-001..004 are rights_status=link-only, so no
  original photo/figure is embedded. Visuals below are generated slides;
  the route/trajectory/bar visuals are recreations from stated facts and
  are labelled SCHEMATIC / recreated on screen.
- Font: Nimbus Mono PS Bold (OTF), the Pillow-usable equivalent of the
  preferred Courier 10 Pitch Bold (fc-match resolves to Type1 .pfb).
"""
import json
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(BASE, "frames")
AUDIO = os.path.join(BASE, "audio")
FONT_PATH = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"
MODEL = os.path.expanduser("~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx")
W, H = 1920, 1080
BG = (14, 48, 78)          # dark sky-blue
INK = (245, 245, 240)
ACCENT = (255, 199, 64)
ARCH_BG = (240, 234, 210)  # archival card
ARCH_INK = (42, 36, 24)


def scene_num_from_asset(filename: str) -> int:
    """Fixed parsing: strip the extension BEFORE int().

    Old bug: int("2026-W50-001.jpg".split("-")[2]) -> int("001.jpg") ValueError.
    """
    stem = os.path.splitext(os.path.basename(filename))[0]
    return int(stem.rsplit("-", 1)[-1])


# --- self-test for the reported error -------------------------------------
assert scene_num_from_asset("2026-W50-001.jpg") == 1
assert scene_num_from_asset("2026-W50-004.png") == 4
print("parsing fix OK: 2026-W50-001.jpg ->", scene_num_from_asset("2026-W50-001.jpg"))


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


def base_slide():
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), BG)
    return img, ImageDraw.Draw(img)


def render_slide(idx, spec):
    from PIL import Image, ImageDraw
    archival = spec.get("archival", False)
    img = Image.new("RGB", (W, H), ARCH_BG if archival else BG)
    draw = ImageDraw.Draw(img)
    ink = ARCH_INK if archival else INK
    f_title, f_body, f_small = load_font(54), load_font(38), load_font(30)
    if archival:
        draw.rectangle([48, 48, W - 48, H - 48], outline=ink, width=4)
        draw.rectangle([66, 66, W - 66, 960], outline=ink, width=2)
    y = 120 if archival else 80
    for line in spec["title"]:
        draw_center(draw, W // 2, y, line, f_title, ACCENT if not archival else ARCH_INK)
        y += 70
    y += 30
    for bullet in spec["body"]:
        wrapped = wrap(draw, bullet, f_body, W - 200)
        assert len(wrapped) <= 2, f"s{idx} bullet wraps to {len(wrapped)} lines: {bullet}"
        for wl in wrapped:
            draw.text((110, y), ("- " if wl == wrapped[0] else "  ") + wl, font=f_body, fill=ink)
            y += 56
        y += 8
    if spec.get("kind") == "route":
        y = draw_route(draw, y, ink)
    elif spec.get("kind") == "trajectory":
        y = draw_trajectory(draw, y, ink)
    elif spec.get("kind") == "bars":
        y = draw_bars(draw, y, ink)
    for note in spec.get("notes", []):
        for wl in wrap(draw, note, f_small, W - 200):
            draw.text((110, y), wl, font=f_small, fill=ACCENT if not archival else ARCH_INK)
            y += 44
        y += 6
    assert y < 960, f"s{idx} content overflow: y={y}"
    if archival:
        f = load_font(28)
        draw.line([(110, 978), (W - 110, 978)], fill=ink, width=2)
        draw.text((110, 990), spec["footer_left"], font=f, fill=ink)
        tw = draw.textlength(spec["footer"], font=f)
        draw.text((W - 110 - tw, 990), spec["footer"], font=f, fill=ink)
    else:
        footer(draw, spec["footer"])
    out = os.path.join(FRAMES, f"s{idx:02d}.png")
    img.save(out)
    print("slide", out, f"(content ends y={y})")
    return out


def draw_route(draw, y, ink):
    f = load_font(30)
    draw.rectangle([110, y, W - 110, y + 190], outline=ink, width=3)
    draw.text((W - 130 - draw.textlength("SCHEMATIC - NOT TO SCALE", font=f), y + 14),
              "SCHEMATIC - NOT TO SCALE", font=f, fill=ACCENT)
    cy = y + 105
    for x, label in [(300, "MOFFETT"), (W - 300, "CASTLE AIRPORT")]:
        draw.ellipse([x - 16, cy - 16, x + 16, cy + 16], fill=ACCENT)
        lw = draw.textlength(label, font=f)
        draw.text((x - lw / 2, cy + 28), label, font=f, fill=ink)
    draw.line([(316, cy), (W - 316, cy)], fill=ink, width=5)
    mid = "east across the Carquinez Strait"
    draw.text(((W - draw.textlength(mid, font=f)) / 2, cy - 52), mid, font=f, fill=ink)
    return y + 220


def draw_trajectory(draw, y, ink):
    f = load_font(30)
    draw.rectangle([110, y, W - 110, y + 230], outline=ink, width=3)
    draw.text((W - 130 - draw.textlength("SCHEMATIC ONLY - NOT DATA", font=f), y + 14),
              "SCHEMATIC ONLY - NOT DATA", font=f, fill=ACCENT)
    x0, y0, x1, y1 = 220, y + 200, W - 220, y + 60
    draw.line([(x0, y0), (x1, y0)], fill=ink, width=3)
    draw.line([(x0, y0), (x0, y1)], fill=ink, width=3)
    nominal = [(x0 + i * (x1 - x0) / 12, y0 - 18 - i * 9) for i in range(13)]
    gust = [(x, yy + (-26 if i % 3 else 22)) for i, (x, yy) in enumerate(nominal)]
    draw.line(nominal, fill=(110, 220, 160), width=5)
    draw.line(gust, fill=(255, 140, 120), width=5)
    draw.text((x0 + 20, y1 + 6), "nominal (schematic)", font=f, fill=(110, 220, 160))
    draw.text((x0 + 20, y1 + 52), "gust test (schematic)", font=f, fill=(255, 140, 120))
    return y + 260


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
SLIDES = {
    1: dict(kind="title", title=["OPENAIRSHIP WEEKLY", "2026-W50"],
            body=["2026-11-28 to 2026-12-13 (baseline backfill)",
                  "AI-generated research summary",
                  "Run date: 2026-12-13 | Agent: Muse Ember 1.1 Free"],
            footer="AI-generated summary"),
    2: dict(title=["AGENDA"],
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
                  "Drier air: more static lift, more fin force"],
            notes=["Photo (asset 2026-W50-001) is link-only: not embedded."],
            footer=F_LTA),
    4: dict(title=["2 - SLIPSTREAM RUDDER"],
            body=["All-moving rudder in propeller slipstream",
                  "Yaw augmentation peaks at 20.55x baseline",
                  "Propulsive force: up to 11% reduction",
                  "Tests: yaw at near-zero airspeed",
                  "Closed-loop performance: to be assessed"],
            footer="Aeronautical Journal | 2026-11-30"),
    5: dict(title=["3 - FUZZY LOGIC", "SLUNG PAYLOAD"],
            body=["Uncrewed airship with slung payload",
                  "Fuzzy logic controller implementation",
                  "Title/metadata only this run",
                  "Abstract not fetched: no extra claims"],
            footer="DSA (Canadian Science Publishing) | 2026-11-28"),
    6: dict(title=["4 - RL PATH-PLANNING", "(SCOPE B)"],
            body=["Adaptive-interval hierarchical",
                  "reinforcement learning path-planning",
                  "Stratospheric airship (scope B vehicle)",
                  "Open-access journal paper"],
            footer="Drones (MDPI) | 2026-12-10"),
    7: dict(kind="trajectory", title=["5 - TRAJECTORY TRACKING", "(PREPRINT)"],
            body=["Unified constraint-embedded dynamic",
                  "inversion, multi-envelope tracking",
                  "Nominal and gust trajectory comparisons"],
            notes=["Original Figs. 2/14 (assets 002-004) link-only: schematic only."],
            footer="arXiv:2612.04255v1 | 2026-12-02"),
    8: dict(title=["6 - STRATOS TOOL"],
            body=["Software for rapid airship transformation",
                  "and optimised shaping",
                  "Metadata only: no abstract this run",
                  "No performance numbers claimed"],
            footer="SoftwareX (Elsevier) | 2026-12"),
    9: dict(title=["7 - TETHERED DOCKING"],
            body=["Airship dynamics in a tethered",
                  "docking manoeuvre",
                  "Metadata only this run"],
            footer="Aerospace Sci. Tech. | 2026-12"),
    10: dict(title=["8 - BATTERY SOC/SOH", "(SCOPE B)"],
             body=["Multi-timescale joint estimation of",
                  "state of charge and state of health",
                  "Stratospheric airship batteries (DAEKF)",
                  "Metadata only this run"],
             footer="Chin. J. Aeronautics | 2026-12"),
    11: dict(title=["THIS REPOSITORY", "THIS WEEK"],
             body=["2026-12-08: repository initialised",
                  "2026-12-13: video prompt committed",
                  "2026-12-13: PDF-still rule committed",
                  "This run's files: uncommitted (not counted)"],
             footer="git log | 2026-11-28 to 2026-12-13"),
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
             body=["Paul Haenlein: first internal-combustion engine airship test, at Brunn (Brno)",
                   "Reached 19 km/h; engine ran on coal gas from the envelope itself",
                   "Lesson: burning lift gas trades buoyancy for thrust - still shapes safety cases"],
             footer_left="AIRSHIP_HISTORY.md (repo calendar)",
             footer="Wikipedia, Airship (Haenlein 1872)"),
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
             notes=["Caveats: concept phase, nothing certified, A/B undecided,",
                    "materials are estimates, not design allowables."],
             footer="Full links in episode notes"),
}

NARRATION = {
    1: "OpenAirship Weekly, week 50. An A I generated research summary, 28 November to 13 December 2026. Run date 13 December 2026, by Muse Ember 1.1 Free.",
    2: "Agenda. Eight external research items, then this repository this week, a deep dive on the slipstream rudder numbers, risks and next week, this week in airship history, and sources and caveats.",
    3: "On the 7th of December 2026, Pathfinder 1 left Moffett Federal Airfield and flew east across the Carquinez Strait to Castle Airport in Merced County, California. It was the farthest the airship had travelled over land to date. In drier air, the crew practised managing humidity effects: denser air increases static lift, and also increases hull and fin aerodynamic force at a given airspeed.",
    4: "An all-moving rudder partly immersed in the propeller slipstream is predicted to give yaw moment augmentation ratios greater than one, peaking at twenty point five five. Net longitudinal propulsive force is predicted to fall by up to eleven percent. Matched scale indoor flight tests against a bow propeller baseline showed yaw manoeuvrability at near zero airspeed, and a thirteen point seven percent reduction in mean peak horizontal acceleration during startup. Closed loop performance still remains to be assessed.",
    5: "A journal paper dated the 28th of November 2026 reports implementing a fuzzy logic controller for an uncrewed airship carrying a slung payload. Title and metadata only were fetched this run, so details beyond the title are not claimed here.",
    6: "An open access journal paper dated the 10th of December 2026 proposes an adaptive interval, hierarchical reinforcement learning, path planning method for a stratospheric airship. This is scope B material: a stratospheric vehicle, not the conventional scope A airship.",
    7: "A preprint dated the 2nd of December 2026 proposes unified, constraint embedded dynamic inversion for multi envelope trajectory tracking of unmanned airships. Its figures compare three dimensional trajectories under the proposed controller against baselines, nominally and in a transient gust test.",
    8: "A December 2026 journal paper describes STRATOS, a software tool for rapid airship transformation and optimised shaping. Crossref metadata only was available this run, with no abstract, so no performance numbers are claimed.",
    9: "A December 2026 paper in Aerospace Science and Technology studies airship dynamics during a tethered docking manoeuvre. Metadata only this run, so details beyond the title are not claimed here.",
    10: "A December 2026 Chinese Journal of Aeronautics paper addresses multi time scale joint estimation of battery state of charge and state of health for stratospheric airship energy storage, based on the D A E K F method. Metadata only this run.",
    11: "This repository this week, from committed git history only. The repository was initialised on the 8th of December. On the 13th of December, the weekly video generation prompt and the cropped P D F still rule were committed. Research and video working tree files from this run are uncommitted, and are not counted as committed progress.",
    12: "Deep dive: the slipstream rudder numbers, recreated from the abstract. Yaw moment peaks at twenty point five five times the baseline. Predicted net propulsive force falls by up to eleven percent. Startup peak acceleration falls by thirteen point seven percent in tests. Each bar uses its own scale, so lengths are not directly comparable. The authors state closed loop performance remains to be assessed, so treat this as open loop evidence, not a flight ready controller.",
    13: "Risks tracked in the checklist include envelope failure, insufficient buoyancy margin, propulsion failure, regulatory delay, material cost overruns, weather variability, helium supply and cost, hangar infrastructure, envelope ageing, certification uncertainty, thermal and altitude control, and ground handling accidents. Next week, watch the slipstream rudder closed loop question, and progress towards phase four to six tasks.",
    14: "This week in airship history, the 13th of December 1872. Paul Haenlein tested the first airship powered by an internal combustion engine at Brunn, reaching nineteen kilometres per hour. The engine ran on coal gas taken from the envelope itself. Why it matters today: burning lift gas trades buoyancy for propulsion, a safety and mass budget lesson that still shapes our helium baseline and propulsion integration work.",
    15: "Sources in short form are on screen, with full links in the episode notes. Caveats: concept phase, nothing certified, scope A versus B undecided, and materials are estimates, not design allowables.",
}

TITLES = {
    1: "Title - OpenAirship Weekly - 2026-W50",
    2: "Agenda - external items + repo + deep dive + history",
    3: "External 1 - Pathfinder 1 Castle Airport flight (2026-12-07)",
    4: "External 2 - Slipstream rudder (Aeronautical Journal, 2026-11-30)",
    5: "External 3 - Fuzzy Logic Controller, slung payload (DSA, 2026-11-28)",
    6: "External 4 - RL path-planning, stratospheric (Drones, 2026-12-10)",
    7: "External 5 - Trajectory tracking, CBDI (arXiv, 2026-12-02)",
    8: "External 6 - STRATOS tool (SoftwareX, 2026-12)",
    9: "External 7 - Tethered docking dynamics (AST, 2026-12)",
    10: "External 8 - Battery SOC/SOH, DAEKF (CJA, 2026-12)",
    11: "This repository this week (committed git history only)",
    12: "Deep dive - slipstream rudder numbers (recreated chart)",
    13: "Risks and next week",
    14: "History - Haenlein IC-engine test, 13 Dec 1872",
    15: "Sources and caveats",
}

VISUALS = {
    1: "generated title slide frames/s01.png",
    2: "generated agenda slide frames/s02.png",
    3: "generated slide frames/s03.png + route schematic (recreated); asset 2026-W50-001 link-only - not embedded",
    4: "generated slide frames/s04.png (text; no asset embedded)",
    5: "generated slide frames/s05.png",
    6: "generated slide frames/s06.png",
    7: "generated slide frames/s07.png + trajectory schematic (recreated); assets 2026-W50-002..004 link-only - not embedded",
    8: "generated slide frames/s08.png",
    9: "generated slide frames/s09.png",
    10: "generated slide frames/s10.png",
    11: "generated slide frames/s11.png (git history facts)",
    12: "generated slide frames/s12.png with recreated bar chart from abstract values",
    13: "generated slide frames/s13.png",
    14: "archival-card slide frames/s14.png (no image embedded; rights/citation in footer)",
    15: "generated slide frames/s15.png (short source list)",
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
        scenes.append({
            "id": f"s{i}", "title": TITLES[i], "narration": NARRATION[i],
            "visual": VISUALS[i], "source_ids": SOURCE_IDS[i],
            "wav": [f"audio/s{i:02d}.wav"],
        })
    with open(os.path.join(BASE, "scenes.json"), "w") as f:
        json.dump(scenes, f, indent=2, ensure_ascii=False)
        f.write("\n")
    common = {"date_accessed": "2026-12-13", "access_basis": "Fetched this run (research run 2026-12-13); see research/2026-W50.md digest"}
    sources = [
        {"id": "url:ltaresearch.com/updates/pathfinder-1-flies-inland-to-castle-airport",
         "title": "Pathfinder 1 Flies Inland to Castle Airport", "publisher": "LTA Research",
         "date": "2026-12-08 (flight 2026-12-07)",
         "url": "https://ltaresearch.com/updates/pathfinder-1-flies-inland-to-castle-airport",
         **common, "access_basis": "Primary operator flight-test report, full text fetched 2026-12-13",
         "why_it_matters": "Farthest Pathfinder 1 overland flight to date (Moffett to Castle Airport across the Carquinez Strait); humidity/lift handling in drier air.",
         "asset_ids": ["2026-W50-001"], "rights_status": "link-only (photo not embedded)",
         "license": "unknown - website photo, no licence stated"},
        {"id": "doi:10.1017/aer.2026.10276",
         "title": "Slipstream rudder configuration for airships: design, interference analysis, and flight validation",
         "publisher": "The Aeronautical Journal (Cambridge)", "date": "2026-11-30",
         "url": "https://doi.org/10.1017/aer.2026.10276", **common,
         "access_basis": "Peer-reviewed; abstract fetched via Crossref 2026-12-13",
         "why_it_matters": "Yaw augmentation >1 (peak 20.55), up to 11% predicted net propulsive force reduction, near-zero-airspeed yaw in tests; closed-loop unassessed. Deep-dive chart recreated from these abstract values.",
         "asset_ids": [], "rights_status": "n/a (no figure embedded)"},
        {"id": "doi:10.1139/dsa-2026-0037",
         "title": "Implementation of a Fuzzy Logic Controller for an Uncrewed Airship with a Slung Payload",
         "publisher": "Canadian Science Publishing (DSA)", "date": "2026-11-28",
         "url": "https://doi.org/10.1139/dsa-2026-0037", **common,
         "access_basis": "Peer-reviewed; title/metadata via OpenAlex, abstract not fetched this run",
         "why_it_matters": "Control of uncrewed airship with slung payload (T3.2); title-level evidence only in this episode.",
         "asset_ids": [], "rights_status": "n/a"},
        {"id": "doi:10.3390/drones10120920",
         "title": "Adaptive-Interval Hierarchical Reinforcement Learning Path-Planning Method for Stratospheric Airship",
         "publisher": "Drones (MDPI)", "date": "2026-12-10",
         "url": "https://doi.org/10.3390/drones10120920", **common,
         "access_basis": "Peer-reviewed open access; title/metadata via Crossref + OpenAlex",
         "why_it_matters": "Scope B (stratospheric) guidance/path-planning input (T3.2); not merged into scope A design.",
         "asset_ids": [], "rights_status": "n/a"},
        {"id": "arxiv:2612.04255",
         "title": "Unified Constraint-Embedded Dynamic Inversion for Multi-Envelope Trajectory Tracking of Unmanned Airships",
         "publisher": "arXiv", "date": "2026-12-02",
         "url": "https://arxiv.org/abs/2612.04255v1", **common,
         "access_basis": "Preprint; abstract via arXiv API; figure captions/URLs observed in arXiv HTML 2026-12-13",
         "why_it_matters": "Multi-envelope trajectory tracking (T3.2/T2.4) with nominal vs gust comparisons (Fig.2/Fig.14 captions); figures link-only, schematic only on slide.",
         "asset_ids": ["2026-W50-002", "2026-W50-003", "2026-W50-004"],
         "rights_status": "link-only (figures not embedded)", "license": "unknown - arXiv licence unconfirmed"},
        {"id": "doi:10.1016/j.softx.2026.103036",
         "title": "STRATOS: Software-based tool for rapid airship transformation & optimized shaping",
         "publisher": "SoftwareX (Elsevier)", "date": "2026-12",
         "url": "https://doi.org/10.1016/j.softx.2026.103036", **common,
         "access_basis": "Peer-reviewed; title/metadata only (Crossref carries no abstract)",
         "why_it_matters": "Rapid shaping/optimisation tool relevant to hull geometry/CAD/simulation (T1.3, T4.1, T4.2); no numbers claimed without abstract.",
         "asset_ids": [], "rights_status": "n/a"},
        {"id": "doi:10.1016/j.ast.2026.113305",
         "title": "Airship dynamics in a tethered docking maneuver",
         "publisher": "Aerospace Science and Technology (Elsevier)", "date": "2026-12",
         "url": "https://doi.org/10.1016/j.ast.2026.113305", **common,
         "access_basis": "Peer-reviewed; title/metadata only (Crossref carries no abstract)",
         "why_it_matters": "Docking/mooring dynamics (T3.5, T2.4); title-level evidence only in this episode.",
         "asset_ids": [], "rights_status": "n/a"},
        {"id": "doi:10.1016/j.cja.2026.104173",
         "title": "Multi-time scale joint estimation of SOC-SOH for stratospheric airship energy storage battery systems based on DAEKF",
         "publisher": "Chinese Journal of Aeronautics (Elsevier)", "date": "2026-12",
         "url": "https://doi.org/10.1016/j.cja.2026.104173", **common,
         "access_basis": "Peer-reviewed; title/metadata only this run",
         "why_it_matters": "Scope B battery state estimation (T3.1); method named DAEKF in title, expansion not asserted without abstract.",
         "asset_ids": [], "rights_status": "n/a"},
        {"id": "history:haenlein-1872-12-13", "type": "history", "historical_date": "1872-12-13",
         "title": "Paul Haenlein tests first internal-combustion-engine airship at Brunn",
         "publisher": "Repository calendar AIRSHIP_HISTORY.md; Wikipedia, Airship (history)",
         "date": "1872-12-13",
         "url": "https://en.wikipedia.org/wiki/Airship",
         "date_accessed": "2026-12-14",
         "access_basis": "Repo calendar row (DOY 347) opened 2026-12-14; IC-engine/coal-gas fact cross-checked on Wikipedia Airship 19th-century section opened 2026-12-14. Exact day/place/speed (13 Dec, Brunn, 19 km/h) per repo calendar.",
         "why_it_matters": "Burning envelope coal gas for thrust trades buoyancy for propulsion - enduring safety/mass lesson for propulsion integration (T1.2/T3.1) and the helium baseline safety case.",
         "asset_ids": [], "rights_status": "n/a (text archival card, no image embedded)"},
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


def main():
    if not os.path.isfile(FONT_PATH):
        sys.exit(f"font missing: {FONT_PATH}")
    if not os.path.isfile(MODEL):
        sys.exit(f"piper model missing: {MODEL}")
    os.makedirs(FRAMES, exist_ok=True)
    os.makedirs(AUDIO, exist_ok=True)
    write_json_docs()
    # Title slide is special-cased layout via kind=title (same renderer fine).
    for i in range(1, 16):
        render_slide(i, SLIDES[i])
    durations, cues = {}, []
    t_cursor = 0.0
    for i in range(1, 16):
        txt_path = os.path.join(AUDIO, f"s{i:02d}.txt")
        wav_path = os.path.join(AUDIO, f"s{i:02d}.wav")
        with open(txt_path, "w") as f:
            f.write(NARRATION[i] + "\n")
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


if __name__ == "__main__":
    main()
