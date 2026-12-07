#!/usr/bin/env python3
"""Trade Saurabh news poster renderer.

Usage: python3 render.py data.json OUT_DIR
Writes OUT_DIR/feed.jpg (1080x1350, Instagram feed post) and
OUT_DIR/square.jpg (1080x1080, used inside the story) and
OUT_DIR/story.jpg (1080x1920 story frame with the square poster in the middle).

data.json fields:
  slot: "morning" | "afternoon" | "evening"
  date_hi: e.g. "7 दिसंबर 2026 · सोमवार"
  kicker: short English label, e.g. "MARKET OPEN"
  headline: line 1 (white)
  headline_accent: line 2 (slot colour)
  stats: 0-3 items {label, value, change, dir: "up"|"down"|"flat"}
  learn: optional {term, meaning} - one beginner word from the news explained simply
  points: 2-3 short Hindi lines for "इसका मतलब?" (square uses the first 2)
  source: e.g. "स्रोत: PTI · 7 Dec 2026, 9:18 AM"
"""
import html, json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"

SLOTS = {
    "morning":   {"label": "☀️ सुबह की ख़बर", "accent": "#EF4444", "accent2": "#B91C1C"},
    "afternoon": {"label": "🌤️ दोपहर अपडेट", "accent": "#EF4444", "accent2": "#B91C1C"},
    "evening":   {"label": "🌙 शाम का हाल",  "accent": "#EF4444", "accent2": "#B91C1C"},
}
DIR = {"up": ("#22C55E", "▲"), "down": ("#EF4444", "▼"), "flat": ("#9CA3AF", "●")}


def esc(s):
    return html.escape(str(s or ""))


def font_css():
    out = []
    for w in (400, 700, 800):
        out.append(f"@font-face{{font-family:MuktaL;font-weight:{w};src:url('{(FONTS / f'mukta-latin-{w}-normal.woff2').as_uri()}')}}")
        out.append(f"@font-face{{font-family:MuktaD;font-weight:{w};src:url('{(FONTS / f'mukta-devanagari-{w}-normal.woff2').as_uri()}')}}")
    return "\n".join(out)


