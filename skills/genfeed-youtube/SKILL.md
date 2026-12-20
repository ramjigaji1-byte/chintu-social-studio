---
name: genfeed-youtube
description: Use GenFeed's YouTube and media workflows for branded Shorts, titles, descriptions, thumbnails, video analysis, storyboards, clip cutting, caption layout and brand consistency. Useful for original vertical Hindi story promotions and repurposing recordings.
---

# GenFeed YouTube

Includes the seven upstream editorial YouTube workflows and two media companions (clip-cutter and video-brand-profile). The original skill text, companion scripts and resources are under references/upstream. Open only relevant WORKFLOW.md files. Channel warmup is omitted because it proposes account engagement routines and unsupported algorithm assumptions. Other GenFeed modules or paid integrations referred to by upstream instructions are not included.

- For Shorts begin with [YouTube Shorts](references/upstream/youtube/youtube-shorts/WORKFLOW.md). Refer to the [brand profile](references/upstream/media/video-brand-profile/WORKFLOW.md), [thumbnail](references/upstream/youtube/youtube-thumbnail/WORKFLOW.md), [title](references/upstream/youtube/youtube-title/WORKFLOW.md) and [description](references/upstream/youtube/youtube-description/WORKFLOW.md) workflows as needed. For an original teaser use the storyboard workflow with authorized assets instead of inventing existing footage.
- The [clip cutter](references/upstream/media/clip-cutter/WORKFLOW.md) needs Bun, FFmpeg and FFprobe with libass. Check runtime and filters first. Work on copies in a fresh output directory: upstream scripts remove intermediate files during export. Without Bun, use authorized available FFmpeg editing tools or provide a cut plan. Do not treat instructions as proof of rendering.
- Keep Hindi captions readable on phone screens, do not crop key faces or captions under interface overlays, use a verified CTA, and check render duration, 9:16 framing, audio and final visuals. Avoid warmup actions that involve artificial engagement, deceptive tagging, unsolicited outreach, or automated likes. Do not post, schedule or message without explicit authorization.

Upstream source: https://github.com/genfeedai/skills at commit `65cf42bad2cdd58e9e16efe1bdf4999f2e54ee73`. MIT license retained.
