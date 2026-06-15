---
name: repo-publish-audit
description: Use before making any git repository public — gh repo create --public, gh repo edit --visibility public, first push to a public remote, or sharing a repo/portfolio link externally. Runs a deterministic secret/PII pre-scan plus an agentic multi-dimension audit (secrets, PII, confidential/client data, git history, hygiene, professionalism, licensing) with adversarial verification, then returns a per-repo SAFE-TO-PUBLISH / FIX-FIRST verdict with concrete remediation. Treat it as a hard gate — never push or flip a repo to public without running it first. Auto-invoke on keywords like "opublikuj repo", "wystaw na GitHub", "zrób publiczne", "publish repo", "make public", "portfolio repo", "wrzuć na githuba", "upewnij się że nic poufnego".
---

# Repo Publish Audit

## Overview

Gate that prevents confidential, embarrassing, or unprofessional content from reaching a public repository, and confirms each published repo reads as portfolio-grade work. Once a repo is public on GitHub, anything in it — including content deleted from HEAD but still in git history — is effectively permanent (cloned, cached, indexed). This skill is the sanity check before that irreversible, outward-facing step.

Serves two goals at once: **protect** (no secrets/PII/client data leak) and **polish** (license + clean README + no debug junk), because a public repo often doubles as a portfolio artifact that others will judge.

## Core principle

**Public is forever, and git history is part of "public".** A clean working tree is not enough — a secret committed three commits ago and removed is still exposed once pushed. Audit the tree AND the history. When in doubt, treat a finding as a BLOCKER until proven safe (adversarial default).

## Workflow — 4 steps

### Step 1 — Deterministic pre-scan (fast, high-signal)

Run the bundled scanner against every candidate repo. It greps tracked files AND full git history for secret/PII patterns, lists `.env`/key files, dumps `.dvc/config` (local remotes leak home paths + macOS username), and reports `.gitignore` / LICENSE / `.DS_Store` status.

```bash
bash scripts/scan_secrets.sh <repo-path> [<repo-path> ...]
```

The pre-scan catches high-signal cases but produces false positives (CSS in HTML, `token` variables, lockfile URLs) and misses judgment calls. It is the floor, not the verdict.

### Step 2 — Agentic audit (judgment, per repo, adversarially verified)

Run the bundled Workflow script via the **Workflow tool**, passing absolute repo paths as `args`. It spawns one auditor per repo across the 7 dimensions, then an adversarial verifier per BLOCKER (confirms true-positive / kills false-positive), then synthesizes a per-repo verdict.

```
Workflow({ scriptPath: "<this-skill>/scripts/audit_workflow.js", args: ["/abs/repo1", "/abs/repo2"] })
```

Read `references/audit-checklist.md` before judging — it defines the 7 dimensions and severities. The judgment calls a grep cannot make:
- Is a "sample"/example file genuinely synthetic, or real client/employer data wearing a sample's name?
- Is an email/name an intentional public business contact, or leaked personal PII?
- Does prose leak internal strategy, pricing, client identities, or employer-confidential material?
- Does the README/commit history read as professional, or expose half-finished/embarrassing notes?

Severities: **BLOCKER** (must fix before publish) · **WARN** (should fix, professionalism) · **OK**.

### Step 3 — Report + remediate

Present findings grouped by repo, BLOCKER first, each with a one-line remediation. Apply fixes (see cheatsheet). Re-run Step 1 to confirm BLOCKERs are gone.

### Step 4 — Publish only on green + explicit human go

Publishing is outward-facing and hard to reverse. Even after a green audit, get the user's explicit go-ahead before `gh repo create --public` / visibility flip / push. **Never auto-publish.**

## Remediation cheatsheet

- **Home-path / username leak in `.dvc/config`** (`/Users/<name>/...` local remote): remove the local remote or replace with a placeholder — a local-path DVC remote is useless to cloners anyway.
- **Secret in git history** (not just HEAD): `git filter-repo --replace-text` / `--invert-paths` to purge across all commits, then rotate the leaked credential regardless.
- **Missing `.gitignore`**: add one covering `.DS_Store`, `.env`, `__pycache__/`, data/cache dirs, venvs.
- **Missing LICENSE**: add an appropriate one (MIT for code, CC BY 4.0 for docs/frameworks) — absence reads as unfinished to a recruiter.
- **Real data in "samples"**: replace with synthetic data, or remove.

## Resources

- `scripts/scan_secrets.sh` — deterministic pre-scan (Step 1).
- `scripts/audit_workflow.js` — agentic multi-repo audit Workflow (Step 2).
- `references/audit-checklist.md` — the 7 audit dimensions, severities, and judgment guidance.

## Notes

- Complements (does not replace) `security-review`, which hunts code vulnerabilities; this skill answers the narrower "is it safe and professional to make THIS repo public".
- Intended to run as a mandatory pre-publish gate in any workflow where repos go public.
