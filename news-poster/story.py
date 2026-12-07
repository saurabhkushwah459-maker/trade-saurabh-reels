#!/usr/bin/env python3
"""Makes the 15 s Instagram story video: story.jpg (square poster in a 1080x1920 frame) + BGM.
Usage: python3 story.py OUT_DIR [bgm_name]
Reads OUT_DIR/story.jpg, writes OUT_DIR/story.mp4. bgm_name = file stem in bgm/ (random if omitted)."""
import random, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = Path(sys.argv[1]).resolve()
tracks = sorted((HERE / "bgm").glob("*.mp3"))
bgm = next((t for t in tracks if len(sys.argv) > 2 and t.stem == sys.argv[2]), None) or random.choice(tracks)
DUR = 15
# slow push-in (1.00 -> 1.05) with fade in/out; music fades out at the end
vf = (f"scale=2160:-1,zoompan=z='min(1+0.05*on/({DUR}*30),1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
      f":d={DUR*30}:s=1080x1920:fps=30,fade=t=in:st=0:d=0.4,fade=t=out:st={DUR-0.6}:d=0.6,format=yuv420p")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(out / "story.jpg"), "-i", str(bgm),
                "-filter_complex", f"[0:v]{vf}[v];[1:a]atrim=0:{DUR},afade=t=out:st={DUR-1.5}:d=1.5,volume=0.9[a]",
                "-map", "[v]", "-map", "[a]", "-t", str(DUR), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out / "story.mp4")], check=True)
print("ok", out / "story.mp4", "bgm:", bgm.stem)
