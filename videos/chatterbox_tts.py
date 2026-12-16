#!/usr/bin/env python3
"""Per-sentence WAV generation with Chatterbox Multilingual TTS.

Run this with the Chatterbox venv python (it imports torch/chatterbox):

    ~/projects/chatterbox/venv/bin/python videos/chatterbox_tts.py \
        --manifest jobs.json --voice-prompt <wav-or-url> [--model v3] [--seed 42]

Manifest format: [{"id": "...", "text": "...", "language_id": "de",
"out": "path/to.wav"}, ...]

The model is loaded once and a single reference voice is conditioned
once; every job is then generated with a deterministic per-job seed
(seed + manifest index). Jobs whose output file already exists and is
non-empty are skipped; if every job is cached the model is not loaded
at all. A URL voice prompt is downloaded once into
~/.cache/chatterbox-tts/.
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request


def ensure_prompt_path(prompt):
    if not prompt.startswith(("http://", "https://")):
        return prompt
    import pathlib
    cache = pathlib.Path.home() / ".cache" / "chatterbox-tts"
    cache.mkdir(parents=True, exist_ok=True)
    ext = os.path.splitext(prompt.split("?")[0])[1] or ".flac"
    dest = cache / (hashlib.sha1(prompt.encode()).hexdigest() + ext)
    if not dest.is_file() or dest.stat().st_size == 0:
        print(f"downloading voice prompt {prompt} -> {dest}", flush=True)
        urllib.request.urlretrieve(prompt, dest)
    return str(dest)


def main():
    os.environ.setdefault("TQDM_DISABLE", "1")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--voice-prompt", required=True,
                    help="reference voice wav path or URL (used for every job)")
    ap.add_argument("--model", default="v3", help="multilingual T3 model: v2|v3")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--exaggeration", type=float, default=0.5)
    args = ap.parse_args()

    with open(args.manifest) as f:
        jobs = json.load(f)
    todo = [(i, j) for i, j in enumerate(jobs)
            if not (os.path.isfile(j["out"]) and os.path.getsize(j["out"]) > 0)]
    if not todo:
        print(f"all {len(jobs)} jobs cached, model not loaded")
        return
    print(f"{len(todo)}/{len(jobs)} jobs to generate", flush=True)

    import torch
    import torchaudio as ta
    if args.device == "cpu":
        # The published checkpoints were saved from CUDA tensors; force
        # map_location=cpu so torch.load works on CPU-only machines.
        _torch_load = torch.load

        def _load_cpu(f, *a, **k):
            if not k.get("map_location"):
                k["map_location"] = torch.device("cpu")
            return _torch_load(f, *a, **k)

        torch.load = _load_cpu
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS

    prompt_path = ensure_prompt_path(args.voice_prompt)
    t0 = time.time()
    model = ChatterboxMultilingualTTS.from_pretrained(
        device=torch.device(args.device), t3_model=args.model)
    model.prepare_conditionals(prompt_path, exaggeration=args.exaggeration)
    print(f"model loaded in {time.time() - t0:.1f}s (sr={model.sr})", flush=True)

    import gc
    for idx, job in todo:
        t0 = time.time()
        torch.manual_seed(args.seed + idx)
        wav = model.generate(job["text"], language_id=job.get("language_id", "de"))
        os.makedirs(os.path.dirname(os.path.abspath(job["out"])), exist_ok=True)
        ta.save(job["out"], wav, model.sr)
        dur = wav.shape[1] / model.sr
        print(f"[{idx}] {job['id']}: {dur:.2f}s audio in {time.time() - t0:.1f}s "
              f"-> {job['out']}", flush=True)
        del wav
        gc.collect()
    print("done")


if __name__ == "__main__":
    main()
