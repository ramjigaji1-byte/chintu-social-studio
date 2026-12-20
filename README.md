# Chintu Social Studio

A local-first, open-source toolkit combining seven agent skills for YouTube and Instagram production, growth analysis, and approval-based publishing. No API keys or paid services are required for the included local CLI. The AI agent skills provide workflows; they are not seven independent running bots.

## Quick start

Requires Python 3.9+, FFmpeg and FFprobe on PATH. Bun and Pillow are optional for the bundled specialist workflows. Install only the upstream dependencies you need, in isolated environments.

```sh
python install_skills.py
python -m studio doctor
python -m studio skills
python -m studio render cover.png narration.wav reel.mp4
python -m studio check reel.mp4
python -m studio analytics metrics.csv
```

Render uses supplied licensed imagery and audio to produce a portrait H.264/AAC video. Inspect the resulting file visually, including all captions and safe zones. For animation, AI narration, advanced editing, and captioning use the included specialist skills. A metadata-only local approval is not an upload:

```sh
python -m studio approve manifest.json reel.mp4 approval.json --yes
```

An approval records the exact manifest and video hashes; any edits require review again. A connected, authorized publishing integration is deliberately separate from this repository. No automated likes, follows, comments, scraping or account access is included.

## Seven included skills

- YouTube Agent Pro: channel workflows, planning, scripts, SEO.
- YouTube Shorts Pipeline: narration, captions and vertical video assembly.
- YouTube Agent Skill: channel audit, packaging and retention workflows.
- GenFeed YouTube: editing, branding and platform-specific metadata.
- Chintu YouTube Manager: orchestrates the above.
- Instagram Growth Manager: Reels strategy, metrics and content calendar.
- Instagram Reels Studio: local carousels, Stories, covers and previews.

The full bundled skills and their source licenses are in `skills-bundle.zip`. Run `python install_skills.py` to install complete workflows in `.agents/skills`, or extract it at the repository root to recover `skills/`. The repository includes the entry-point skill guides; their full references are in the archive. For a Codex-compatible agent, copy the extracted chosen skill directories to its project's `.agents/skills` folder. Activate only relevant skills per task. Review external tool integration instructions before configuring credentials. All embedded vendor sources retain their own licenses and attribution.

## Analytics input

CSV columns: `platform,format,age_days,views`. Groups are compared at matching content age and format; missing views are not interpreted as zero. This is not an analytics API integration.

## Tests

```sh
python -m unittest discover -s tests -v
```

No user data, account IDs, or credentials are included. The v0.1 CLI is a functional local foundation, not a 24/7 autonomous publisher.