def poster_html(d, mode):
    s = SLOTS.get(d.get("slot"), SLOTS["morning"])
    sq = mode == "square"
    W, H = (1080, 1080) if sq else (1080, 1350)
    stats = d.get("stats", [])[:3]
    points = d.get("points", [])[: (2 if sq else 3)]
    stat_html = ""
    for st in stats:
        col, arrow = DIR.get(st.get("dir", "flat"), DIR["flat"])
        stat_html += (
            f'<div class="stat" style="border-top-color:{col}"><div class="sl">{esc(st.get("label"))}</div>'
            f'<div class="sv">{esc(st.get("value"))}</div>'
            f'<div class="sc" style="color:{col}">{arrow} {esc(st.get("change"))}</div></div>'
        )
    lr = d.get("learn") or {}
    learn_html = (f'<div class="learn"><div class="lt">📘 सीखो: {esc(lr.get("term"))} क्या है?</div>'
                  f'<div class="lm">{esc(lr.get("meaning"))}</div></div>') if lr.get("term") else ""
    pts = "".join(f'<li><span class="dot"></span>{esc(p)}</li>' for p in points)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
{font_css()}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:linear-gradient(160deg,#2A0A0C 0%,#12070A 45%,#0B0F17 100%);color:#F3F4F6;font-family:MuktaL,MuktaD,sans-serif;position:relative;overflow:hidden}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:54px 54px}}
.glow{{position:absolute;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,{s['accent']}26,transparent 65%);top:-380px;right:-320px}}
.bar{{position:absolute;left:0;top:0;width:100%;height:12px;background:linear-gradient(90deg,{s['accent']},{s['accent2']})}}
.wrap{{position:relative;padding:{'54px 64px' if sq else '66px 72px'};height:100%;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.tag{{background:#DC2626;color:#fff;font-weight:800;font-size:{'24px' if sq else '27px'};letter-spacing:3px;padding:7px 18px;border-radius:8px}}
.slot{{border:2px solid {s['accent']};color:{s['accent']};font-weight:800;font-size:{'26px' if sq else '30px'};padding:5px 18px;border-radius:40px}}
.meta{{margin-top:{'26px' if sq else '36px'};display:flex;gap:16px;align-items:center;font-size:{'24px' if sq else '28px'};color:#9CA3AF;font-weight:700}}
.live{{display:inline-flex;align-items:center;gap:8px;color:#EF4444;letter-spacing:2px}}
.live i{{width:12px;height:12px;border-radius:50%;background:#EF4444;box-shadow:0 0 12px #EF4444;display:inline-block}}
h1{{margin-top:{'10px' if sq else '14px'};font-size:{'66px' if sq else '82px'};line-height:1.12;font-weight:800}}
h1 span{{color:{s['accent']}}}
.stats{{margin-top:{'26px' if sq else '36px'};display:grid;grid-template-columns:repeat({max(1, len(stats))},1fr);gap:18px}}
.stat{{background:rgba(17,24,39,.85);border-radius:18px;padding:{'16px 20px' if sq else '20px 24px'};border-top:6px solid}}
.sl{{font-size:{'22px' if sq else '24px'};color:#9CA3AF;font-weight:800;letter-spacing:2px}}
.sv{{font-size:{'40px' if sq else '46px'};font-weight:800;line-height:1.15}}
.sc{{font-size:{'24px' if sq else '28px'};font-weight:800}}
.box{{margin-top:{'24px' if sq else '34px'};background:rgba(17,24,39,.85);border:2px solid #7F1D1D;border-radius:22px;padding:{'20px 26px' if sq else '26px 32px'}}}
.bt{{font-size:{'28px' if sq else '32px'};font-weight:800;color:{s['accent']}}}
ul{{list-style:none;margin-top:8px}}
li{{font-size:{'28px' if sq else '32px'};line-height:1.4;margin-top:8px;display:flex;gap:14px;align-items:flex-start}}
.dot{{flex:none;width:12px;height:12px;border-radius:50%;background:{s['accent']};margin-top:{'16px' if sq else '18px'}}}
.learn{{margin-top:{'20px' if sq else '28px'};border-left:8px solid #22C55E;background:linear-gradient(90deg,#22C55E1f,#11182700);border-radius:14px;padding:{'14px 22px' if sq else '20px 28px'}}}
.lt{{font-size:{'22px' if sq else '25px'};font-weight:800;color:#22C55E;letter-spacing:1px}}
.lm{{font-size:{'27px' if sq else '31px'};line-height:1.38;margin-top:4px}}
.lm b{{color:#fff}}
.foot{{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;gap:20px}}
.src{{font-size:{'20px' if sq else '23px'};color:#6B7280;line-height:1.45}}
.h{{color:#F87171;font-weight:800;font-size:{'30px' if sq else '34px'};white-space:nowrap}}
</style></head><body><div class="grid"></div><div class="glow"></div><div class="bar"></div>
<div class="wrap">
 <div class="top"><div class="tag">TRADE SAURABH</div><div class="slot">{esc(s['label'])}</div></div>
 <div class="meta"><span class="live"><i></i>{esc(d.get('kicker','MARKET NEWS'))}</span><span>· {esc(d.get('date_hi'))}</span></div>
 <h1>{esc(d.get('headline'))}<br><span>{esc(d.get('headline_accent'))}</span></h1>
 {'<div class="stats">'+stat_html+'</div>' if stats else ''}
 <div class="box"><div class="bt">💡 इसका मतलब?</div><ul>{pts}</ul></div>
 {learn_html}
 <div class="foot"><div class="src">{esc(d.get('source'))}<br>सिर्फ़ जानकारी के लिए, निवेश सलाह नहीं</div><div class="h">@trade_saurabh</div></div>
</div></body></html>"""


def story_html(d, square_uri):
    s = SLOTS.get(d.get("slot"), SLOTS["morning"])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
{font_css()}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;background:linear-gradient(170deg,#3A0A0E 0%,#14070A 50%,#0B0F17 100%);font-family:MuktaL,MuktaD,sans-serif;color:#fff;position:relative;overflow:hidden}}
.halo{{position:absolute;left:-200px;top:330px;width:1480px;height:1200px;background:radial-gradient(ellipse at center,{s['accent']}30,transparent 60%)}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);background-size:60px 60px}}
.head{{position:absolute;top:250px;width:100%;text-align:center}}
.head .a{{display:inline-block;background:{s['accent']};color:#fff;font-weight:800;font-size:44px;padding:10px 34px;border-radius:50px}}
.head .b{{margin-top:22px;font-size:40px;font-weight:700;color:#D1D5DB}}
.card{{position:absolute;left:40px;top:430px;width:1000px;height:1000px;border-radius:36px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 0 4px {s['accent']}}}
.card img{{width:100%;height:100%;display:block}}
.foot{{position:absolute;top:1500px;width:100%;text-align:center}}
.foot .f{{font-size:42px;font-weight:800}}
.foot .f span{{color:#F87171}}
.foot .g{{margin-top:14px;font-size:32px;color:#9CA3AF;font-weight:700}}
</style></head><body><div class="halo"></div><div class="grid"></div>
<div class="head"><div class="a">📰 आज की ख़बर</div><div class="b">{esc(d.get('date_hi'))}</div></div>
<div class="card"><img src="{square_uri}"></div>
<div class="foot"><div class="f">रोज़ की Market ख़बर के लिए <span>Follow करो</span></div><div class="g">@trade_saurabh</div></div>
</body></html>"""


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        for mode, (w, h) in (("feed", (1080, 1350)), ("square", (1080, 1080))):
            f = out / f"_{mode}.html"
            f.write_text(poster_html(data, mode), encoding="utf-8")
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto(f.as_uri()); pg.wait_for_timeout(700)
            pg.screenshot(path=str(out / f"{mode}.jpg"), type="jpeg", quality=94)
            pg.close()
        f = out / "_story.html"
        f.write_text(story_html(data, (out / "square.jpg").as_uri()), encoding="utf-8")
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f.as_uri()); pg.wait_for_timeout(700)
        pg.screenshot(path=str(out / "story.jpg"), type="jpeg", quality=94)
        b.close()
    for x in out.glob("_*.html"):
        x.unlink()
    print("ok", out)


if __name__ == "__main__":
    main()
