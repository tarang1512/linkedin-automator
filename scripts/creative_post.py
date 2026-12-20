#!/usr/bin/env python3
"""
Creative LinkedIn asset generator (v2) — editorial styles, palettes, and an
--auto mode that picks a DIFFERENT combination each day.

Templates: paper, receipt, comic, sticky, board, quote, split, blueprint
Palettes:  bone, sage, midnight, kraft, oxblood, lime

--auto picks template+palette from a date seed while refusing to repeat the last
few used, and logs choices to .style-history.json so consecutive posts differ.

Usage:
  python3 creative_post.py --auto --spec spec.json --out ~/Downloads/post.png
  python3 creative_post.py --style paper --palette oxblood --spec s.json --out x.png
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except Exception as exc:
    sys.stderr.write(f"playwright not installed: {exc}\n")
    raise SystemExit(1)

CDP_HTTP = os.environ.get("CDP_HTTP", "http://127.0.0.1:9222")
W, H = 1080, 1350
HISTORY = Path(__file__).with_name(".style-history.json")

PALETTES = {
    "bone":     dict(bg="#f7f2e7", ink="#15120e", accent="#c8452b", soft="#e6dcc6"),
    "sage":     dict(bg="#eef1e6", ink="#1d2419", accent="#3f6b4a", soft="#d5ddc6"),
    "midnight": dict(bg="#141821", ink="#f2f4f8", accent="#ff6b5a", soft="#232a38"),
    "kraft":    dict(bg="#e8dbc7", ink="#241a12", accent="#8f4b26", soft="#d6c4a7"),
    "oxblood":  dict(bg="#f4ede7", ink="#1a1113", accent="#7d1f2b", soft="#e3d4ca"),
    "lime":     dict(bg="#1b1e1a", ink="#eaf3e6", accent="#c6f432", soft="#2a2f27"),
}


def ws_url() -> str:
    with urllib.request.urlopen(CDP_HTTP + "/json/version", timeout=5) as r:
        return json.load(r)["webSocketDebuggerUrl"]


def e(s) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def base(p: dict, extra: str = "") -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{width:{W}px;height:{H}px;background:{p['bg']};color:{p['ink']};{extra}}}
    </style></head><body>"""


# ------------------------------------------------------------------ templates

def t_paper(s, p):
    b = "".join(f"<li>{e(x)}</li>" for x in s.get("bullets", []))
    stamp = f'<div class="stamp">{e(s["stamp"])}</div>' if s.get("stamp") else ""
    return base(p, f"""padding:84px 76px;display:flex;flex-direction:column;
      font-family:Georgia,'Times New Roman',serif""") + f"""
    <style>
    .k{{font:600 20px/1.3 Helvetica,Arial,sans-serif;letter-spacing:.22em;text-transform:uppercase;
      color:{p['accent']};margin-bottom:26px}}
    .r{{height:6px;background:{p['ink']};margin-bottom:26px}}
    h1{{font-size:82px;line-height:.98;letter-spacing:-2px;margin-bottom:18px}}
    .n{{font-size:228px;line-height:.82;color:{p['accent']};letter-spacing:-10px;margin:4px 0 16px}}
    ul{{list-style:none}}
    li{{font-size:30px;line-height:1.45;padding-left:38px;position:relative;margin-bottom:16px}}
    li:before{{content:'—';position:absolute;left:0;color:{p['accent']}}}
    .sp{{flex:1}}
    .f{{font:500 19px/1.4 Helvetica,Arial,sans-serif;letter-spacing:.06em;text-transform:uppercase;
      color:{p['ink']};opacity:.65;border-top:2px solid {p['ink']};padding-top:16px}}
    .stamp{{position:absolute;right:64px;bottom:118px;border:4px solid {p['accent']};color:{p['accent']};
      padding:10px 18px;transform:rotate(-7deg);font:800 26px/1 Helvetica,Arial,sans-serif;
      letter-spacing:.14em;text-transform:uppercase}}
    </style>
    <div class="k">{e(s.get('kicker',''))}</div><div class="r"></div>
    <h1>{e(s.get('title',''))}</h1><div class="n">{e(s.get('number',''))}</div>
    <ul>{b}</ul><div class="sp"></div><div class="f">{e(s.get('footer',''))}</div>{stamp}
    </body></html>"""


