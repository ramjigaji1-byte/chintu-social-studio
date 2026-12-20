---
name: youtube-agent-skill
description: Use UtilLayer's YouTube Agent Skill toolkit to review video hooks, title-thumbnail pairings, spoken scripts, Shorts clips, retention, SEO, publishing plans and edit decisions. Use for improving original Hindi and English YouTube content.
---

# YouTube Agent Skill

Read the bundled [README](references/upstream/README.md) for the list of 12 upstream workflows. Resolve the workflow inside references/upstream/skills/<workflow-name>/WORKFLOW.md. Original sibling directories and helper scripts are retained, with cross-references adjusted for WORKFLOW.md.

- For script hooks read yt-script; for a Short read yt-shorts and its dependencies; for titles and thumbnails use yt-package; for retention use yt-retention and the actual export; for description and relevant keywords use yt-seo. For audience and scheduling use yt-audit and yt-plan. Read only the necessary workflow.
- Python helpers use standard-library tooling. Run only on authorized files, use explicit input/output paths, and report actual tool results. Their lexical heuristics are English-oriented; for Hindi, use spoken naturalness, clear conflict, accurate story claims, and real retention data instead of pretending those scores are multilingual.
- For original audio-fiction, package each original teaser as a standalone scene with a hook, story-accurate ending and CTA. No misleading promises or invented proof. No posting or contact without explicit authorization. This toolkit writes and analyzes; video generation and publishing require separate tools.

Upstream source: https://github.com/utillayer/youtube-agent-skill at commit `e0ac1e7476e71bed780a6e2ae19a929e40146c87`. MIT license retained.
