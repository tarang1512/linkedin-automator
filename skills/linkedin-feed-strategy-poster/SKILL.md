---
name: linkedin-feed-strategy-poster
description: LinkedIn post writing: news+analysis format (hard-number hook, dated bullets, bold insight, open question) for Tarang's profile.
---

# LinkedIn Feed Strategy Poster

Generates LinkedIn posts using the proven "news + analysis" format for Tarang's profile (linkedin.com/in/tarang1512).

## Winning Format (Proven 2026-10-07)
- **Hard-number hook** → Dated bullet timeline → **Bold insight** → Forward-looking close → Open question
- NOT advice/tutorials — news + analysis only
- Top feed post: 440 reactions
- Profile: AI Enablement @ BMS; Edison, NJ; Centennial College

## Media Workflow
1. Read feed first
2. Write matching Gemini image prompt (creative, new metaphor/colour/angle each time, no text)
3. Gemini (browser at gemini.google.com, you@example.com)
4. Download to ~/.openclaw/media/inbound/
5. Upload to LinkedIn Photo → caption → Post → verify

## Skill Cap
- Only standard LinkedIn skills addable
- Valid: "Artificial Intelligence (AI)", "AI Literacy", "Generative AI", "Automation", "Data Analysis"
- Invalid: "Prompt Engineering", "AI Enablement"
- Skill cap reached (~10)

## Constraints
- No auto-posting (ToS/ban risk) — Tarang approves each post
- One post at a time
- Video ratio 9:16; style: cinematic, photorealistic, corporate healthcare-tech, cyan/teal, no on-screen text

## Input
- Topic/angle (one line)
- Optional: reference article URL

## Output
- Draft post text (markdown)
- Gemini image prompt
- Media file path (after generation)

## Usage
Run the generate script with topic. Review draft. If approved, generate media and post manually.