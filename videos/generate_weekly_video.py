#!/usr/bin/env python3
"""Generate an OpenAirship Weekly episode video from an episode.json config.

Usage:
    python3 videos/generate_weekly_video.py --episode videos/weekly/2026-W49 [--assemble]
    python3 videos/generate_weekly_video.py --week 2026-W49 [--assemble]

The episode directory must contain episode.json (schema below). The script
renders 1920x1080 slides (Pillow, Nimbus Mono PS Bold), Piper narration
(existing wavs are reused when the narration text is unchanged), SRT/ASS
subtitles, and with --assemble: per-scene clips (still zoompan / slideshow
xfade / muted-video-panel overlay), concat, two-pass loudnorm, burned
subtitles, final MP4 and thumbnail. It writes scenes.json + sources.json
into the episode directory. See videos/README.md for the config schema.

episode.json schema:
{
  "week": "2026-W49",
  "window_label": "2026-11-30 to 2026-12-06",
  "scenes": [
    {"id": "s01", "layout": "title_photo",          # title_photo|standard|agenda
     "title": ["OPENAIRSHIP WEEKLY", "2026-W49"],   # title lines
     "body": [...],                                  # title_photo body lines (centered)
     "media": {"kind": "image", "file": "examples/.../01_hero.png", "credit": []},
     "footer": "AI-generated summary", "narration": "...",
     "source_ids": [], "title_text": "...", "visual": "...",
     "media_files": [...], "media_credit": "..."},
    {"id": "s02", "layout": "agenda", "title": ["AGENDA"], "bullets": [...],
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
import json
import os
import re
import shutil
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(SCRIPT_DIR)
FONT_PATH = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"
MODEL = os.path.expanduser("~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx")
W, H = 1920, 1080
BG = (14, 48, 78)
INK = (245, 245, 240)
ACCENT = (255, 199, 64)
ARCH_BG = (240, 234, 210)
ARCH_INK = (42, 36, 24)
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 1060, 238, 780, 545
VIDEO_PANEL = (1060, 238, 780, 439)  # 16:9, inside the media panel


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
    tag = "SCHEMATIC - NOT TO SCALE"
    draw.text((x1 - 16 - draw.textlength(tag, font=f), y + 12), tag, font=f, fill=ACCENT)
    cy = y + 95
    xa, xb = x0 + 110, x1 - 190
    for x, label in [(xa, route.get("from", "MOFFETT")), (xb, route.get("to", "CASTLE"))]:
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
    tag = "SCHEMATIC ONLY - NOT DATA"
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

def draw_slipstream_panel(draw, ink):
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


def draw_fuzzy_panel(draw, ink):
    x0, y0, x1, y1 = PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H
    draw.rectangle([x0, y0, x1, y1], outline=ink, width=3)
    f = load_font(27)
    tag = "SCHEMATIC - RECREATED"
    draw.text((x1 - 20 - draw.textlength(tag, font=f), y0 + 14), tag, font=f, fill=ACCENT)
    draw.ellipse([1240, 335, 1760, 465], outline=ink, width=5)
    draw.polygon([(1255, 365), (1160, 315), (1165, 400)], outline=ink, width=4)
    draw.text((1440, 385), "AIRSHIP", font=f, fill=ink)
    cx = 1480
    draw.line([(cx - 90, 460), (cx - 50, 575)], fill=ink, width=4)
    draw.line([(cx + 90, 460), (cx + 50, 575)], fill=ink, width=4)
    draw.rectangle([1355, 575, 1605, 640], outline=ACCENT, width=5)
    draw.text((1388, 596), "PAYLOAD", font=f, fill=ACCENT)
    draw.arc([1300, 440, 1660, 600], start=205, end=335, fill=ACCENT, width=3)
    draw.text((1135, 515), "swing", font=f, fill=ACCENT)
    draw.rectangle([1245, 675, 1645, 745], outline=ink, width=4)
    draw.text((1268, 698), "FUZZY LOGIC CONTROLLER", font=load_font(25), fill=ink)
    draw.line([(cx, 640), (cx, 670)], fill=ink, width=4)
    draw.polygon([(cx - 10, 658), (cx + 10, 658), (cx, 674)], fill=ink)
    draw.line([(1755, 400), (1755, 710), (1645, 710)], fill=ink, width=4)
    draw.text((1630, 468), "sensors", font=f, fill=ink)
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
        draw.text((80, 1002), self.footer_left, font=f, fill=INK)
        tw = draw.textlength(right_text, font=f)
        assert tw <= 900, f"footer overflow ({tw:.0f}px): {right_text}"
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
            bottom = SCHEMATICS[media["name"]](draw, ink)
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
            if media.get("kind") == "video":
                entry["video_panel"] = {
                    "file": media["file"],
                    "source_start_s": media["trim"][0], "source_end_s": media["trim"][1],
                    "rect_px": list(VIDEO_PANEL), "muted": True,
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
        if kind == "video":
            media = scene["media"]
            x, y, w, h = VIDEO_PANEL
            t0, t1 = media["trim"]
            vf = (f"[0:v]{zoompan_filter(frames, zoom=False)}[base];"
                  f"[1:v]trim=start={t0}:end={t1},setpts=PTS-STARTPTS,"
                  f"fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                  f"tpad=stop_mode=clone:stop_duration=60,trim=end_frame={frames},format=yuv420p[vp];"
                  f"[base][vp]overlay={x}:{y}:shortest=0,fade=t=out:st={dur - 0.4:.3f}:d=0.4[v]")
            run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(self.frames, f"{sid}.png"),
                 "-i", self.resolve(media["file"]), "-i", wav,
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
            vf = f"[0:v]{zoompan_filter(frames, fade_out_st=dur - 0.4)}[v]"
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
        out = subprocess.run(
            ["ffmpeg", "-i", raw, "-vn", "-af", "loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json",
             "-f", "null", "-"], capture_output=True, text=True, check=True)
        m = re.search(r"\{\s*\"input_i\".*?\}", out.stderr, re.S)
        meas = json.loads(m.group(0))
        print("loudnorm measured:", meas)
        final = os.path.join(self.dir, f"openairship-weekly-{self.week}.mp4")
        ln = (f"loudnorm=I=-14:TP=-1.8:LRA=11:measured_I={meas['input_i']}:"
              f"measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
              f"measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
        ass_rel = os.path.join(self.dir, "subtitles.ass").replace("\\", "/").replace(":", "\\:")
        run(["ffmpeg", "-y", "-v", "error", "-i", raw,
             "-vf", f"subtitles='{ass_rel}'", "-af", ln,
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ac", "2",
             "-movflags", "+faststart", final])
        if os.path.isfile(raw):
            os.remove(raw)
        total = sum(durations.values())
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{total * 0.25:.2f}", "-i", final,
             "-frames:v", "1", os.path.join(self.dir, "thumbnail.png")])
        print(f"assembled {final} (narration total {total:.2f}s); thumbnail at 25%")
        return meas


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
    if not os.path.isfile(MODEL):
        sys.exit(f"piper model missing: {MODEL}")
    ep_dir = args.episode or os.path.join(SCRIPT_DIR, "weekly", args.week)
    ep = Episode(ep_dir)
    os.makedirs(ep.frames, exist_ok=True)
    os.makedirs(ep.audio, exist_ok=True)
    os.makedirs(ep.media_dir, exist_ok=True)
    ep.copy_placed_media()
    ep.write_json_docs()
    for s in ep.scenes:
        if s.get("slideshow"):
            ep.render_slide(s, media_override=s["slideshow"][0])
            ep.render_slide(s, media_override=s["slideshow"][1], suffix="b")
        else:
            ep.render_slide(s)
    durations, cues = {}, []
    t_cursor = 0.0
    for s in ep.scenes:
        sid = s["id"]
        txt_path = os.path.join(ep.audio, f"{sid}.txt")
        wav_path = os.path.join(ep.audio, f"{sid}.wav")
        old_txt = None
        if os.path.isfile(txt_path):
            with open(txt_path) as f:
                old_txt = f.read()
        with open(txt_path, "w") as f:
            f.write(s["narration"] + "\n")
        if (os.path.isfile(wav_path) and os.path.getsize(wav_path) > 0
                and old_txt == s["narration"] + "\n"):
            print(f"{sid}: reusing existing wav (narration unchanged)")
        else:
            subprocess.run(["piper", "-m", MODEL, "-i", txt_path, "-f", wav_path,
                            "--length-scale", "1.05", "--sentence-silence", "0.35"],
                           check=True, capture_output=True, text=True)
        dur = probe_duration(wav_path)
        durations[sid] = dur
        sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+", s["narration"]) if x.strip()]
        total_chars = sum(len(x) for x in sentences) or 1
        t = t_cursor
        for sent in sentences:
            seg = dur * len(sent) / total_chars
            cues.append((t, t + seg, sent))
            t += seg
        t_cursor += dur
        print(f"{sid}: {dur:.2f}s  sentences={len(sentences)}  chars={total_chars}")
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
