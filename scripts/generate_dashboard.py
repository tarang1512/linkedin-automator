#!/usr/bin/env python3
"""
LinkedIn dashboard/metric image generator.

Designs a dark-themed metric card in HTML/CSS, renders it in the persistent
OpenClaw Chromium (CDP port 9222), and screenshots the card element to a PNG
optimized for LinkedIn (1200x675).

Usage:
    python3 generate_dashboard.py --spec spec.json --out dashboard.png
    echo '{"title":"AI Deals","metrics":[{"label":"Deals","value":"47"}]}' | python3 generate_dashboard.py

Depends: playwright (python), systemd service openclaw-browser.service running on :9222.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except Exception as exc:  # pragma: no cover - import-time guard
    sys.stderr.write(f"playwright not installed: {exc}\n")
    raise SystemExit(1)

CDP_HTTP = "http://127.0.0.1:9222"


def get_ws_url() -> str:
    import urllib.request
    import json
    with urllib.request.urlopen(CDP_HTTP + "/json/version", timeout=5) as r:
        info = json.load(r)
    return info["webSocketDebuggerUrl"]
DEFAULT_WIDTH = 1200
DEFAULT_HEIGHT = 675


def build_html(spec: dict) -> str:
    title = spec.get("title", "")
    subtitle = spec.get("subtitle", "")
    accent = spec.get("accent", "#00d4aa")
    bg = spec.get("bg", "#0a0a0a")
    card_bg = spec.get("card_bg", "#111111")
    metrics = spec.get("metrics", [])
    chips = spec.get("chips", [])
    note = spec.get("note", "")

    metric_cells = ""
    for m in metrics:
        value = m.get("value", "")
        label = m.get("label", "")
        color = m.get("color", accent)
        metric_cells += f"""
        <div class="box">
            <div class="label">{label}</div>
            <div class="value" style="color:{color}">{value}</div>
        </div>"""

    chips_html = ""
    for c in chips:
        chips_html += f'<span class="chip">{c}</span>'

    note_html = f'<div class="note">{note}</div>' if note else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {DEFAULT_WIDTH}px;
    height: {DEFAULT_HEIGHT}px;
    background: {bg};
    color: #fff;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .card {{
    background: {card_bg};
    border: 1px solid #222;
    border-radius: 16px;
    padding: 40px 48px;
    width: 920px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
  }}
  .top {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 8px;
  }}
  .chip {{
    display: inline-block;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: {accent};
    border: 1px solid {accent}33;
    padding: 2px 8px;
    border-radius: 12px;
    margin-right: 8px;
  }}
  h1 {{
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.5px;
    margin: 4px 0 16px 0;
    line-height: 1.15;
  }}
  .subtitle {{
    font-size: 13px;
    color: #888;
    margin-bottom: 32px;
  }}
  .metrics {{
    display: flex;
    gap: 24px;
  }}
  .box {{
    background: #161616;
    border: 1px solid #262626;
    border-radius: 12px;
    padding: 22px 20px;
    flex: 1;
    text-align: center;
  }}
  .label {{
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #999;
    margin-bottom: 10px;
    display: block;
  }}
  .value {{
    font-size: 42px;
    font-weight: 800;
    letter-spacing: -1px;
    display: block;
  }}
  .note {{
    margin-top: 28px;
    padding-top: 20px;
    border-top: 1px solid #262626;
    font-size: 12px;
    color: #777;
    line-height: 1.5;
  }}
</style>
</head>
<body>
  <div class="card">
    <div class="top">{chips_html}</div>
    <h1>{title}</h1>
    {'<div class="subtitle">'+subtitle+'</div>' if subtitle else ''}
    <div class="metrics">{metric_cells}</div>
    {note_html}
  </div>
</body>
</html>"""


def screenshot(spec: dict, out: Path) -> Path:
    html = build_html(spec)
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(get_ws_url())
        # Reuse an existing context/page if available, else create fresh.
        contexts = browser.contexts
        if contexts:
            context = contexts[0]
        else:
            context = browser.new_context()
        pages = context.pages
        if pages:
            page = pages[0]
        else:
            page = context.new_page()
        page.set_viewport_size({"width": DEFAULT_WIDTH, "height": DEFAULT_HEIGHT})
        # use data: URL to avoid CSP/TrustedHTML issues
        import urllib.parse
        data_url = "data:text/html," + urllib.parse.quote(html)
        page.goto(data_url, wait_until="networkidle")
        card = page.locator(".card")
        card.screenshot(path=str(out), type="png")
        # keep browser alive; just close our page
        try:
            page.close()
        except Exception:
            pass
        try:
            browser.close()
        except Exception:
            pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate LinkedIn dashboard image via CDP browser")
    ap.add_argument("--spec", type=Path, help="JSON spec file (title, metrics, chips, ...)")
    ap.add_argument("--out", type=Path, default=None, help="Output PNG path (default: dashboard-<ts>.png)")
    ap.add_argument("--stdin", action="store_true", help="Read JSON spec from stdin")
    args = ap.parse_args()

    if args.stdin:
        spec = json.load(sys.stdin)
    elif args.spec:
        spec = json.loads(args.spec.read_text())
    else:
        ap.error("provide --spec or --stdin")

    out = args.out
    if out is None:
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        out = Path(f"dashboard-{ts}.png")

    out.parent.mkdir(parents=True, exist_ok=True) if str(out.parent) else None
    result = screenshot(spec, out)
    print(str(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
