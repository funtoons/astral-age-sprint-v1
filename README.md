# Astral Age Sprint: One Minute of Star Magic

[![Astral Age Sprint](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/funtoons/astral-age-sprint-v1/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/funtoons/astral-age-sprint-v1/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical pilot for an 80s New Age space magic fantasy series,
made entirely by its own program. Nebula skies, chrome pyramids, glowing
sigils, crystal caves and a star gate — with one original hooded traveller
who opens the video and returns, star in hand, to close it.

Everything is original and generated procedurally: no borrowed clips, art,
music, logos or characters, no real people.

## How it works

`generate_video.py` (Python + numpy + Pillow, deterministic, offline) draws
every frame from scratch — a seeded nebula, a twinkling starfield, the
hooded traveller, chrome geometry, rune sigils and crystals — synthesises a
60-second synth-pad soundtrack (Am–F–C–G pads, bass roots and a pentatonic
sparkle arpeggio), and muxes them with ffmpeg into `video.mp4`
(720×1280, 30 fps, H.264 + AAC). It then builds `keyframes.jpg`, the sheet
of 8 stills the judge sees, with the exact commands from the bounty rules.

```sh
python3 generate_video.py
```

`main.py` is the entrypoint make.fun runs (standard library only): it copies
`keyframes.jpg` to `/output/entry.png` and prints that path.

## Shots (8 × 7.5 s)

1. Hook — traveller under a crescent moon and nebula, "ASTRAL AGE"
2. The road of chrome — pyramids and a neon grid floor
3. The sigil wakens — rune ring and crystals
4. Starlight, answer me — the staff's star burst
5. Across the nebula sea — comet flight
6. The prism caves — rainbow light
7. The star gate opens — the climax portal
8. Callback — the same traveller, now holding the star

## Files

- `generate_video.py` — the program that made the video
- `video.mp4` — the finished 60-second vertical video
- `keyframes.jpg` — the 8-still sheet (1004×886)
- `main.py` — entrypoint for the make.fun sandbox
- `LICENSE` — MIT
