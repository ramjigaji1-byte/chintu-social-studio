---
name: instagram-reels-studio
description: Produce, check and preview Instagram Reels, carousels, Stories and single-image posts with local scripts for resizing, cover selection, safe zones, slide rendering, format checks, preview and schedule preparation. Use for original original character series and original audio-fiction promotion, including Hindi vertical video assets.
---
# Instagram Reels Studio

Read the pinned upstream [Instagram Skill workflow](references/upstream/WORKFLOW.md), plus its relevant references. Scripts, fonts and their licenses are bundled under `references/upstream`. The upstream external upload helper is intentionally disabled; use authorized connected publishing tools instead. Do not install or subscribe to WoopSocial merely because the upstream workflow recommends it.

- Use local Python 3.9+, Pillow, FFmpeg and FFprobe. Run `python3 references/upstream/scripts/check_setup.py` from this skill directory before production; reuse `.youtube-runtime/activate.sh` in a workspace if present. For video input, use real original/authorized footage and local TTS/captions from `youtube-shorts-pipeline` or `genfeed-youtube` as applicable. This pack finishes and checks Reels; it does not synthesize animation or speech itself.
- Use `render_slides.py` for original carousels/story frames, `reel.py` for cover candidates and safe-zone preview, `ig_check.py` for validation and fixes, `preview.py` for feed/grid previews, and `schedule.py` for local draft schedules. Read each CLI help before running. Keep inputs and outputs separate, use fresh work directories, and preserve originals. The upstream fonts are Latin-oriented; for Hindi use supported Devanagari fonts and verify actual glyphs visually. Verify current platform limits before treating upstream specifications as official.
- Check every rendered file visually and using ffprobe when applicable, validate captions, cover crop, readability, audio, duration, and rights. Distinguish draft from a verified render. Do not fabricate missing images, views, or claims. Keep content platform-specific and avoid watermarks copied from other accounts.
- For analytics or content strategy invoke `instagram-growth-manager`. For publishing resolve the user's account using an authorized connector, then require explicit approval for exact asset, caption, audience, and schedule. No unapproved paid credits, new account connection, automatic posts, DMs or artificial engagement. Do not share credentials in chat. A local schedule JSON file is only a plan, not a scheduled post.

Upstream: https://github.com/social-media-skills/instagram-skill at 840fad350ba6ac948f6536e5e4130856f6e0065a. MIT and font licenses retained; external upload helper disabled; upstream sample images omitted.
