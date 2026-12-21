# Music beds

Five 60-second instrumental beds for the weekly videos (and possibly the game),
generated locally with [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5)
on 2026-12-21.

| Track | Mood |
|---|---|
| `01_introduction.flac` | Atmospheric, mysterious, slowly building |
| `02_exposition.flac` | Calm, subtle piano and ambient pads |
| `03_investigation.flac` | Darker drones and restrained tension |
| `04_emotional.flac` | Warm strings and sparse piano |
| `05_conclusion.flac` | Reflective, uplifting cinematic ambience |

## How they were made

- Model: ACE-Step 1.5 (`acestep-v15-turbo` DiT), 8 diffusion steps,
  instrumental (`text2music`), 60 s, 48 kHz stereo FLAC.
- The exact prompts, seeds (101-105) and settings are in
  [`configs/`](configs/); the caption in each `.toml` is the complete prompt.
- Hardware: CPU-only box (no GPU), so generation took about 95 minutes per
  track (~8.3 hours in total). On a GPU machine it is seconds to minutes.
- Reproduce on an ACE-Step install:
  `uv run python cli.py --config configs/<name>.toml`

## Caveat

These have not been auditioned by the generating agent (it cannot listen to
audio); only duration, format and levels were verified (60 s, peak -1 dB).
Listen before using them in a video, and check the license terms of the model
outputs before publishing.
