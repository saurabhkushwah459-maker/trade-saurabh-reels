# Cream akhbaar Reel engine (Trade Saurabh, from 26 Dec 2026)
Worked example: "2 Account क्यों ज़रूरी?" (videos/2026-12-26-shaam-2-account-kyon-zaroori.mp4). Copy this folder, then change:
1. `common.py` RAW: ElevenLabs word start times + on-screen Hinglish words, `|` = caption line. `vt()` = added holds (thumbnail 0.7 s, stamp, formula, IQ).
2. `index.html`: scenes (`mk(start,end)`), helpers pop / slam / rise / draw / photo. Keep masthead, strip, stamp, coin mascot, captions, progress line, page-turn hook and loop page. Change `--g` and strip text to the series colour/name. `mood(t)` sets the mascot's reactions.
3. `sound.py`: same cut points as `vt()`, SFX times. `logo()` is the fixed channel sound: never change it.
Render: `python3 shot.py s 0 5 12` (stills), then `python3 shot.py r 0 824 & python3 shot.py r 824 1647 & wait` (about 1 min), concat with ffmpeg, loudnorm to -14 LUFS.
Instagram cover = first frame cropped to y 240-1680 (1080x1440).

## orbital-stage/ (27 Dec 2026: "रोज़ Trade?")
Second worked example with two motion styles. Copy these three files over the base ones (fonts, photos and shot.py stay the same).
- Stage type: `act(parent, word, x, y, size, time, class, how)`, how = pop / slam / drop / spin / side. One word, one actor. `cross()` draws the red X in two strokes.
- Orbital: the `O3` scene. CSS 3D coin (15 stacked discs) in the middle, cards on a tilted orbit. `ph` moves by 1 to bring the next card to the front, always through `io()`. `fold` settles the cards into the formula frame.
