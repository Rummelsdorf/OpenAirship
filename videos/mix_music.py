#!/usr/bin/env python3
"""Mixes background music under an episode's narration, keeping speech clear.

One music bed is looped per chapter (a chapter is a contiguous scene range
mapped to a bed file), so the music follows the episode's structure instead
of cycling through every bed on a timer.

Usage:
  python3 videos/mix_music.py \
      --video videos/weekly/2026-year-review/openairship-weekly-2026-year-review.mp4 \
      --out   videos/weekly/2026-year-review/openairship-weekly-2026-year-review-music.mp4

Defaults to this chapter map (scene ids from episode.json):
  s01       -> 01_introduction.flac
  s02-s10   -> 02_exposition.flac
  s11-s23   -> 03_investigation.flac
  s24-s36   -> 04_emotional.flac
  s37-s38   -> 05_conclusion.flac
Override with --chapters "s01-s01:01_introduction.flac,s02-s10:02_exposition.flac".

What it does:
  1. Reads the scene timeline from episode.json + audio/durations.json and
     loops the chapter's bed for exactly that chapter's length.
  2. Normalises each bed to a target loudness with a measured static gain
     (no dynamic loudness pumping).
  3. Side-chain ducks the music under the narration with an ffmpeg
     sidechain compressor, so the music drops while someone speaks and
     recovers in the gaps.
  4. Mixes, limits to -1 dBFS true peak, and muxes with the unchanged
     video stream (H.264 copy, AAC audio).

The constants keep the voice dominant: the music sits ~10 dB under the
voice before ducking and ~16-20 dB under it while speaking, recovering in
the gaps.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

MUSIC_TARGET_LUFS = -24.0   # music level before ducking
CHAPTER_FADE_S = 0.8
MUSIC_FADE_IN_S = 4.0
MUSIC_FADE_OUT_S = 10.0
DUCK_THRESHOLD = 0.045
DUCK_RATIO = 5
DUCK_ATTACK_MS = 25
DUCK_RELEASE_MS = 500
LIMIT = 0.891              # -1 dBFS

DEFAULT_CHAPTERS = [
    ("s01", "s01", "01_introduction.flac"),
    ("s02", "s10", "02_exposition.flac"),
    ("s11", "s23", "03_investigation.flac"),
    ("s24", "s36", "04_emotional.flac"),
    ("s37", "s38", "05_conclusion.flac"),
]


def run(cmd):
    subprocess.run(cmd, check=True)


def capture(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stderr


def duration_s(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        text=True,
    )
    return float(out.strip())


def integrated_lufs(path):
    stderr = capture(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn",
         "-af", "loudnorm=print_format=json", "-f", "null", "-"]
    )
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.S)
    if not match:
        raise RuntimeError(f"could not measure loudness of {path}")
    return float(json.loads(match.group(0))["input_i"])


def parse_chapters(text):
    chapters = []
    for entry in text.split(","):
        entry = entry.strip()
        if not entry:
            continue
        scenes, bed = entry.split(":")
        first, last = scenes.split("-")
        chapters.append((first.strip(), last.strip(), bed.strip()))
    return chapters


def load_scene_timeline(episode_dir):
    episode = json.loads((episode_dir / "episode.json").read_text())
    durations = json.loads((episode_dir / "audio" / "durations.json").read_text())
    scene_ids = [scene["id"] for scene in episode["scenes"]]
    starts = {}
    t = 0.0
    for scene_id in scene_ids:
        starts[scene_id] = t
        t += float(durations.get(scene_id, 0.0))
    return scene_ids, starts, t


def resolve_chapters(spec, scene_ids, starts, total):
    resolved = []
    for first, last, bed in spec:
        if first not in starts or last not in starts:
            sys.exit(f"unknown scene id in chapter {first}-{last}")
        start = starts[first]
        last_index = scene_ids.index(last)
        end = starts[scene_ids[last_index + 1]] if last_index + 1 < len(scene_ids) else total
        resolved.append((start, end, bed))
    resolved.sort()
    # Warn about uncovered time instead of silently leaving silence.
    cursor = 0.0
    for start, end, bed in resolved:
        if start > cursor + 0.5:
            print(f"warning: no chapter covers {cursor:.1f}-{start:.1f} s")
        cursor = end
    if cursor < total - 0.5:
        print(f"warning: no chapter covers {cursor:.1f}-{total:.1f} s")
    return resolved


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--music-dir", default="videos/music")
    parser.add_argument("--episode-dir", default=None,
                        help="defaults to the video's directory")
    parser.add_argument("--chapters", default=None,
                        help='e.g. "s01-s01:01_introduction.flac,s02-s10:02_exposition.flac"')
    parser.add_argument("--mix-wav", default=None, help="also save the mixed audio")
    args = parser.parse_args()

    video = Path(args.video)
    out = Path(args.out)
    music_dir = Path(args.music_dir)
    episode_dir = Path(args.episode_dir) if args.episode_dir else video.parent

    length = duration_s(video)
    scene_ids, starts, timeline_total = load_scene_timeline(episode_dir)
    spec = parse_chapters(args.chapters) if args.chapters else DEFAULT_CHAPTERS
    chapters = resolve_chapters(spec, scene_ids, starts, timeline_total)
    print(f"episode: {video.name} ({length:.1f} s), {len(chapters)} chapters")

    bed_paths = sorted({music_dir / bed for _, _, bed in chapters})
    gains = {}
    for bed in bed_paths:
        gains[bed] = MUSIC_TARGET_LUFS - integrated_lufs(bed)
        print(f"  {bed.name}: {gains[bed]:+.1f} dB to reach {MUSIC_TARGET_LUFS} LUFS")

    # Pass 1: one looped bed per chapter, concatenated to the episode length.
    music_timeline = Path("/tmp/opencode/openairship_music_timeline.wav")
    music_timeline.parent.mkdir(parents=True, exist_ok=True)
    filters = []
    labels = []
    for i, (start, end, bed) in enumerate(chapters):
        chapter_length = end - start
        label = f"ch{i}"
        labels.append(label)
        filters.append(
            f"[{i}:a]atrim=0:{chapter_length:.3f},"
            f"afade=t=in:d={CHAPTER_FADE_S},"
            f"afade=t=out:st={max(0.0, chapter_length - CHAPTER_FADE_S):.3f}:d={CHAPTER_FADE_S},"
            f"volume={gains[music_dir / bed]:.2f}dB[{label}]"
        )
    filters.append(
        "".join(f"[{label}]" for label in labels)
        + f"concat=n={len(labels)}:v=0:a=1,"
        # Pad so the music never defines the end of the mix (the narration,
        # and finally the video, do).
        + "apad=pad_dur=5[music]"
    )
    cmd = ["ffmpeg", "-y", "-hide_banner"]
    for _, _, bed in chapters:
        cmd += ["-stream_loop", "-1", "-i", str(music_dir / bed)]
    cmd += ["-filter_complex", ";".join(filters), "-map", "[music]",
            "-c:a", "pcm_s16le", str(music_timeline)]
    run(cmd)
    for start, end, bed in chapters:
        print(f"  {start:7.1f}-{end:7.1f} s  {bed}")

    # Pass 2: duck the timeline under the narration and mix.
    filters = [
        f"[0:a]atrim=0:{length + 5:.3f},"
        f"afade=t=in:d={MUSIC_FADE_IN_S},"
        f"afade=t=out:st={max(0.0, length - MUSIC_FADE_OUT_S):.3f}:d={MUSIC_FADE_OUT_S},"
        f"highpass=f=45,"
        # Carve a little presence band out of the bed for the voice.
        f"equalizer=f=3000:width_type=q:w=1.2:g=-2.5[music]",
        "[1:a]aresample=48000,asplit=2[narr][key]",
        f"[music][key]sidechaincompress="
        f"threshold={DUCK_THRESHOLD}:ratio={DUCK_RATIO}:"
        f"attack={DUCK_ATTACK_MS}:release={DUCK_RELEASE_MS}[ducked]",
        "[ducked][narr]amix=inputs=2:duration=longest:normalize=0,"
        f"alimiter=limit={LIMIT}:level=false[mixed]",
    ]
    run([
        "ffmpeg", "-y", "-hide_banner",
        "-i", str(music_timeline),
        "-i", str(video),
        "-filter_complex", ";".join(filters),
        "-map", "1:v", "-map", "[mixed]",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(out),
    ])
    print(f"wrote {out}")

    if args.mix_wav:
        run(["ffmpeg", "-y", "-hide_banner", "-i", str(out), "-vn",
             "-c:a", "pcm_s16le", str(args.mix_wav)])
        print(f"wrote {args.mix_wav}")


if __name__ == "__main__":
    main()
