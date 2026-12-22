#!/usr/bin/env python3
"""Generate an OpenAirship Weekly episode video from an episode.json config.

Usage:
    python3 videos/generate_weekly_video.py --episode videos/weekly/2026-W49 [--assemble]
    python3 videos/generate_weekly_video.py --week 2026-W49 [--assemble]

The episode directory must contain episode.json (schema below). The script
renders 1920x1080 slides (Pillow, Nimbus Mono PS Bold), Piper narration
(existing raw wavs are reused when the narration text is unchanged; the
played wav is repadded with trailing silence each run), SRT/ASS
subtitles, and with --assemble: per-scene clips, concat, two-pass
loudnorm, burned subtitles, final MP4 and thumbnail. It writes
scenes.json + sources.json into the episode directory. See
videos/README.md for the config schema.

Top-level episode.json options beyond the scene schema below:
  "language": "en" (default) | "de" — selects the Piper model
      (en: Amy Medium; de: Thorsten High, emotional-medium fallback)
      unless "model" overrides it (path, ~ expanded)
  "framing": "panel" (default, legacy side-panel layouts) | "fullscreen"
      — placed images/videos fill the whole 1920x1080 frame with a
      transparent text/credit overlay; non-16:9 stills are cover-scaled
      with one dimension at 100 % and panned (wide: left-to-right,
      tall: top-to-bottom) across the scene
  "sentence_silence": seconds between sentences (default 0.5)
  "trailing_pad_s": trailing silence after each scene/item (default 0.5)
  "clean_s": seconds each full-screen image/video is shown without any
      text overlay before the overlay fades in (default 5, clamped 3-7)
  "tts_engine": "piper" (default) | "chatterbox" — multilingual
      Chatterbox TTS via videos/chatterbox_tts.py, generated per sentence
      (sentence WAVs cached by text hash; subtitle cues then use the
      exact per-sentence durations). Chatterbox keys: "tts_python"
      (venv python, default ~/projects/chatterbox/venv/bin/python),
      "tts_language_id" (default from "language"), "tts_voice_prompt"
      (reference voice wav path or URL, required), "tts_model" (v3|v2),
      "tts_seed" (default 42)

episode.json schema:
{
  "week": "2026-W49",
  "window_label": "2026-11-30 to 2026-12-06",
  "scenes": [
    {"id": "s01", "layout": "title_photo",          # title_photo|standard|agenda
     "title": ["OpenAirship Weekly", "Week 49, 2026"],   # title lines (sentence case)
     "body": [...],                                  # title_photo body lines (centered)
     "media": {"kind": "image", "file": "examples/.../01_hero.png", "credit": []},
     "footer": "Automatically generated summary", "narration": "...",
     "source_ids": [], "title_text": "...", "visual": "...",
     "media_files": [...], "media_credit": "..."},
    {"id": "s02", "layout": "agenda", "title": ["Agenda"], "bullets": [...],
     "thumbs": ["research/assets-local/.../x.jpg", ...], ...},
    {"id": "s03", "layout": "standard", "title": [...], "bullets": [...],
     "notes": [...], "chart": "route"|"bars"|"trajectory"|null,
     "media": {"kind": "image", "file": "research/assets-local/2026-W49/2026-W49-001.jpg",
               "credit": ["line1", "line2"]}
            | {"kind": "schematic", "name": "slipstream"|"fuzzy", "credit": [...]}
            | {"kind": "video", "file": "...mp4", "trim": [3, 31], "frame_at": 12,
               "credit": [...]},
     "slideshow": [{"kind": "image", "file": ..., "credit": [...]}, {…}],
     "archival": false, "footer": "...", "footer_left": "...",  # archival only
     "narration": "...", "source_ids": [...], ...}
  ],
  "sources": [ ...entries written verbatim to sources.json... ]
}

Media "file" paths are repo-root-relative (or relative to the episode dir).
Placed research-asset media is copied into the episode media/ directory.
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import wave

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(SCRIPT_DIR)
FONT_PATH = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"
MODEL_EN = os.path.expanduser("~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx")
MODEL_DE = os.path.expanduser("~/models/de_DE-thorsten-high.onnx")
MODEL_DE_FALLBACK = os.path.expanduser("~/models/de_DE-thorsten_emotional-medium.onnx")
MODEL = MODEL_EN  # legacy alias


def piper_model_for(cfg):
    """Piper model for an episode config: explicit "model" wins, else by language."""
    explicit = cfg.get("model")
    if explicit:
        return os.path.expanduser(explicit)
    if str(cfg.get("language", "en")).startswith("de"):
        return MODEL_DE if os.path.isfile(MODEL_DE) else MODEL_DE_FALLBACK
    return MODEL_EN


_MONTHS_DE = ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
              "August", "September", "Oktober", "November", "Dezember")


def split_sentences(text):
    # Protect German ordinal dates ("7. Dezember 2026") and single-letter
    # abbreviations ("z. B.") from the sentence split.
    protected = re.sub(r"(\d)\.\s+(?=(" + "|".join(_MONTHS_DE) + r")\b)",
                       lambda m: m.group(1) + "\x01 ", text)
    protected = re.sub(r"(\b[A-Za-zÄÖÜäöü])\.\s+(?=[A-Za-zÄÖÜäöü]\.)",
                       lambda m: m.group(1) + "\x01 ", protected)
    parts = re.split(r"(?<=[.!?])\s+", protected)
    return [x.strip().replace("\x01", ".") for x in parts if x.strip()]


def pan_filter(src_w, src_h, dur):
    """Cover-scale + pan filter for a still; returns (filter_suffix, direction).

    One dimension stays at 100 % of the 1920x1080 frame: wider-than-16:9
    sources scale to height 1080 and pan left-to-right, taller sources
    scale to width 1920 and pan top-to-bottom, exact 16:9 stays static.
    """
    ar, target = src_w / src_h, W / H
    if abs(ar - target) / target < 0.002:
        return f"scale={W}:{H},fps=30", "static"
    if ar > target:
        return (f"scale=-2:{H},crop={W}:{H}:x='(in_w-{W})*t/{dur:.3f}':y=0,fps=30",
                "left-to-right")
    return (f"scale={W}:-2,crop={W}:{H}:x=0:y='(in_h-{H})*t/{dur:.3f}',fps=30",
            "top-to-bottom")


def image_size(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size


def overlay_alpha_chain(src_label, out_label, fade_in_st, fade_out_st=None,
                        fade_in_dur=0.5, fade_out_dur=0.4):
    """Fade an RGBA overlay in/out by scaling only its alpha channel.

    The plain `fade` filter would also multiply the RGB channels towards
    black. Extracting the alpha plane, fading that and remerging keeps
    the overlay colours intact (verified on this ffmpeg build).
    """
    fades = f"fade=t=in:st={fade_in_st:.3f}:d={fade_in_dur:.3f}"
    if fade_out_st is not None:
        fades += f",fade=t=out:st={fade_out_st:.3f}:d={fade_out_dur:.3f}"
    return (f"[{src_label}]format=rgba,split=2[{out_label}a][{out_label}b];"
            f"[{out_label}a]format=rgb24[{out_label}rgb];"
            f"[{out_label}b]extractplanes=a,format=gray,{fades}[{out_label}alp];"
            f"[{out_label}rgb][{out_label}alp]alphamerge,format=yuva420p[{out_label}];")
W, H = 1920, 1080
BG = (14, 48, 78)
INK = (245, 245, 240)
ACCENT = (255, 199, 64)
ARCH_BG = (240, 234, 210)
ARCH_INK = (42, 36, 24)
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 1060, 238, 780, 545
VIDEO_PANEL = (1060, 238, 780, 439)  # 16:9, inside the media panel


def video_fill_plan(available, needed, max_stretch=1.6):
    """Loops and a time-stretch so a source clip covers the whole scene.

    Rather than freezing on the last frame (the old tpad behaviour), the
    source is looped as often as needed and then slowed down by at most
    `max_stretch` per loop, so motion continues for the whole segment.
    Returns (loops, stretch_factor); the factor is never below 1 (when the
    loops alone already cover the scene, the caller trims the excess).
    """
    if available <= 0 or needed <= 0:
        return 1, 1.0
    ratio = needed / available
    loops = max(1, math.ceil(ratio / max_stretch))
    return loops, max(1.0, ratio / loops)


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


# --- reusable inline charts -------------------------------------------------

def draw_route(draw, y, ink, x0=110, x1=None, route=None):
    """route: {"from": label, "to": label, "mid": caption} (defaults: W50 flight)."""
    if x1 is None:
        x1 = W - 110
    route = route or {}
    f = load_font(27)
    draw.rectangle([x0, y, x1, y + 165], outline=ink, width=3)
    tag = route.get("tag", "Schematic — recreated, not to scale")
    draw.text((x1 - 16 - draw.textlength(tag, font=f), y + 12), tag, font=f, fill=ACCENT)
    cy = y + 95
    xa, xb = x0 + 110, x1 - 190
    for x, label in [(xa, route.get("from", "Moffett")), (xb, route.get("to", "Castle"))]:
        draw.ellipse([x - 14, cy - 14, x + 14, cy + 14], fill=ACCENT)
        lw = draw.textlength(label, font=f)
        draw.text((x - lw / 2, cy + 24), label, font=f, fill=ink)
    draw.line([(xa + 14, cy), (xb - 14, cy)], fill=ink, width=5)
    mid = route.get("mid", "east across the Carquinez Strait")
    draw.text(((x0 + x1 - draw.textlength(mid, font=f)) / 2, cy - 48), mid, font=f, fill=ink)
    return y + 190


def draw_trajectory(draw, y, ink, x0=110, x1=None):
    if x1 is None:
        x1 = W - 110
    f = load_font(30)
    draw.rectangle([x0, y, x1, y + 230], outline=ink, width=3)
    tag = "Schematic — recreated, not data"
    draw.text((x1 - 16 - draw.textlength(tag, font=f), y + 12), tag, font=f, fill=ACCENT)
    ax0, ay0, ax1, ay1 = x0 + 110, y + 200, x1 - 110, y + 60
    draw.line([(ax0, ay0), (ax1, ay0)], fill=ink, width=3)
    draw.line([(ax0, ay0), (ax0, ay1)], fill=ink, width=3)
    nominal = [(ax0 + i * (ax1 - ax0) / 12, ay0 - 18 - i * 9) for i in range(13)]
    gust = [(x, yy + (-26 if i % 3 else 22)) for i, (x, yy) in enumerate(nominal)]
    draw.line(nominal, fill=(110, 220, 160), width=5)
    draw.line(gust, fill=(255, 140, 120), width=5)
    draw.text((ax0 + 20, ay1 + 6), "nominal (schematic)", font=f, fill=(110, 220, 160))
    draw.text((ax0 + 20, ay1 + 52), "gust test (schematic)", font=f, fill=(255, 140, 120))
    return y + 260


def draw_bars(draw, y, ink, metrics):
    """metrics: list of (label, fraction_of_bar_width, value_text)."""
    f_label, f_val = load_font(32), load_font(36)
    x0, x1 = 110, W - 110 - 430
    for label, frac, val in metrics:
        draw.text((x0, y), label, font=f_label, fill=ink)
        y += 46
        draw.rectangle([x0, y, x1, y + 44], outline=ink, width=2)
        draw.rectangle([x0, y, x0 + int((x1 - x0) * frac), y + 44], fill=ACCENT)
        draw.text((x1 + 24, y + 4), val, font=f_val, fill=ink)
        y += 78
    return y + 6


# --- reusable schematics (media panels) --------------------------------------

def draw_slipstream_panel(draw, ink, labels=None):
    lab = {"tag": "Schematic — recreated", "envelope": "Envelope",
           "propeller": "Propeller", "slipstream": "Slipstream",
           "rudder": "Rudder", "yaw1": "yaw authority at",
           "yaw2": "near-zero airspeed", **(labels or {})}
    x0, y0, x1, y1 = PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H
    draw.rectangle([x0, y0, x1, y1], outline=ink, width=3)
    f = load_font(27)
    draw.text((x1 - 20 - draw.textlength(lab["tag"], font=f), y0 + 14), lab["tag"], font=f, fill=ACCENT)
    draw.ellipse([1350, 345, 1800, 480], outline=ink, width=5)
    draw.text((1485, 395), lab["envelope"], font=f, fill=ink)
    draw.rectangle([1500, 485, 1620, 520], outline=ink, width=4)
    draw.polygon([(1360, 380), (1260, 300), (1265, 385)], outline=ink, width=4)
    draw.polygon([(1360, 445), (1260, 525), (1265, 440)], outline=ink, width=4)
    draw.ellipse([1218, 320, 1242, 505], outline=ACCENT, width=5)
    draw.text((1120, 285), lab["propeller"], font=f, fill=ACCENT)
    for ly in (375, 412, 449):
        draw.line([(1218, ly), (1100, ly)], fill=ACCENT, width=4)
        draw.polygon([(1100, ly - 8), (1100, ly + 8), (1082, ly)], fill=ACCENT)
    draw.text((1370, 550), lab["slipstream"], font=f, fill=ACCENT)
    draw.polygon([(1105, 355), (1075, 405), (1075, 475), (1105, 455)], fill=ACCENT)
    draw.text((1075, 525), lab["rudder"], font=f, fill=ink)
    draw.text((1075, 620), lab["yaw1"], font=f, fill=ink)
    draw.text((1075, 653), lab["yaw2"], font=f, fill=ink)
    return y1


def draw_fuzzy_panel(draw, ink, labels=None):
    lab = {"tag": "Schematic — recreated", "airship": "Airship",
           "payload": "Payload", "swing": "swing",
           "controller": "Fuzzy logic controller", "sensors": "sensors",
           **(labels or {})}
    x0, y0, x1, y1 = PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H
    draw.rectangle([x0, y0, x1, y1], outline=ink, width=3)
    f = load_font(27)
    draw.text((x1 - 20 - draw.textlength(lab["tag"], font=f), y0 + 14), lab["tag"], font=f, fill=ACCENT)
    draw.ellipse([1240, 335, 1760, 465], outline=ink, width=5)
    draw.polygon([(1255, 365), (1160, 315), (1165, 400)], outline=ink, width=4)
    draw.text((1440, 385), lab["airship"], font=f, fill=ink)
    cx = 1480
    draw.line([(cx - 90, 460), (cx - 50, 575)], fill=ink, width=4)
    draw.line([(cx + 90, 460), (cx + 50, 575)], fill=ink, width=4)
    draw.rectangle([1355, 575, 1605, 640], outline=ACCENT, width=5)
    draw.text((1388, 596), lab["payload"], font=f, fill=ACCENT)
    draw.arc([1300, 440, 1660, 600], start=205, end=335, fill=ACCENT, width=3)
    draw.text((1135, 515), lab["swing"], font=f, fill=ACCENT)
    draw.rectangle([1245, 675, 1645, 745], outline=ink, width=4)
    draw.text((1268, 698), lab["controller"], font=load_font(25), fill=ink)
    draw.line([(cx, 640), (cx, 670)], fill=ink, width=4)
    draw.polygon([(cx - 10, 658), (cx + 10, 658), (cx, 674)], fill=ink)
    draw.line([(1755, 400), (1755, 710), (1645, 710)], fill=ink, width=4)
    draw.text((1630, 468), lab["sensors"], font=f, fill=ink)
    return y1


SCHEMATICS = {"slipstream": draw_slipstream_panel, "fuzzy": draw_fuzzy_panel}


class Episode:
    def __init__(self, ep_dir):
        self.dir = os.path.abspath(ep_dir)
        self.frames = os.path.join(self.dir, "frames")
        self.audio = os.path.join(self.dir, "audio")
        self.clips = os.path.join(self.dir, "clips")
        self.media_dir = os.path.join(self.dir, "media")
        cfg_path = os.path.join(self.dir, "episode.json")
        if not os.path.isfile(cfg_path):
            sys.exit(f"episode config missing: {cfg_path}")
        with open(cfg_path) as f:
            self.cfg = json.load(f)
        self.week = self.cfg.get("week", os.path.basename(self.dir))
        self.model = piper_model_for(self.cfg)
        self.framing = self.cfg.get("framing", "panel")
        self.sentence_silence = float(self.cfg.get("sentence_silence", 0.5))
        self.trailing_pad = float(self.cfg.get("trailing_pad_s", 0.5))
        self.clean_s = min(7.0, max(3.0, float(self.cfg.get("clean_s", 5.0))))
        self.tts_engine = self.cfg.get("tts_engine", "piper")
        self.tts_python = os.path.expanduser(
            self.cfg.get("tts_python", "~/projects/chatterbox/venv/bin/python"))
        self.tts_language_id = self.cfg.get(
            "tts_language_id",
            "de" if str(self.cfg.get("language", "")).startswith("de") else "en")
        self.tts_voice_prompt = self.cfg.get("tts_voice_prompt", "")
        self.tts_model = self.cfg.get("tts_model", "v3")
        self.tts_seed = int(self.cfg.get("tts_seed", 42))
        self.footer_left = self.cfg.get(
            "footer_left", f"OpenAirship Weekly {self.week} | {self.cfg.get('window_label', '')}".rstrip(" |"))
        self.scenes = self.cfg["scenes"]
        for i, s in enumerate(self.scenes, 1):
            s.setdefault("id", f"s{i:02d}")
            s.setdefault("layout", "standard")
        self._video_frame_cache = {}

    def resolve(self, path):
        """Repo-relative -> absolute; also try episode-relative."""
        for base in (REPO, self.dir):
            p = os.path.join(base, path)
            if os.path.isfile(p):
                return p
        return os.path.join(REPO, path)  # for a clear missing-file error later

    def footer(self, draw, right_text):
        f = load_font(28)
        draw.line([(80, 990), (W - 80, 990)], fill=INK, width=2)
        lw = draw.textlength(self.footer_left, font=f)
        draw.text((80, 1002), self.footer_left, font=f, fill=INK)
        tw = draw.textlength(right_text, font=f)
        assert tw <= 900 and lw + tw < W - 200, \
            f"footer overflow: left {lw:.0f}px + right {tw:.0f}px ({right_text})"
        draw.text((W - 80 - tw, 1002), right_text, font=f, fill=ACCENT)

    # -- slide rendering ------------------------------------------------------

    def video_frame_path(self, media):
        """Extract (once) the still frame used on the slide for a video panel."""
        src = self.resolve(media["file"])
        key = (src, media.get("frame_at", 12))
        if key not in self._video_frame_cache:
            out = os.path.join(self.media_dir,
                               os.path.splitext(os.path.basename(src))[0] + "-frame.jpg")
            run(["ffmpeg", "-y", "-v", "error", "-ss", str(media.get("frame_at", 12)),
                 "-i", src, "-frames:v", "1", "-q:v", "2", out])
            self._video_frame_cache[key] = out
        return self._video_frame_cache[key]

    def draw_media_panel(self, img, draw, media, ink):
        from PIL import ImageDraw
        kind = media["kind"]
        if kind == "image":
            bottom = paste_contain(img, self.resolve(media["file"]),
                                   (PANEL_X, PANEL_Y, PANEL_W, PANEL_H))
        elif kind == "video":
            paste_cover(img, self.video_frame_path(media), VIDEO_PANEL)
            ImageDraw.Draw(img).rectangle(
                [VIDEO_PANEL[0], VIDEO_PANEL[1], VIDEO_PANEL[0] + VIDEO_PANEL[2] - 1,
                 VIDEO_PANEL[1] + VIDEO_PANEL[3] - 1], outline=ink, width=3)
            bottom = VIDEO_PANEL[1] + VIDEO_PANEL[3]
        elif kind == "schematic":
            bottom = SCHEMATICS[media["name"]](draw, ink, media.get("labels"))
        else:
            raise ValueError(f"unknown media kind {kind!r} in {media}")
        f = load_font(25)
        y = bottom + 14
        for block in media.get("credit", []):
            for wl in wrap(draw, block, f, PANEL_W):
                assert y < 965, f"credit overflow at y={y}: {block}"
                draw.text((PANEL_X, y), wl, font=f, fill=ACCENT if ink == INK else ink)
                y += 34
            y += 4
        return y

    def draw_thumbs(self, img, draw, y, ink, thumbs):
        from PIL import ImageDraw
        n = len(thumbs)
        gap = 25
        tw = (W - 220 - gap * (n - 1)) // n
        th = 185
        x = 110
        for p in thumbs:
            paste_cover(img, self.resolve(p), (x, y, tw, th))
            ImageDraw.Draw(img).rectangle([x, y, x + tw, y + th], outline=ink, width=2)
            x += tw + gap
        return y + th + 16

    def fullscreen_media(self, scene):
        """True when this scene's placed image/video is shown full screen."""
        if self.framing != "fullscreen":
            return False
        if scene.get("slideshow"):
            return True
        return (scene.get("media") or {}).get("kind") in ("image", "video")

    def render_overlay(self, scene, media=None, suffix=""):
        """Transparent text/credit overlay composited over full-screen media.

        Title_photo scenes get a centred title over a translucent dark
        veil; other media scenes get a top bar (title + bullets) and a
        bottom bar (credit + footer) so the media itself stays uncovered
        between the bars.
        """
        from PIL import Image, ImageDraw
        idx = scene["id"]
        media = media if media is not None else scene.get("media")
        ink = (245, 245, 240, 255)
        accent = (255, 199, 64, 255)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        bar = (8, 20, 36, 190)
        if scene.get("layout") == "title_photo":
            draw.rectangle([0, 0, W, H], fill=(0, 0, 0, 150))
            y = 290
            for line in scene["title"]:
                draw_center(draw, W // 2, y, line, load_font(72), accent)
                y += 95
            y += 30
            for line in scene.get("body", []):
                draw_center(draw, W // 2, y, line, load_font(36), ink)
                y += 58
            # Photo credit for title backgrounds is drawn separately by
            # render_credit_strip (visible from the first frame).
            assert y < 960, f"{idx} title overflow"
        else:
            # Slim top bar with the title only; bullets + credit + footer
            # stack in the bottom bar so as much of the media as possible
            # stays uncovered in between.
            f_title, f_body, f_credit, f_foot = (load_font(48), load_font(34),
                                                 load_font(25), load_font(28))
            bullet_lines = []
            for bullet in scene.get("bullets", scene.get("body", [])):
                wrapped = wrap(draw, bullet, f_body, W - 180)
                assert len(wrapped) <= 2, f"{idx} bullet wraps to {len(wrapped)} lines: {bullet}"
                bullet_lines.append(wrapped)
            credit_lines = []
            for block in (media or {}).get("credit", []):
                credit_lines += wrap(draw, block, f_credit, W - 180)
            n_bul = sum(len(x) for x in bullet_lines)
            bottom_title = scene.get("overlay") == "bottom" or (media or {}).get("overlay") == "bottom"
            # "overlay": "bottom" stacks the title into the bottom bar and
            # leaves the top of the media uncovered (for wide stills whose
            # legend sits at the top edge during a horizontal pan).
            title_h = len(scene["title"]) * 62 + 18 if bottom_title else 0
            top_h = 0 if bottom_title else 30 + len(scene["title"]) * 62 + 22
            # Content (bullets/credit) ends at y=880; below that stays the
            # burned-in subtitle zone (MarginV 115, ~y915-985) so subtitles
            # never collide with the credit lines.
            bot_top = 880 - len(credit_lines) * 33 - 14 - n_bul * 48 - title_h - 22
            assert bot_top > top_h + 80, f"{idx} overlay bars meet (top {top_h}px, bottom from {bot_top}px)"
            if top_h:
                draw.rectangle([0, 0, W, top_h], fill=bar)
                y = 30
                for line in scene["title"]:
                    draw_center(draw, W // 2, y, line, f_title, accent)
                    y += 62
            draw.rectangle([0, bot_top, W, H], fill=bar)
            y = bot_top + 22
            if bottom_title:
                for line in scene["title"]:
                    draw_center(draw, W // 2, y, line, f_title, accent)
                    y += 62
                y += 18
            for wrapped in bullet_lines:
                for wl in wrapped:
                    draw.text((90, y), "- " + wl if wl == wrapped[0] else "  " + wl,
                              font=f_body, fill=ink)
                    y += 48
            y += 14
            for wl in credit_lines:
                draw.text((90, y), wl, font=f_credit, fill=accent)
                y += 33
            draw.line([(80, 990), (W - 80, 990)], fill=ink, width=2)
            lw = draw.textlength(self.footer_left, font=f_foot)
            draw.text((80, 1002), self.footer_left, font=f_foot, fill=ink)
            right = scene.get("footer", "")
            tw = draw.textlength(right, font=f_foot)
            assert tw <= 900 and lw + tw < W - 200, f"{idx} footer overflow: left {lw:.0f}px + right {tw:.0f}px"
            draw.text((W - 80 - tw, 1002), right, font=f_foot, fill=accent)
        if scene.get("layout") == "title_photo":
            f_foot = load_font(28)
            draw.line([(80, 990), (W - 80, 990)], fill=ink, width=2)
            lw = draw.textlength(self.footer_left, font=f_foot)
            draw.text((80, 1002), self.footer_left, font=f_foot, fill=ink)
            right = scene.get("footer", "")
            tw = draw.textlength(right, font=f_foot)
            assert tw <= 900 and lw + tw < W - 200, f"{idx} footer overflow: left {lw:.0f}px + right {tw:.0f}px"
            draw.text((W - 80 - tw, 1002), right, font=f_foot, fill=accent)
        suffix = suffix or ""
        out = os.path.join(self.frames, f"{idx}{suffix}_overlay.png")
        img.save(out)
        print("overlay", out)
        return out

    def render_credit_strip(self, scene, media=None):
        """Always-visible photo-credit strip for title-background images.

        Attribution outranks the clean window: the strip is composited
        without any fade, from the first frame, while the title overlay
        itself still waits for the clean window.
        """
        from PIL import Image, ImageDraw
        idx = scene["id"]
        media = media if media is not None else scene.get("media")
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        f = load_font(27)
        lines = []
        for block in (media or {}).get("credit", []):
            lines += wrap(draw, block, f, W - 160)
        if lines:
            bar_h = 18 + len(lines) * 36 + 14
            draw.rectangle([0, 0, W, bar_h], fill=(8, 20, 36, 210))
            y = 18
            for wl in lines:
                draw_center(draw, W // 2, y, wl, f, (255, 199, 64, 255))
                y += 36
        out = os.path.join(self.frames, f"{idx}_credit.png")
        img.save(out)
        print("credit strip", out)
        return out

    def render_slide(self, scene, media_override=None, suffix=""):
        from PIL import Image, ImageDraw
        idx = scene["id"]
        media = media_override if media_override is not None else scene.get("media")
        archival = scene.get("archival", False)
        layout = scene.get("layout", "standard")
        img = Image.new("RGB", (W, H), ARCH_BG if archival else BG)
        draw = ImageDraw.Draw(img)
        ink = ARCH_INK if archival else INK
        has_media = media is not None
        text_x = 110
        text_w = 900 if has_media else W - 200
        body_font = load_font(36) if has_media else load_font(38)

        if layout == "title_photo":
            paste_cover(img, self.resolve(media["file"]), (0, 0, W, H))
            overlay = Image.new("RGBA", (W, H), (0, 0, 0, 178))
            img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
            draw = ImageDraw.Draw(img)
            y = 290
            for line in scene["title"]:
                draw_center(draw, W // 2, y, line, load_font(72), ACCENT)
                y += 95
            y += 30
            for line in scene.get("body", []):
                draw_center(draw, W // 2, y, line, load_font(36), INK)
                y += 58
            assert y < 960, f"{idx} title overflow"
            self.footer(draw, scene.get("footer", ""))
            out = os.path.join(self.frames, f"{idx}{suffix}.png")
            img.save(out)
            print("slide", out)
            return out

        if archival:
            draw.rectangle([48, 48, W - 48, H - 48], outline=ink, width=4)
            draw.rectangle([66, 66, W - 66, 960], outline=ink, width=2)
        y = 120 if archival else 80
        for line in scene["title"]:
            draw_center(draw, text_x + text_w // 2 if has_media else W // 2, y, line,
                        load_font(54), ACCENT if not archival else ARCH_INK)
            y += 70
        y += 30
        for bullet in scene.get("bullets", scene.get("body", [])):
            wrapped = wrap(draw, bullet, body_font, text_w)
            assert len(wrapped) <= 2, f"{idx} bullet wraps to {len(wrapped)} lines: {bullet}"
            for wl in wrapped:
                draw.text((text_x, y), ("- " if wl == wrapped[0] else "  ") + wl,
                          font=body_font, fill=ink)
                y += 54
            y += 8
        chart = scene.get("chart")
        if chart == "route":
            y = draw_route(draw, y, ink, text_x, text_x + text_w, scene.get("route"))
        elif chart == "trajectory":
            y = draw_trajectory(draw, y, ink, text_x, text_x + text_w)
        elif chart == "bars":
            y = draw_bars(draw, y, ink, scene.get("bars", []))
        elif chart:
            raise ValueError(f"unknown chart {chart!r}")
        for note in scene.get("notes", []):
            for wl in wrap(draw, note, load_font(30), text_w):
                draw.text((text_x, y), wl, font=load_font(30),
                          fill=ACCENT if not archival else ARCH_INK)
                y += 44
            y += 6
        if layout == "agenda" and scene.get("thumbs"):
            y = self.draw_thumbs(img, draw, y, ink, scene["thumbs"])
        if has_media:
            self.draw_media_panel(img, draw, media, ink)
        assert y < 960, f"{idx} content overflow: y={y}"
        if archival:
            f = load_font(28)
            draw.line([(110, 978), (W - 110, 978)], fill=ink, width=2)
            draw.text((110, 990), scene.get("footer_left", self.footer_left), font=f, fill=ink)
            tw = draw.textlength(scene.get("footer", ""), font=f)
            draw.text((W - 110 - tw, 990), scene.get("footer", ""), font=f, fill=ink)
        else:
            self.footer(draw, scene.get("footer", ""))
        out = os.path.join(self.frames, f"{idx}{suffix}.png")
        img.save(out)
        print("slide", out, f"(content ends y={y})")
        return out

    # -- docs ------------------------------------------------------------------

    def write_json_docs(self):
        scenes = []
        for s in self.scenes:
            entry = {
                "id": s["id"],
                "title": s.get("title_text", " ".join(s.get("title", []))),
                "narration": s["narration"],
                "visual": s.get("visual", ""),
                "source_ids": s.get("source_ids", []),
                "wav": [f"audio/{s['id']}.wav"],
                "media_files": s.get("media_files", []),
                "media_credit": s.get("media_credit", ""),
            }
            if s.get("slideshow"):
                entry["slideshow_frames"] = [f"frames/{s['id']}.png", f"frames/{s['id']}b.png"]
            media = s.get("media") or {}
            if self.framing == "fullscreen":
                framing = {"mode": "fullscreen", "clean_s": self.clean_s}
                if media.get("kind") == "image":
                    framing["pan"] = pan_filter(*image_size(self.resolve(media["file"])), 1.0)[1]
                if s.get("slideshow"):
                    framing["pan"] = [pan_filter(*image_size(self.resolve(m["file"])), 1.0)[1]
                                      for m in s["slideshow"]]
                entry["framing"] = framing
            if media.get("kind") == "video":
                rect = [0, 0, W, H] if self.framing == "fullscreen" else list(VIDEO_PANEL)
                entry["fullscreen_video" if self.framing == "fullscreen" else "video_panel"] = {
                    "file": media["file"],
                    "source_start_s": media["trim"][0], "source_end_s": media["trim"][1],
                    "rect_px": rect, "muted": True,
                    "label": media.get("label", ""),
                }
            scenes.append(entry)
        with open(os.path.join(self.dir, "scenes.json"), "w") as f:
            json.dump(scenes, f, indent=2, ensure_ascii=False)
            f.write("\n")
        with open(os.path.join(self.dir, "sources.json"), "w") as f:
            json.dump(self.cfg.get("sources", []), f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"wrote scenes.json ({len(scenes)} scenes) and sources.json ({len(self.cfg.get('sources', []))} entries)")

    def copy_placed_media(self):
        """Copy placed research-asset media into episode media/ (provenance)."""
        os.makedirs(self.media_dir, exist_ok=True)
        seen = set()

        def visit(media):
            if not media:
                return
            kind = media.get("kind")
            if kind in ("image", "video"):
                src = self.resolve(media["file"])
                assert os.path.isfile(src), f"placed media missing: {src} (config file: {media['file']})"
                base = os.path.basename(src)
                if "assets-local" in src and base not in seen:
                    shutil.copy2(src, os.path.join(self.media_dir, base))
                    seen.add(base)
            elif kind == "schematic":
                return

        for s in self.scenes:
            visit(s.get("media"))
            for m in s.get("slideshow", []):
                visit(m)
            for t in s.get("thumbs", []):
                visit({"kind": "image", "file": t})

    def chatterbox_sentence_wavs(self, scenes_sentences):
        """Generate (or reuse) per-sentence WAVs via the Chatterbox worker.

        Returns {job_id: wav_path}; job ids are "<scene>_<index>". Outputs
        are cached by a hash of model/language/voice/seed/text, so reruns
        and repeated sentences reuse audio files.
        """
        cache_dir = os.path.join(self.audio, "chatterbox-cache")
        os.makedirs(cache_dir, exist_ok=True)
        jobs, paths = [], {}
        for sid, sentences in scenes_sentences.items():
            for i, sent in enumerate(sentences):
                key = hashlib.sha1(
                    f"{self.tts_model}|{self.tts_language_id}|{self.tts_voice_prompt}"
                    f"|{self.tts_seed}|{sent}".encode()).hexdigest()[:16]
                out = os.path.join(cache_dir, f"{key}.wav")
                jid = f"{sid}_{i:02d}"
                jobs.append({"id": jid, "text": sent,
                             "language_id": self.tts_language_id, "out": out})
                paths[jid] = out
        manifest = os.path.join(cache_dir, "manifest.json")
        with open(manifest, "w") as f:
            json.dump(jobs, f, indent=2, ensure_ascii=False)
        worker = os.path.join(SCRIPT_DIR, "chatterbox_tts.py")
        # One worker process per scene: Chatterbox CPU generation grows
        # memory over many generate() calls in one process (OOM-killed
        # after ~10 sentences on this 15 GB workstation); restarting the
        # process per scene bounds it while cached WAVs carry over.
        by_scene = {}
        for job in jobs:
            by_scene.setdefault(job["id"].rsplit("_", 1)[0], []).append(job)
        for sid, scene_jobs in by_scene.items():
            smani = os.path.join(cache_dir, f"manifest_{sid}.json")
            with open(smani, "w") as f:
                json.dump(scene_jobs, f, indent=2, ensure_ascii=False)
            cmd = [self.tts_python, worker, "--manifest", smani,
                   "--voice-prompt", self.tts_voice_prompt,
                   "--model", self.tts_model, "--seed", str(self.tts_seed)]
            print("+", " ".join(cmd), flush=True)
            subprocess.run(cmd, check=True)
        return paths

    # -- clips / assembly --------------------------------------------------------

    def clip_kind(self, scene):
        if scene.get("slideshow"):
            return "slideshow"
        if (scene.get("media") or {}).get("kind") == "video":
            return "video"
        return "still"

    def build_clip(self, scene, dur):
        sid = scene["id"]
        frames = round(dur * 30)
        wav = os.path.join(self.audio, f"{sid}.wav")
        out = os.path.join(self.clips, f"c{sid[1:]}.mp4")
        enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30",
               "-c:a", "aac", "-b:a", "160k"]
        kind = self.clip_kind(scene)
        if self.framing == "fullscreen" and self.fullscreen_media(scene):
            fade_out = f"fade=t=out:st={dur - 0.4:.3f}:d=0.4"
            if scene.get("slideshow"):
                m1, m2 = scene["slideshow"]
                trans, f1 = 24, frames // 2 + 12
                f2, mid = frames - f1 + trans, dur / 2
                pf1 = pan_filter(*image_size(self.resolve(m1["file"])), f1 / 30)[0]
                pf2 = pan_filter(*image_size(self.resolve(m2["file"])), f2 / 30)[0]
                ov1 = os.path.join(self.frames, f"{sid}_overlay.png")
                ov2 = os.path.join(self.frames, f"{sid}b_overlay.png")
                off = mid - 0.4
                # Each half shows its image clean (no overlay) for clean_s
                # seconds first; overlay 1 fades out over the crossfade,
                # overlay 2 fades in clean_s after the crossfade completes.
                vf = (f"[0:v]{pf1},trim=end_frame={f1},format=yuv420p[s1];"
                      f"[1:v]{pf2},trim=end_frame={f2},format=yuv420p[s2];"
                      f"[s1][s2]xfade=transition=fade:duration=0.8:offset={off:.3f}[sx];"
                      f"[2:v]trim=end_frame={f1}[ovi1];"
                      f"[3:v]trim=end_frame={f2}[ovi2];"
                      + overlay_alpha_chain("ovi1", "o1", self.clean_s,
                                            fade_out_st=off, fade_out_dur=0.8)
                      + overlay_alpha_chain("ovi2", "o2", self.clean_s + 0.8)
                      + f"[o1][o2]xfade=transition=fade:duration=0.8:offset={off:.3f}[ov];"
                      f"[sx][ov]overlay=0:0,{fade_out},format=yuv420p[v]")
                run(["ffmpeg", "-y", "-v", "error",
                     "-loop", "1", "-framerate", "30", "-t", f"{f1 / 30:.3f}",
                     "-i", self.resolve(m1["file"]),
                     "-loop", "1", "-framerate", "30", "-t", f"{f2 / 30:.3f}",
                     "-i", self.resolve(m2["file"]),
                     "-loop", "1", "-framerate", "30", "-t", f"{f1 / 30:.3f}", "-i", ov1,
                     "-loop", "1", "-framerate", "30", "-t", f"{f2 / 30:.3f}", "-i", ov2,
                     "-i", wav,
                     "-filter_complex", vf, "-map", "[v]", "-map", "4:a",
                     "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
                return out
            media = scene["media"]
            ov = os.path.join(self.frames, f"{sid}_overlay.png")
            clean_eff = min(self.clean_s, max(0.0, dur - 2.0))
            if media["kind"] == "video":
                t0, t1 = media["trim"]
                loops, stretch = video_fill_plan(t1 - t0, dur)
                vf = (f"[0:v]trim=start={t0}:end={t0 + (t1 - t0) * loops},"
                      f"setpts={stretch:.6f}*(PTS-STARTPTS),fps=30,"
                      f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                      f"tpad=stop_mode=clone:stop_duration=5,trim=end_frame={frames},"
                      f"format=yuv420p[vv];"
                      f"[1:v]trim=end_frame={frames}[ovi];"
                      + overlay_alpha_chain("ovi", "ov", clean_eff)
                      + f"[vv][ov]overlay=0:0,{fade_out},format=yuv420p[v]")
                run(["ffmpeg", "-y", "-v", "error",
                     "-stream_loop", str(loops - 1), "-i", self.resolve(media["file"]),
                     "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", ov,
                     "-i", wav,
                     "-filter_complex", vf, "-map", "[v]", "-map", "2:a",
                     "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
                return out
            pf = pan_filter(*image_size(self.resolve(media["file"])), dur)[0]
            if scene.get("layout") == "title_photo":
                cred = os.path.join(self.frames, f"{sid}_credit.png")
                vf = (f"[0:v]{pf},trim=end_frame={frames},format=yuv420p[base];"
                      f"[1:v]trim=end_frame={frames}[ovi];"
                      + overlay_alpha_chain("ovi", "ov", clean_eff)
                      + f"[base][ov]overlay=0:0[tmp];"
                      f"[2:v]trim=end_frame={frames},format=yuva420p[cred];"
                      f"[tmp][cred]overlay=0:0,{fade_out},format=yuv420p[v]")
                run(["ffmpeg", "-y", "-v", "error",
                     "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}",
                     "-i", self.resolve(media["file"]),
                     "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", ov,
                     "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", cred,
                     "-i", wav,
                     "-filter_complex", vf, "-map", "[v]", "-map", "3:a",
                     "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
                return out
            vf = (f"[0:v]{pf},trim=end_frame={frames},format=yuv420p[base];"
                  f"[1:v]trim=end_frame={frames}[ovi];"
                  + overlay_alpha_chain("ovi", "ov", clean_eff)
                  + f"[base][ov]overlay=0:0,{fade_out},format=yuv420p[v]")
            run(["ffmpeg", "-y", "-v", "error",
                 "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}",
                 "-i", self.resolve(media["file"]),
                 "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", ov,
                 "-i", wav,
                 "-filter_complex", vf, "-map", "[v]", "-map", "2:a",
                 "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
            return out
        if kind == "video":
            media = scene["media"]
            x, y, w, h = VIDEO_PANEL
            t0, t1 = media["trim"]
            loops, stretch = video_fill_plan(t1 - t0, dur)
            vf = (f"[0:v]{zoompan_filter(frames, zoom=False)}[base];"
                  f"[1:v]trim=start={t0}:end={t0 + (t1 - t0) * loops},"
                  f"setpts={stretch:.6f}*(PTS-STARTPTS),"
                  f"fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                  f"tpad=stop_mode=clone:stop_duration=5,trim=end_frame={frames},format=yuv420p[vp];"
                  f"[base][vp]overlay={x}:{y}:shortest=0,fade=t=out:st={dur - 0.4:.3f}:d=0.4[v]")
            run(["ffmpeg", "-y", "-v", "error",
                 "-i", os.path.join(self.frames, f"{sid}.png"),
                 "-stream_loop", str(loops - 1), "-i", self.resolve(media["file"]),
                 "-i", wav,
                 "-filter_complex", vf, "-map", "[v]", "-map", "2:a",
                 "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
        elif kind == "slideshow":
            trans = 24
            f1 = frames // 2 + trans // 2
            f2 = frames - f1 + trans
            mid = dur / 2
            vf = (f"[0:v]{zoompan_filter(f1, fade_in=True)}[s1];"
                  f"[1:v]{zoompan_filter(f2, fade_in=False)}[s2];"
                  f"[s1][s2]xfade=transition=fade:duration=0.8:offset={mid - 0.4:.3f},"
                  f"fade=t=out:st={dur - 0.4:.3f}:d=0.4[v]")
            run(["ffmpeg", "-y", "-v", "error",
                 "-i", os.path.join(self.frames, f"{sid}.png"),
                 "-i", os.path.join(self.frames, f"{sid}b.png"), "-i", wav,
                 "-filter_complex", vf, "-map", "[v]", "-map", "2:a",
                 "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
        else:
            vf = f"[0:v]{zoompan_filter(frames, fade_out_st=dur - 0.4, zoom=self.framing != 'fullscreen')}[v]"
            run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(self.frames, f"{sid}.png"),
                 "-i", wav, "-filter_complex", vf, "-map", "[v]", "-map", "1:a",
                 "-af", f"apad=whole_dur={dur:.3f}", *enc, out])
        return out

    def assemble(self, durations):
        os.makedirs(self.clips, exist_ok=True)
        clips = [self.build_clip(s, durations[s["id"]]) for s in self.scenes]
        concat_list = os.path.join(self.clips, "concat.txt")
        with open(concat_list, "w") as f:
            for c in clips:
                f.write(f"file '{c}'\n")
        raw = os.path.join(self.dir, "raw-concat.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", concat_list,
             "-c", "copy", raw])
        # Exact narration timeline: concatenate the per-scene WAVs as PCM
        # instead of reusing the clips' AAC audio. Concatenating 39 encoded
        # tracks accumulated each clip's encoder priming, drifting the voice
        # ~2.6 s behind the visuals by the end (the final words fell past the
        # video's end and were cut).
        narration = os.path.join(self.dir, "narration-track.wav")
        concat_sentence_wavs(
            [os.path.join(self.audio, f"{s['id']}.wav") for s in self.scenes],
            0.0,
            narration,
        )
        out = subprocess.run(
            ["ffmpeg", "-i", narration, "-vn", "-af", "loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json",
             "-f", "null", "-"], capture_output=True, text=True, check=True)
        m = re.search(r"\{\s*\"input_i\".*?\}", out.stderr, re.S)
        meas = json.loads(m.group(0))
        print("loudnorm measured:", meas)
        final = os.path.join(self.dir, f"openairship-weekly-{self.week}.mp4")
        ln = (f"loudnorm=I=-14:TP=-1.8:LRA=11:measured_I={meas['input_i']}:"
              f"measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
              f"measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
        # Subtitles are shipped as an .srt sidecar for YouTube, not burned
        # into the picture (project style decision, see BRANDING.md).
        run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-i", narration,
             "-map", "0:v", "-map", "1:a",
             "-af", ln,
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ac", "2",
             "-movflags", "+faststart", final])
        for leftover in (raw, narration):
            if os.path.isfile(leftover):
                os.remove(leftover)
        total = sum(durations.values())
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{total * 0.25:.2f}", "-i", final,
             "-frames:v", "1", os.path.join(self.dir, "thumbnail.png")])
        print(f"assembled {final} (narration total {total:.2f}s); thumbnail at 25%")
        return meas


def concat_sentence_wavs(paths, sentence_silence, out_path):
    """Concatenate mono 16-bit sentence WAVs with silence between them.

    Returns the per-sentence durations (for exact subtitle cues).
    """
    sr, chunks, durs = None, [], []
    silence = None
    for i, p in enumerate(paths):
        with wave.open(p) as w:
            if w.getnchannels() != 1 or w.getsampwidth() != 2:
                raise ValueError(f"expected mono 16-bit wav, got {p}: "
                                 f"ch={w.getnchannels()} sw={w.getsampwidth()}")
            if sr is None:
                sr = w.getframerate()
                silence = b"\x00\x00" * int(sr * sentence_silence)
            elif w.getframerate() != sr:
                raise ValueError(f"sample-rate mismatch in {p}")
            durs.append(w.getnframes() / sr)
            chunks.append(w.readframes(w.getnframes()))
        if i < len(paths) - 1:
            chunks.append(silence)
    with wave.open(out_path, "wb") as o:
        o.setnchannels(1)
        o.setsampwidth(2)
        o.setframerate(sr)
        o.writeframes(b"".join(chunks))
    return durs


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_format", path], capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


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


def fmt_srt(t):
    h, m, s = int(t // 3600), int((t % 3600) // 60), t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def fmt_ass(t):
    h, m, s = int(t // 3600), int((t % 3600) // 60), t % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--episode", help="episode directory containing episode.json")
    g.add_argument("--week", help="ISO week, e.g. 2026-W49 (resolves videos/weekly/<week>)")
    ap.add_argument("--assemble", action="store_true",
                    help="also build clips, concat, loudnorm pass and final MP4")
    args = ap.parse_args()
    if not os.path.isfile(FONT_PATH):
        sys.exit(f"font missing: {FONT_PATH}")
    ep_dir = args.episode or os.path.join(SCRIPT_DIR, "weekly", args.week)
    ep = Episode(ep_dir)
    if ep.tts_engine == "chatterbox":
        if not os.path.isfile(ep.tts_python):
            sys.exit(f"chatterbox python missing: {ep.tts_python}")
        if not ep.tts_voice_prompt:
            sys.exit("tts_voice_prompt missing in episode.json (chatterbox engine)")
    elif not os.path.isfile(ep.model):
        sys.exit(f"piper model missing: {ep.model}")
    os.makedirs(ep.frames, exist_ok=True)
    os.makedirs(ep.audio, exist_ok=True)
    os.makedirs(ep.media_dir, exist_ok=True)
    ep.copy_placed_media()
    ep.write_json_docs()
    for s in ep.scenes:
        if ep.fullscreen_media(s):
            if s.get("slideshow"):
                ep.render_overlay(s, media=s["slideshow"][0])
                ep.render_overlay(s, media=s["slideshow"][1], suffix="b")
            else:
                ep.render_overlay(s)
                if s.get("layout") == "title_photo":
                    ep.render_credit_strip(s)
        elif s.get("slideshow"):
            ep.render_slide(s, media_override=s["slideshow"][0])
            ep.render_slide(s, media_override=s["slideshow"][1], suffix="b")
        else:
            ep.render_slide(s)
    durations, cues = {}, []
    t_cursor = 0.0
    sent_paths = {}
    if ep.tts_engine == "chatterbox":
        all_sents = {s["id"]: split_sentences(s["narration"]) for s in ep.scenes}
        sent_paths = ep.chatterbox_sentence_wavs(all_sents)
    for s in ep.scenes:
        sid = s["id"]
        txt_path = os.path.join(ep.audio, f"{sid}.txt")
        raw_path = os.path.join(ep.audio, f"{sid}.raw.wav")
        wav_path = os.path.join(ep.audio, f"{sid}.wav")
        old_txt = None
        if os.path.isfile(txt_path):
            with open(txt_path) as f:
                old_txt = f.read()
        with open(txt_path, "w") as f:
            f.write(s["narration"] + "\n")
        if ep.tts_engine == "chatterbox":
            sentences = split_sentences(s["narration"])
            paths = [sent_paths[f"{sid}_{i:02d}"] for i in range(len(sentences))]
            sent_durs = concat_sentence_wavs(paths, ep.sentence_silence, raw_path)
            raw_dur = probe_duration(raw_path)
            run(["ffmpeg", "-y", "-v", "error", "-i", raw_path,
                 "-af", f"apad=whole_dur={raw_dur + ep.trailing_pad:.3f}", wav_path])
            dur = probe_duration(wav_path)
            durations[sid] = dur
            t = t_cursor
            for sent, sd in zip(sentences, sent_durs):
                cues.append((t, t + sd, sent))
                t += sd + ep.sentence_silence
            t_cursor += dur
            print(f"{sid}: {dur:.2f}s (chatterbox, {len(sentences)} sentences, exact cues)")
            continue
        if (os.path.isfile(raw_path) and os.path.getsize(raw_path) > 0
                and old_txt == s["narration"] + "\n"):
            print(f"{sid}: reusing existing raw wav (narration unchanged)")
        else:
            subprocess.run(["piper", "-m", ep.model, "-i", txt_path, "-f", raw_path,
                            "--length-scale", "1.05",
                            "--sentence-silence", str(ep.sentence_silence)],
                           check=True, capture_output=True, text=True)
        raw_dur = probe_duration(raw_path)
        # Trailing pause after the item: pad every scene wav (regenerated
        # from the raw wav each run so pads never accumulate).
        run(["ffmpeg", "-y", "-v", "error", "-i", raw_path,
             "-af", f"apad=whole_dur={raw_dur + ep.trailing_pad:.3f}", wav_path])
        dur = probe_duration(wav_path)
        durations[sid] = dur
        speech_dur = max(dur - ep.trailing_pad, 0.0)
        sentences = split_sentences(s["narration"])
        total_chars = sum(len(x) for x in sentences) or 1
        t = t_cursor
        for sent in sentences:
            seg = speech_dur * len(sent) / total_chars
            cues.append((t, t + seg, sent))
            t += seg
        t_cursor += dur
        print(f"{sid}: {dur:.2f}s (speech {speech_dur:.2f}s + {ep.trailing_pad:.2f}s pad)"
              f"  sentences={len(sentences)}  chars={total_chars}")
    print(f"TOTAL narration: {t_cursor:.2f}s ({t_cursor/60:.2f} min)")
    with open(os.path.join(ep.dir, "subtitles.srt"), "w") as f:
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
    with open(os.path.join(ep.dir, "subtitles.ass"), "w") as f:
        f.write(ass_header)
        for a, b, text in cues:
            clean = text.replace("\\", "").replace("{", "").replace("}", "")
            f.write(f"Dialogue: 0,{fmt_ass(a)},{fmt_ass(b)},Default,,0,0,0,,{clean}\n")
    with open(os.path.join(ep.audio, "durations.json"), "w") as f:
        json.dump(durations, f, indent=2)
    print("wrote subtitles.srt, subtitles.ass, audio/durations.json")
    if args.assemble:
        ep.assemble(durations)


if __name__ == "__main__":
    main()
