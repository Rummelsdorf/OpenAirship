#!/usr/bin/env python3
"""Regenerates an episode's narration with Qwen3-TTS.

Run it with the Qwen3-TTS virtualenv, e.g.:

  /home/el/projects/Qwen3-TTS/.venv/bin/python videos/qwen_narrate.py \
      --episode videos/weekly/2026-year-review --speaker Aiden

It writes audio/sNN.raw.wav (PCM 16-bit mono) and sNN.txt for every scene.
generate_weekly_video.py then reuses those raw WAVs (it only re-synthesises
with Piper when the narration text changed), re-pads them and rebuilds the
subtitles and the episode.

Stock voice:
  --speaker Aiden --instruct "Energetic and excited documentary narration."
Voice clone (Base model, speaker-embedding mode by default):
  --clone-audio ref.wav [--clone-text "exact transcript"] [--icl]
"""

import argparse
import hashlib
import json
import os
import time

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--episode', required=True)
    parser.add_argument('--model', default='Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice')
    parser.add_argument('--speaker', default='Aiden')
    parser.add_argument('--instruct', default='')
    parser.add_argument('--language', default='English')
    parser.add_argument('--clone-audio', default=None)
    parser.add_argument('--clone-text', default=None)
    parser.add_argument('--icl', action='store_true',
                        help='with --clone-audio: use in-context cloning (needs --clone-text)')
    parser.add_argument('--batch-chars', type=int, default=3000,
                        help='max characters of narration per generation batch')
    parser.add_argument('--dtype', choices=('float32', 'bfloat16'), default='float32',
                        help='model dtype; bfloat16 halves the weight memory on CPU')
    parser.add_argument('--threads', type=int, default=0,
                        help='torch CPU threads (default: max(3, cpu count))')
    parser.add_argument('--limit', type=int, default=0,
                        help='only the first N scenes (smoke test)')
    parser.add_argument('--shortest-first', action='store_true',
                        help='generate the shortest scene texts first')
    parser.add_argument('--force', action='store_true',
                        help='regenerate scenes that already have matching raw wavs')
    args = parser.parse_args()

    threads = args.threads or max(3, os.cpu_count() or 4)
    torch.set_num_threads(threads)
    print(f'torch threads: {torch.get_num_threads()}', flush=True)

    episode = json.load(open(os.path.join(args.episode, 'episode.json')))
    scenes = episode['scenes']
    if args.limit:
        scenes = scenes[: args.limit]
    audio_dir = os.path.join(args.episode, 'audio')
    os.makedirs(audio_dir, exist_ok=True)

    if args.clone_audio:
        if args.model.endswith('CustomVoice'):
            args.model = 'Qwen/Qwen3-TTS-12Hz-0.6B-Base'
    dtype = torch.bfloat16 if args.dtype == 'bfloat16' else torch.float32
    model = Qwen3TTSModel.from_pretrained(args.model, device_map='cpu', dtype=dtype)

    clone_prompt = None
    if args.clone_audio:
        if args.icl and not args.clone_text:
            parser.error('--icl needs --clone-text')
        clone_prompt = model.create_voice_clone_prompt(
            ref_audio=args.clone_audio,
            ref_text=args.clone_text,
            x_vector_only_mode=not args.icl,
        )

    # Resume: only reuse a raw wav that this engine produced for the same
    # text and the same model/voice settings (a sidecar marker records that;
    # the old Piper wavs have no marker and are regenerated).
    voice = {
        'engine': 'qwen3-tts',
        'model': args.model,
        'speaker': args.speaker,
        'instruct': args.instruct,
        'clone_audio': args.clone_audio,
        'icl': bool(args.icl),
    }
    pending = []
    for scene in scenes:
        sid = scene['id']
        raw = os.path.join(audio_dir, f'{sid}.raw.wav')
        marker = os.path.join(audio_dir, f'{sid}.tts.json')
        text_sha = hashlib.sha256(scene['narration'].encode()).hexdigest()
        unchanged = False
        if os.path.isfile(marker):
            try:
                saved = json.load(open(marker))
                unchanged = saved.get('voice') == voice and saved.get('text_sha256') == text_sha
            except (json.JSONDecodeError, OSError):
                unchanged = False
        if not args.force and os.path.isfile(raw) and unchanged:
            print(f'{sid}: reusing existing raw wav', flush=True)
            continue
        pending.append(scene)
    scenes = pending
    if args.shortest_first:
        scenes = sorted(scenes, key=lambda scene: len(scene['narration']))
    print(f'{len(scenes)} scene(s) to generate', flush=True)

    # Batch scenes of similar length together: a batch is padded to its
    # longest text, so mixing a 10 s and an 80 s scene wastes most of the work.
    batches = []
    current = []
    for scene in scenes:
        lengths = [len(item['narration']) for item in current] + [len(scene['narration'])]
        similar = max(lengths) <= 1.5 * min(lengths) if lengths else True
        if current and (not similar or sum(lengths) > args.batch_chars):
            batches.append(current)
            current = []
        current.append(scene)
    if current:
        batches.append(current)

    done = 0
    started = time.time()
    for batch in batches:
        texts = [item['narration'] for item in batch]
        t0 = time.time()
        if clone_prompt is not None:
            wavs, sr = model.generate_voice_clone(
                text=texts,
                language=[args.language] * len(texts),
                voice_clone_prompt=clone_prompt,
            )
        else:
            kwargs = {}
            if args.instruct:
                kwargs['instruct'] = [args.instruct] * len(texts)
            wavs, sr = model.generate_custom_voice(
                text=texts,
                language=[args.language] * len(texts),
                speaker=[args.speaker] * len(texts),
                **kwargs,
            )
        for scene, wav in zip(batch, wavs):
            sid = scene['id']
            sf.write(os.path.join(audio_dir, f'{sid}.raw.wav'), wav, sr,
                     subtype='PCM_16')
            with open(os.path.join(audio_dir, f'{sid}.txt'), 'w') as f:
                f.write(scene['narration'] + '\n')
            with open(os.path.join(audio_dir, f'{sid}.tts.json'), 'w') as f:
                json.dump({
                    'voice': voice,
                    'text_sha256': hashlib.sha256(scene['narration'].encode()).hexdigest(),
                    'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
                }, f, indent=2)
            done += 1
        audio_s = sum(len(wav) / sr for wav in wavs)
        print(f'batch {done - len(batch) + 1}-{done}: {audio_s:.1f}s audio in '
              f'{time.time() - t0:.0f}s', flush=True)
    print(f'done: {done} scenes in {(time.time() - started) / 60:.1f} min', flush=True)


if __name__ == '__main__':
    main()
