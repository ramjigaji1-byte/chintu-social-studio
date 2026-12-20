# Chintu Social Studio

A local-first, open-source toolkit combining seven agent skills for YouTube and Instagram production, growth analysis, and approval-based publishing. No API keys or paid services are required for the local video workflow when you provide your own audio. The AI agent skills provide workflows; they are not seven independent running bots.

## Quick start (v0.2)

1. Download or clone this repository and extract it.
2. Install Python 3.9+ and FFmpeg (including FFprobe) and add them to PATH.
3. On Windows, double-click **launch.bat**. On macOS/Linux, run `sh launch.sh`.
4. The local dashboard opens at http://127.0.0.1:8765. Create a project, upload an original image and narration, render, watch the preview, review the exact metadata, then export your approved ZIP.

The dashboard has four pages: Production, Project library, Analytics and Connections. Projects stay under `data/jobs` (ignored by Git). Uploaded audio must be no longer than 180 seconds. The render is a still-image portrait video, not a character animation generator. Optional Hindi narration uses an external Edge TTS service, which requires internet access, may change or be unavailable, and must be used in compliance with its terms. To try it:

```sh
python -m pip install -r requirements-optional.txt
```

No live publishing, account authorization wizard, scheduling, auto-following or engagement manipulation is implemented. Approvals are local export permissions only.

### Optional read-only account connection

Set `YOUTUBE_ACCESS_TOKEN` or `INSTAGRAM_ACCESS_TOKEN` in your local process environment before launching, using a token obtained through that platform's official authorized OAuth flow. Do not paste credentials into the dashboard or commit them to Git. YouTube requires an appropriate read-only YouTube Data API authorization; Instagram requires an eligible professional account and authorized Instagram API token. Real account connectivity depends on your app permissions and tokens. See [YouTube API docs](https://developers.google.com/youtube/v3/docs/channels/list) and [Instagram API docs](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/).

## Command-line quick start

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

An approval records the exact manifest and video hashes; any edits require review again. A connected publishing integration is deliberately separate from this repository. The Connections page only checks authorized account information. No automated likes, follows, comments, scraping or account access is included.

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

CSV columns: `platform,format,age_days,views`. Groups are compared at matching content age and format; Use complete rows with numeric views; do not enter missing data as zero. This is not an analytics API integration.

## Tests

```sh
python -m unittest discover -s tests -v
```

No user data, account IDs, or credentials are included. The v0.2 dashboard and CLI are a functional local foundation, not a 24/7 autonomous publisher. Tests cover real FFmpeg rendering, local export approval, stale-receipt rejection, CSV analytics and mocked read-only API responses. The external narration and actual social-account authorization are not required for tests.

See [launch and promotion plan](docs/launch.md) for the public project roadmap.
