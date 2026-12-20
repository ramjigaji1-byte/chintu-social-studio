---
name: youtube-shorts-pipeline
description: Use the Verticals v3 YouTube Shorts Pipeline for planning and producing original vertical videos, Hindi voiceover, B-roll, captions, music, thumbnails and optional YouTube uploads. Suitable for original audio-fiction story promotions and Shorts/Reels deliverables.
---

# YouTube Shorts Pipeline (Verticals)

Read the pinned upstream [workflow](references/upstream/WORKFLOW.md) and [README](references/upstream/README.md), including its setup and troubleshooting references. The complete Python package, local niche profiles, dependency manifests and setup helper are bundled under references/upstream. Run commands from that directory or install the package in an isolated virtual environment as documented, after checking environment and permissions.

- For no-budget work, prefer the user's existing original footage/images and narration, or local assets and already available free tools. Ollama requires an installed model; Edge TTS requires network and may be unavailable. Image generation can require a service key and cost; do not assume an unlimited free tier. Do not provision paid services, install large models, or store credentials unless authorized. Inspect dependency availability first.
- The upstream `run` command includes upload. Use `draft` or `produce` separately; do not invoke `run` or `upload` without explicit publishing authorization. Never silently create an upload or configure OAuth. Use separate verified connected publishing tools if available. The current upstream uploader supports YouTube; don't claim direct Reels/TikTok uploads.
- For an original Hindi thriller teaser, preserve characters and story canon; use narration in Devanagari, matching image scenes, correctly rendered readable Hindi captions, 9:16 composition, and a truthful series CTA. Use only authorized visual, audio and font assets. Keep each deliverable separate.
- Check actual dependencies, render duration, dimensions, audio and subtitles, then visually inspect output. If unavailable, prepare the storyboard and narration; report exact missing dependencies and what was not rendered or published. Never claim that the source install alone creates videos.

Upstream source: https://github.com/rushindrasinha/youtube-shorts-pipeline at commit `48835dea9c0cc9d119e19ad9365717006d6f59a6`. MIT license retained.
