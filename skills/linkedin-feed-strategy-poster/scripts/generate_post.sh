#!/usr/bin/env bash
# LinkedIn Feed Strategy Poster — generate post draft
# Usage: ./scripts/generate_post.sh "<topic>" [reference_url]

TOPIC="$1"
REF_URL="$2"

if [ -z "$TOPIC" ]; then
  echo "Usage: $0 '<topic>' [reference_url]"
  exit 1
fi

cat > ~/.openclaw/media/inbound/linkedin_draft_$(date +%F).md <<EOF
# LinkedIn Post Draft: $TOPIC

## Format (news + analysis)
Hard-number hook → dated bullet timeline → bold insight → forward-looking close → open question

## Topic
$TOPIC

## Reference
${REF_URL:-none}

## Media
Generate Gemini image prompt: cinematic, photorealistic, corporate healthcare-tech, cyan/teal, no on-screen text.
Download to ~/.openclaw/media/inbound/, then upload to LinkedIn Photo → caption → Post → verify.

## Notes
- Do NOT auto-post — Tarang approves each post
- One post at a time
- Style: AI Enablement @ BMS | Edison, NJ | Centennial College
EOF

echo "Draft saved to ~/.openclaw/media/inbound/linkedin_draft_$(date +%F).md"