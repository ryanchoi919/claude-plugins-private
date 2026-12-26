# claude-plugins-private

ryanchoi's private Claude Code plugin marketplace. One repo, one marketplace, multiple plugins under `plugins/<name>/` — the same layout `anthropics/claude-plugins-official` uses, just private and personal.

This is the default home for a new plugin. Once something here is generally useful and safe to share, it graduates out into a public marketplace repo instead.

## Install

```
/plugin marketplace add ryanchoi919/claude-plugins-private
/plugin install <plugin-name>@ryanchoi-private
```

Private repo — Claude Code needs GitHub access to fetch it (`gh auth status`, or a `GITHUB_TOKEN` with repo read access).

## Plugins

| Plugin | Description |
|---|---|
| [`blog-content-pipeline`](plugins/blog-content-pipeline) | Constitution-driven, approval-gated content pipeline for niche blogs; optional keyword-volume research and article-to-comic handoff |
| [`community-post-kit`](plugins/community-post-kit) | Voice-driven drafting kit for maker-community posts (Disquiet, Indie Hackers, ...) with publish-status tracking |
| [`gh-issue-flow`](plugins/gh-issue-flow) | GitHub issue/PR lifecycle kit on `gh` cli: create an issue, pick the next one to work on, merge a PR (CI check, merge, cleanup) |
| [`repo-health-audit`](plugins/repo-health-audit) | Recurring full-repo audit across security/UX/performance/DB lenses; files issues only for P0/P1 findings and opens auto-fix PRs for the mechanical ones |
| [`careerfit`](plugins/careerfit) | Headhunter-style career kit: evidence-backed career store (top-down interview from scratch), job search on Saramin / JobKorea / BusinessPeople, per-posting strategy brief, resume / career description / portfolio with a claims ledger and final consistency review, result tracking |
| [`notion-template-studio`](plugins/notion-template-studio) | Notion marketplace template kit: plan → build → test → verify, shared rubric with per-type items, blind verifier agent, approval gates for submit/publish/delete; runs inside the notion-templates repo |
| [`webtoon-desk`](plugins/webtoon-desk) | Learning-goal-driven webtoon pre-production: lesson brief (or a finished article) → cause-and-effect story with setup/payoff table → panel script and dialogue → scene plan and image prompts; approval at each stage, cold-reader story review and lesson review |

## Adding a new plugin

1. `mkdir plugins/<name>` and build it like any standalone plugin (`.claude-plugin/plugin.json` + `skills/`), just without its own `marketplace.json` — this repo's root `marketplace.json` is the only one.
2. Add an entry to the root `.claude-plugin/marketplace.json`'s `plugins` array: `{"name": "<name>", "source": "./plugins/<name>", "description": "..."}`.
3. Commit and push. Anyone with this marketplace added picks it up on `/plugin marketplace update` (or `/reload-plugins`).

## Graduating a plugin to public

Move `plugins/<name>` into the public marketplace repo's `plugins/` directory (same structure), add its entry to that repo's `marketplace.json`, remove the entry and directory here, and update anyone with an existing install to switch marketplaces.