def t_receipt(s, p):
    rows = "".join(f'<div class="row"><span>{e(r.get("k",""))}</span>'
                   f'<span class="v">{e(r.get("v",""))}</span></div>' for r in s.get("rows", []))
    return base(p, "display:flex;align-items:center;justify-content:center;"
                   "font-family:'Courier New',ui-monospace,monospace") + f"""
    <style>
    .rc{{width:780px;background:{p['bg']};padding:56px 46px 74px;border:2px solid {p['ink']};
      box-shadow:0 18px 40px #00000022;clip-path:polygon(0 0,100% 0,100% 97%,96% 100%,92% 97%,
      88% 100%,84% 97%,80% 100%,76% 97%,72% 100%,68% 97%,64% 100%,60% 97%,56% 100%,52% 97%,
      48% 100%,44% 97%,40% 100%,36% 97%,32% 100%,28% 97%,24% 100%,20% 97%,16% 100%,12% 97%,
      8% 100%,4% 97%,0 100%)}}
    .top{{text-align:center;font-size:19px;letter-spacing:.32em;text-transform:uppercase;opacity:.6}}
    h1{{text-align:center;font-size:42px;line-height:1.1;margin:10px 0 4px}}
    .d{{border-top:3px dashed {p['ink']};margin:22px 0}}
    .row{{display:flex;justify-content:space-between;font-size:25px;padding:12px 0;gap:18px}}
    .v{{font-weight:700;white-space:nowrap}}
    .tot{{font-size:33px;font-weight:700}}
    .f{{text-align:center;font-size:17px;letter-spacing:.18em;text-transform:uppercase;opacity:.6;
      margin-top:26px}}
    .bar{{height:54px;margin-top:26px;background:repeating-linear-gradient(90deg,{p['ink']} 0 3px,
      transparent 3px 7px,{p['ink']} 7px 9px,transparent 9px 16px)}}
    </style>
    <div class="rc"><div class="top">{e(s.get('kicker','RECEIPT'))}</div>
    <h1>{e(s.get('title',''))}</h1><div class="d"></div>{rows}<div class="d"></div>
    <div class="row tot"><span>TOTAL</span><span class="v">{e(s.get('total',''))}</span></div>
    <div class="f">{e(s.get('footer',''))}</div><div class="bar"></div></div></body></html>"""


def t_comic(s, p):
    cells = ""
    for pn in s.get("panels", [])[:4]:
        cells += (f'<div class="pn"><div class="art">{e(pn.get("art",""))}</div>'
                  f'<div class="cap">{e(pn.get("cap",""))}</div></div>')
    return base(p, "padding:56px;font-family:Helvetica,Arial,sans-serif") + f"""
    <style>
    .h{{font-size:54px;font-weight:900;letter-spacing:-1.5px;line-height:1.02;text-transform:uppercase;
      margin-bottom:8px}}
    .k{{font-size:20px;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:{p['accent']};
      margin-bottom:28px}}
    .g{{display:grid;grid-template-columns:1fr 1fr;gap:26px}}
    .pn{{background:{p['bg']};border:7px solid {p['ink']};padding:26px;min-height:330px;
      display:flex;flex-direction:column;justify-content:space-between;box-shadow:9px 9px 0 {p['ink']}}}
    .art{{font-size:66px;line-height:1}}
    .cap{{font-size:23px;font-weight:700;line-height:1.28;background:{p['accent']};color:{p['bg']};
      border:3px solid {p['ink']};padding:12px 14px}}
    </style>
    <div class="h">{e(s.get('title',''))}</div><div class="k">{e(s.get('kicker',''))}</div>
    <div class="g">{cells}</div></body></html>"""


def t_sticky(s, p):
    cols = [p['accent'], p['soft'], p['ink'], p['accent'], p['soft']]
    rots = [-4, 3, -2, 5, -3]
    cards = ""
    for i, n in enumerate(s.get("notes", [])[:5]):
        c = cols[i % len(cols)]
        fg = p['bg'] if c == p['ink'] else p['ink']
        cards += (f'<div class="nt" style="background:{c};color:{fg};'
                  f'transform:rotate({rots[i%5]}deg)"><b>{e(n.get("h",""))}</b>'
                  f'<span>{e(n.get("t",""))}</span></div>')
    return base(p, f"""padding:70px 60px;display:flex;flex-direction:column;
      background-image:radial-gradient({p['ink']}12 1px, transparent 1px);background-size:7px 7px;
      font-family:Helvetica,Arial,sans-serif""") + f"""
    <style>
    h1{{font-size:60px;font-weight:800;line-height:1.05;letter-spacing:-1.4px;margin-bottom:12px}}
    .sb{{font-size:21px;letter-spacing:.14em;text-transform:uppercase;opacity:.6;margin-bottom:40px}}
    .g{{display:flex;flex-wrap:wrap;gap:30px}}
    .nt{{width:432px;min-height:226px;padding:28px 24px;box-shadow:0 10px 22px #00000026;
      display:flex;flex-direction:column;gap:10px}}
    .nt b{{font-size:26px;line-height:1.15;letter-spacing:-.3px}}
    .nt span{{font-size:19px;line-height:1.45;opacity:.85}}
    .mk{{background:linear-gradient(transparent 58%, {p['accent']}88 58%)}}
    </style>
    <h1><span class="mk">{e(s.get('title',''))}</span></h1>
    <div class="sb">{e(s.get('subtitle',''))}</div><div class="g">{cards}</div></body></html>"""


