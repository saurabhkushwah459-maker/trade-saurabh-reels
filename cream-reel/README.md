# Cream akhbaar Reel engine (Trade Saurabh, from 26 Dec 2026)
Worked example: "2 Account क्यों ज़रूरी?" (videos/2026-12-26-shaam-2-account-kyon-zaroori.mp4). Copy this folder, then change:
1. `common.py` RAW: ElevenLabs word start times + on-screen Hinglish words, `|` = caption line. `vt()` = added holds (thumbnail 0.7 s, stamp, formula, IQ).
2. `index.html`: scenes (`mk(start,end)`), helpers pop / slam / rise / draw / photo. Keep masthead, strip, stamp, coin mascot, captions, progress line, page-turn hook and loop page. Change `--g` and strip text to the series colour/name. `mood(t)` sets the mascot's reactions.
3. `sound.py`: same cut points as `vt()`, SFX times. `logo()` is the fixed channel sound: never change it.
Render: `python3 shot.py s 0 5 12` (stills), then `python3 shot.py r 0 824 & python3 shot.py r 824 1647 & wait` (about 1 min), concat with ffmpeg, loudnorm to -14 LUFS.
Instagram cover = first frame cropped to y 240-1680 (1080x1440).
