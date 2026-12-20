---
name: linkedin-gemini-image-post
description: Download a Gemini-generated image (no overlay), attach it to a LinkedIn post on this host, and publish. Use whenever Tarang asks to post an AI image from Gemini to LinkedIn. Covers the snap-browser /tmp trap, the decoy "Next" button, and how to verify the image actually attached before posting.
---

# LinkedIn post with a Gemini-generated image

Verified working end-to-end 2026-12-16 on `DESKTOP-QPQH10A` (WSL + snap Chromium, CDP 9222).

## Hard-won facts (do not rediscover)

1. **The Chromium is a snap package.** Snap confinement **cannot read `/tmp`**. Any image staged in
   `/tmp/...` attaches to LinkedIn's `<input type=file>` with **size 0 bytes** and LinkedIn silently
   drops it. The `upload` browser tool still returns `{"ok":true}` — it lies.
   → **Stage images in `~/Downloads/`** (or any non-hidden path under `$HOME`).
2. **Screenshots are not downloads.** Screenshotting Gemini captures the "Edit" button overlay, and that
   composite is what breaks LinkedIn's image processor. Always use Gemini's own Download button.
3. **Multi-MB images also fail.** Download is 2400x1350 (~4MB) → downscale to 1200x675, ~100KB JPEG.
4. **The media editor has its own `Next`.** There are decoy `Next` buttons elsewhere on the page.
   Clicking a decoy silently discards the attached media. Pick the Next whose ancestor contains
   the text `1 of 1`.
5. **Verification that actually proves it:** after `Next`, the composer must contain an `img` with a
   `blob:` src and **non-zero naturalWidth** (e.g. 1080x608). `naturalWidth === 0` means dropped.

## Step 1 — generate + download from Gemini

> **Download button is flaky.** Verified 2026-12-17: More-options → Download sometimes produces
> nothing in `~/Downloads` even though the click registers. If no new file appears within ~15s,
> skip straight to the canvas extraction below — don't retry the button more than once.

**Canvas extraction (reliable fallback)** — the page can't be fetched cross-origin, but the loaded
image can be drawn to a canvas and exported:

```js
const img = [...document.querySelectorAll('img')]
  .find(i => i.src.startsWith('blob:') && i.naturalWidth > 300);
const c = document.createElement('canvas');
canvas.width = img.naturalWidth; canvas.height = img.naturalHeight;
c.getContext('2d').drawImage(img, 0, 0);
c.toDataURL('image/png');   // full base64 — transfer in chunks if the result is truncated
```

A 2720x1530 result is ~10.7MB of base64, which truncates in a single tool result. Collect it in
chunks (append to `window.__b64` in ~35KB slices) or write it through CDP, then decode to a PNG.


Browser tool, profile `openclaw` (persistent CDP browser, `systemctl --user restart openclaw-browser`).

1. `open` → `https://gemini.google.com/app`
2. Click the prompt box (`div.ql-editor[contenteditable=true]`), type the prompt, press `Enter`.
   Prompt style that works for LinkedIn: cinematic, photorealistic, corporate healthcare-tech,
   cyan/teal palette, 16:9, **"No text, no words, no logos, no UI elements"**.
3. Wait ~25s. Find the result:
   `[...document.querySelectorAll('img')].filter(i => i.src.startsWith('blob:') && i.naturalWidth > 300)`
4. Hover the image (`dispatchEvent(new MouseEvent('mouseenter',{bubbles:true}))`), then click the
   image's **More options (⋮)** button, then click the **Download** menu item.
5. File lands in `~/snap/chromium/<rev>/Downloads/Gemini_Generated_Image_*.png`
   (that path *is* `~/Downloads`).

## Step 2 — downscale into a snap-readable path

```bash
mkdir -p ~/Downloads
ffmpeg -y -loglevel error -i ~/Downloads/Gemini_Generated_Image_*.png \
  -vf scale=1200:675 -q:v 6 ~/Downloads/linkedin-post.jpg
ls -l ~/Downloads/linkedin-post.jpg      # expect ~100-180 KB
```

## Step 3 — compose and attach

1. `open` → `https://www.linkedin.com/sharing/compose`
2. Click `button[aria-label="Media"]` (find it by aria-label; coordinates drift).
3. Scroll the composer to the top first if the toolbar is out of view:
   walk up from `div.ProseMirror[role=textbox]` to the first scrollable ancestor and set `scrollTop = 0`.
4. Set the file with CDP (the browser `upload` tool is unreliable here):

```bash
python3 ~/.openclaw/workspace/skills/linkedin-gemini-image-post/scripts/cdp_setfile.py \
  ~/Downloads/linkedin-post.jpg
```

   Then in the page, confirm the real bytes landed:

```js
[...document.querySelectorAll('input[type=file]')].map(i => i.files[0] && i.files[0].size)
```

   Must equal the real file size. `0` means the path is wrong (snap).

5. Wait ~5s. The editor should show `1 of 1`.
6. Click the editor's **own** Next:

```js
const b = [...document.querySelectorAll('button')]
  .filter(x => (x.textContent||'').trim() === 'Next')
  .find(x => { let el = x; for (let i=0;i<10;i++){ el = el.parentElement; if (!el) break;
    if ((el.textContent||'').includes('1 of 1')) return true; } return false; });
b.click();
```

7. Verify the thumbnail: walk up from the composer and find an `img` with `blob:` src —
   `naturalWidth` must be > 0.

## Step 4 — caption, publish, verify

1. Type the caption into `div.ProseMirror[role='textbox']` (`kind:"type"` with `selector`).
   Winning format: hard-number hook → dated bullets → bold insight → open question → hashtags.
2. Confirm again: thumbnail `naturalWidth > 0` and Post button `disabled === false`.
3. Click Post (`.click()` on the button with exact text `Post`).
4. Success signal: redirect to `/feed/foryou/` + text `Post successful. View post`.
5. Verify visually: `https://www.linkedin.com/in/tarang1512/recent-activity/all/`.
   The `main` element is the scroller — set `main.scrollTop` ~180 and screenshot.
   A post with an image shows a large thumbnail card.

## Rules

- **Ask before publishing.** Tarang approves each post. Near-duplicate posts also need consent.
- Delete the staged image afterwards if he asks; keep the skill and helper.
- Never hand-launch a second Chromium on 9222 — restart the service.

## Fallback ladder if Gemini fails

Stop at the first rung that yields a real non-zero file in `~/Downloads`:

1. Gemini **Download** button (15s timeout, don't keep clicking)
2. Canvas `toDataURL()` extraction of the blob image
3. **Pollinations** (no login): `curl -sL -o ~/Downloads/ai-post.png "https://image.pollinations.ai/prompt/<urlencoded>?width=1200&height=675&nologo=true"` then `file` it
4. Local card from real numbers: `python3 ~/projects/linkedin-assets/generate_dashboard.py --spec <json> --out ~/Downloads/ai-post.png`

Then always normalise to 1200x675 JPEG (~100–180KB) and verify with `file` + `stat -c%s`.

## Known failure signatures

| Symptom | Cause |
|---|---|
| `upload` returns ok, no `1 of 1`, `input.files[0].size === 0` | file path not snap-readable (`/tmp`) |
| `1 of 1` shows, then media vanishes after Next | clicked a decoy Next |
| thumbnail `naturalWidth === 0` | file attached with 0 bytes |
| 4MB PNG never renders | too large — downscale |
| Post button `disabled: true` | media still processing or invalid |
| Download menu item clicks but no file appears | flaky button — use canvas extraction |
