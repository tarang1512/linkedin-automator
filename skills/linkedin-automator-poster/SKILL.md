---
name: linkedin-automator-poster
description: Superseded: LinkedIn posting/commenting automation for tarang1512. Canonical runbook is memory/topics/linkedin-posting.md and the linkedin-gemini-image-post skill; kept for reference only.
---

# LinkedIn Automation (Linux gateway, verified 2026-12-16)

Working, end-to-end automation of LinkedIn posting/commenting for `linkedin.com/in/tarang1512`.
Manual approval stays with Tarang — this skill only removes the mechanical typing.

## 1. Browser setup (the part that took hours)

The `user` Chrome-MCP profile does NOT work here: it requires a local Chrome with
`~/.config/google-chrome/DevToolsActivePort`, and it refuses a pinned `cdpUrl`.

Working path — self-launched Chromium + global cdpUrl:

```bash
# Now managed by systemd user service: ~/.config/systemd/user/openclaw-browser.service
# Prefer: `systemctl --user restart openclaw-browser`
# Manual fallback (headless, no visible window)
nohup /usr/bin/chromium-browser --headless=new \
  --remote-debugging-port=9222 --remote-allow-origins=* \
  --user-data-dir=$HOME/.openclaw/browser-profile \
  --no-first-run --no-default-browser-check about:blank \
  >/tmp/chromium-debug.log 2>&1 &

# Headful on Tarang's Windows desktop via WSLg (so HE can see/type)
export XDG_RUNTIME_DIR=/mnt/wslg/runtime-dir WAYLAND_DISPLAY=wayland-0
nohup /usr/bin/chromium-browser --ozone-platform=wayland \
  --remote-debugging-port=9222 \
  --user-data-dir=$HOME/.openclaw/browser-profile \
  --no-first-run --no-default-browser-check "https://www.linkedin.com/login" \
  >/tmp/chromium-headed.log 2>&1 &
```

Notes:
- `--ozone-platform=wayland` + `XDG_RUNTIME_DIR=/mnt/wslg/runtime-dir` is required; plain `DISPLAY=:0`
  fails with "Missing X server or $DISPLAY" even though `/mnt/wslg` exists.
- Verify: `curl -s http://127.0.0.1:9222/json/version`
- Config: `openclaw config set browser.cdpUrl "http://127.0.0.1:9222"` (gateway restart optional — tool reads it live).

## 2. Login

- Google SSO does **not** work: the LinkedIn password is not the Google password
  Google rejects it ("password was changed 8 months ago"). Skip SSO entirely.
- Use the direct form at `https://www.linkedin.com/login` with
  `you@example.com` / password in `$LINKEDIN_SECRET_FILE`.
- Session persists in `~/.openclaw/browser-profile`, so this is one-time.

## 3. Browser tool call shapes (gotchas)

- Actions are `action:"act", kind:"click"|"fill"|"type"|"press"|"evaluate"|"batch"`.
  There is no bare `action:"click"`.
- `kind:"type"` REQUIRES `ref` or `selector`; omitting it errors
  `type requires ref or selector`.
- Do not `fill` a rich-text editor with `\n\n`: you get 5 newlines per break.
- Do not chain `kind:"type"` calls in a batch: each one replaces the previous content.

## 4. Posting a post

1. `open https://www.linkedin.com/feed/` → click `Start a post` → navigates to `/sharing/compose`.
2. Editor is a **tiptap/ProseMirror** `[role="textbox"]` (NOT `.ql-editor`).
3. Insert in ONE evaluate call; `\n\n` then renders as `<p>…</p><p><br></p><p>…</p>` (clean):

```js
() => {
  const e = document.querySelector('[role="textbox"]');
  e.focus();
  const sel = window.getSelection(); sel.selectAllChildren(e);
  document.execCommand('removeFormat');   // kills inherited <strong>
  document.execCommand('delete');
  document.execCommand('insertText', false, TEXT_WITH_DOUBLE_NEWLINES);
  return JSON.stringify({len:e.innerText.length, html:e.innerHTML.slice(0,120)});
}
```
4. Verify `strong:0` and `p` count before publishing:
   `document.querySelectorAll('strong').length` must be 0.
5. Click the `Post` button (innerText === 'Post', not disabled).

## 5. Posting a first comment (distribution trick)

1. Permalink: `https://www.linkedin.com/feed/update/urn:li:activity:<ID>/`
   (get `<ID>` from `recent-activity/all/` anchors containing `/feed/update/`).
2. `[...document.querySelectorAll('button')].filter(x => /comment/i.test(x.getAttribute('aria-label')||'') || (x.innerText||'').trim()==='Comment')[0].click()`
3. Comment editor: `[contenteditable="true"]` whose `aria-label` matches `/comment/i`.
   Insert with `document.execCommand('insertText', false, TEXT)`.
4. Submit: click the button whose `innerText.trim() === 'Comment'`.

## 6. Reading profile + posts

`https://www.linkedin.com/in/tarang1512/recent-activity/all/` then
`action:"text", maxChars:6000` — posts, impressions ("181 impressions") and
timestamps come through. Snapshot-only calls often fail with
"Frame changed while its browser snapshot was being captured; retry" — sleep 4–6s and
prefer `action:"text"` or an `evaluate` that reads `document.body.innerText`.

## 7. Hard limits

- No API, no auto-scheduler. Posting is manual-approval by design (ToS/ban risk).
- Do not spam: one post at a time, one first-hour comment max.
- Secrets at `$LINKEDIN_SECRET_FILE` (chmod 600).
