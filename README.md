# LinkedIn automator

A headless-Chrome pipeline for publishing a LinkedIn post without the official API: pick a topic, render an editorial image, write the caption, attach the image, publish, then **verify on the server** that the post actually rendered.

Built as an agent skill plus standalone scripts. Works from plain Python over the Chrome DevTools Protocol — no Selenium, no Playwright, no vendor SDK.

## Why it is written this way

LinkedIn's web composer has three traps that cost real debugging time, all documented in the skill:

1. **The file input does not exist until the Media button is clicked.** `querySelector('input[type=file]')` returns null on a fresh composer. Click `button[aria-label="Media"]` first, then set the file.
2. **`/tmp` breaks the upload when Chrome is a snap package.** The snap cannot read `/tmp`, so the attachment silently arrives as 0 bytes. Stage images in `~/Downloads` and assert the attached size is non-zero before publishing.
3. **On-page text is not proof of publishing.** Reload the post and confirm it is attributed and rendered, otherwise you are reporting success for a draft.

Image sizes matter too: a 1080×1350 render letterboxes badly in a 16:9 slot, so the dashboard renderer emits 1200×675.

## Contents

```
skills/
  linkedin-automator-poster/      publish + verify a post
  linkedin-feed-strategy-poster/  choose topic and format, avoid repeats
  linkedin-gemini-image-post/     drive a logged-in Gemini tab, pull the image out
scripts/
  creative_post.py        editorial image renderer (templates, palettes)
  generate_dashboard.py   clean 1200x675 metric cards
  make_carousel_pdf.py    multi-slide carousel -> PDF
  cdp_setfile.py          attach a file to the composer over CDP
```

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium          # or attach to a Chrome you already run

# Slides are laid out as HTML and screenshotted in Chromium, so the renderer
# needs a browser on a debug port:
#   CDP_HTTP=http://127.0.0.1:9222     (default)
# Start one with:  chrome --remote-debugging-port=9222
```

Point the scripts at a Chrome started with `--remote-debugging-port=9222`, signed into LinkedIn:

```bash
export LINKEDIN_SECRET_FILE=~/.secrets/linkedin.json   # your own file, chmod 600
```

Nothing in this repository contains credentials. The session lives in your Chrome profile; scripts only drive the browser you already signed in.

## Usage

```bash
python3 scripts/creative_post.py --style quote --palette kraft --headline "..." --out ~/Downloads/card.png
python3 scripts/cdp_setfile.py --target <tabId> --selector 'input[type=file]' --file ~/Downloads/card.png
```

Then publish from the composer and verify by reloading the post URL.

## Licence

MIT — see `LICENSE`.