def t_board(s, p):
    items = "".join(f"<li>{e(x)}</li>" for x in s.get("bullets", []))
    return base(p, """padding:80px 74px;display:flex;flex-direction:column;
      font-family:Helvetica,Arial,sans-serif""") + f"""
    <style>
    .k{{font-size:20px;letter-spacing:.26em;text-transform:uppercase;color:{p['accent']};
      margin-bottom:22px}}
    h1{{font-size:72px;line-height:1.03;font-weight:800;letter-spacing:-2px;margin-bottom:32px}}
    ul{{list-style:none}}
    li{{font-size:30px;line-height:1.5;padding-left:46px;position:relative;margin-bottom:20px;opacity:.92}}
    li:before{{content:'✓';position:absolute;left:0;color:{p['accent']};font-weight:800}}
    .f{{margin-top:auto;font-size:19px;letter-spacing:.1em;text-transform:uppercase;opacity:.55;
      border-top:2px dashed {p['accent']}66;padding-top:20px}}
    </style>
    <div class="k">{e(s.get('kicker',''))}</div><h1>{e(s.get('title',''))}</h1>
    <ul>{items}</ul><div class="f">{e(s.get('footer',''))}</div></body></html>"""


def t_quote(s, p):
    return base(p, """padding:110px 90px;display:flex;flex-direction:column;justify-content:center;
      font-family:Georgia,'Times New Roman',serif""") + f"""
    <style>
    .q{{font-size:118px;line-height:.6;color:{p['accent']};margin-bottom:10px}}
    blockquote{{font-size:56px;line-height:1.22;letter-spacing:-1px;font-weight:600}}
    .at{{margin-top:40px;font:600 22px/1.4 Helvetica,Arial,sans-serif;letter-spacing:.16em;
      text-transform:uppercase;color:{p['accent']}}}
    .src{{margin-top:8px;font:400 20px/1.5 Helvetica,Arial,sans-serif;opacity:.6}}
    .f{{margin-top:56px;font:500 18px/1.5 Helvetica,Arial,sans-serif;letter-spacing:.08em;
      text-transform:uppercase;opacity:.55;border-top:2px solid {p['ink']};padding-top:18px}}
    </style>
    <div class="q">&ldquo;</div>
    <blockquote>{e(s.get('quote',''))}</blockquote>
    <div class="at">{e(s.get('attribution',''))}</div>
    <div class="src">{e(s.get('source',''))}</div>
    <div class="f">{e(s.get('footer',''))}</div></body></html>"""


def t_split(s, p):
    strip = (f'<div class="strip"><b>{e(s.get("strip_big",""))}</b>'
             f'<span>{e(s.get("strip_text",""))}</span></div>') if s.get("strip_text") else ""
    return base(p, "font-family:Helvetica,Arial,sans-serif;display:flex;flex-direction:column") + f"""
    <style>
    .hd{{padding:64px 66px 30px}}
    .k{{font-size:19px;letter-spacing:.24em;text-transform:uppercase;color:{p['accent']};
      margin-bottom:18px}}
    h1{{font-size:60px;line-height:1.04;font-weight:800;letter-spacing:-1.8px}}
    .two{{display:grid;grid-template-columns:1fr 1fr;flex:1}}
    .strip{{margin-top:auto;padding:34px 66px;border-top:4px solid {p['ink']};display:flex;
      gap:26px;align-items:baseline;font-family:Helvetica,Arial,sans-serif}}
    .strip b{{font-size:46px;font-weight:900;letter-spacing:-2px;color:{p['accent']}}}
    .strip span{{font-size:22px;line-height:1.35;opacity:.8}}
    .col{{padding:44px 44px 60px;display:flex;flex-direction:column;gap:20px}}
    .l{{background:{p['soft']}}}
    .r{{background:{p['accent']};color:{p['bg']}}}
    .lab{{font-size:18px;font-weight:800;letter-spacing:.2em;text-transform:uppercase;opacity:.75}}
    .big{{font-size:76px;font-weight:900;letter-spacing:-3px;line-height:1}}
    .txt{{font-size:26px;line-height:1.45;opacity:.9}}
    </style>
    <div class="hd"><div class="k">{e(s.get('kicker',''))}</div><h1>{e(s.get('title',''))}</h1></div>
    <div class="two">
      <div class="col l"><div class="lab">{e(s.get('left_label','BEFORE'))}</div>
        <div class="big">{e(s.get('left_big',''))}</div>
        <div class="txt">{e(s.get('left_text',''))}</div></div>
      <div class="col r"><div class="lab">{e(s.get('right_label','AFTER'))}</div>
        <div class="big">{e(s.get('right_big',''))}</div>
        <div class="txt">{e(s.get('right_text',''))}</div></div>
    </div>{strip}</body></html>"""


