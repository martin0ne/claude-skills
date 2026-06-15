# claude-skills

A toolkit of reusable [Claude Code](https://docs.anthropic.com/en/docs/claude-code) **skills** — self-contained packages (`SKILL.md` + bundled scripts/references/assets) that turn a general agent into a specialized one for a specific workflow. Built and used in production as part of my day-to-day AI build work.

Each skill follows the progressive-disclosure model: a short metadata header decides *when* the skill fires, the body carries the *how*, and bundled resources load only when needed.

## Skills

| Skill | What it does |
|---|---|
| **`kb-rag`** | Retrieval over a folder of project/client documents with **source provenance** (file:line citations) — a small, dependency-light BM25 index in pure Python stdlib. Answers "what do the docs say about X — and where exactly". |
| **`repo-publish-audit`** | Pre-publication gate for any repo going public: a deterministic secret/PII pre-scan **plus** an agentic multi-dimension audit (secrets, PII, confidential data, git history, hygiene, licensing) with adversarial verification → a per-repo SAFE / FIX-FIRST verdict. Defense in depth: the agent and the grep catch different classes of risk. |
| **`case-study-builder`** | Distills a project, product, or tool into a recruiter-readable case study (context → problem → solution → stack → impact → lessons). |
| **`ai-workshop`** | Generates a ready-to-run "AI adoption" workshop pack from a topic or industry — agenda, exercises, use-case discovery, deck outline. |
| **`weekly-podcast-brief`** | Turns a dense weekly review into a clean, self-contained source brief plus an audio-overview prompt — re-shaping a long week into a handful of interlocking threads for passive listening. |

> A larger, standalone agent — a multi-step ReAct document agent with a human-approval gate and cited reports — lives in its own repo: **[agent-flow](https://github.com/martin0ne/agent-flow)**.

## Using a skill

These are [Claude Code skills](https://docs.anthropic.com/en/docs/claude-code). Drop a skill folder into `~/.claude/skills/` (or your project's skills directory) and Claude Code discovers it automatically — the `description` in each `SKILL.md` decides when it triggers. Scripts under `scripts/` can be run directly; `references/` and `assets/` load on demand.

```
skills/<name>/
├── SKILL.md            # metadata (name + description) + instructions
├── references/         # docs loaded into context as needed
├── scripts/            # executable helpers
└── assets/             # templates used in output
```

## Author

Marcin J. Ołdak — AI builder. [mjoldak.pl](https://www.mjoldak.pl) · [github.com/martin0ne](https://github.com/martin0ne)

## License

[MIT](LICENSE) — use freely, attribution appreciated.