def t_blueprint(s, p):
    items = "".join(f'<li><b>{e(i.get("k",""))}</b><span>{e(i.get("v",""))}</span></li>'
                    for i in s.get("items", []))
    return base(p, f"""padding:84px 70px;display:flex;flex-direction:column;
      background-image:linear-gradient({p['accent']}22 1px, transparent 1px),
        linear-gradient(90deg,{p['accent']}22 1px, transparent 1px);
      background-size:44px 44px;font-family:'Courier New',ui-monospace,monospace""") + f"""
    <style>
    .k{{font-size:18px;letter-spacing:.3em;text-transform:uppercase;color:{p['accent']}}}
    h1{{font-size:58px;line-height:1.06;margin:18px 0 10px;letter-spacing:-1px}}
    .sub{{font-size:21px;opacity:.7;margin-bottom:38px}}
    ul{{list-style:none;border-top:2px solid {p['accent']};padding-top:24px}}
    li{{display:flex;justify-content:space-between;gap:20px;font-size:25px;padding:15px 0;
      border-bottom:1px dashed {p['accent']}55}}
    li b{{font-weight:400;opacity:.75}} li span{{font-weight:700;white-space:nowrap}}
    .f{{margin-top:auto;font-size:17px;letter-spacing:.16em;text-transform:uppercase;opacity:.55}}
    </style>
    <div class="k">{e(s.get('kicker','SPEC SHEET'))}</div><h1>{e(s.get('title',''))}</h1>
    <div class="sub">{e(s.get('subtitle',''))}</div><ul>{items}</ul>
    <div class="f">{e(s.get('footer',''))}</div></body></html>"""


TPL = {"paper": t_paper, "receipt": t_receipt, "comic": t_comic, "sticky": t_sticky,
       "board": t_board, "quote": t_quote, "split": t_split, "blueprint": t_blueprint}


def pick(today: str) -> tuple:
    """Deterministic per-day choice that avoids recently used combinations."""
    hist = []
    if HISTORY.exists():
        try:
            hist = json.loads(HISTORY.read_text())
        except Exception:
            hist = []
    recent_t = {h["template"] for h in hist[-3:]}
    recent_p = {h["palette"] for h in hist[-2:]}
    ts = [t for t in TPL if t not in recent_t] or list(TPL)
    ps = [k for k in PALETTES if k not in recent_p] or list(PALETTES)
    h = hashlib.sha256(today.encode()).digest()
    t = ts[h[0] % len(ts)]
    pl = ps[h[1] % len(ps)]
    hist.append({"date": today, "template": t, "palette": pl})
    HISTORY.write_text(json.dumps(hist[-60:], indent=1))
    return t, pl


def render(tpl: str, pal: str, spec: dict, out: Path) -> Path:
    html = TPL[tpl](spec, PALETTES[pal])
    with sync_playwright() as pw:
        br = pw.chromium.connect_over_cdp(ws_url())
        ctx = br.contexts[0] if br.contexts else br.new_context()
        pg = ctx.new_page()
        pg.set_viewport_size({"width": W, "height": H})
        pg.goto("data:text/html," + urllib.parse.quote(html), wait_until="load")
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(out), type="png", clip={"x": 0, "y": 0, "width": W, "height": H})
        pg.close()
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=list(TPL))
    ap.add_argument("--palette", choices=list(PALETTES))
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--day", default=date.today().isoformat())
    ap.add_argument("--spec", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.auto:
        tpl, pal = pick(a.day)
    else:
        tpl = a.style or "paper"
        pal = a.palette or "bone"
    out = render(tpl, pal, json.loads(a.spec.read_text()), a.out)
    print(f"{out}  [{tpl}/{pal}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
