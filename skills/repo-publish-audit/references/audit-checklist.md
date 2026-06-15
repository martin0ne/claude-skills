# Repo Publish Audit — 7 dimensions

Each finding gets a severity: **BLOCKER** (must fix before publish) · **WARN** (should fix — professionalism/portfolio) · **OK**. Audit the working tree AND git history. Adversarial default: if unsure whether something is sensitive, mark BLOCKER until proven safe.

## 1. Secrets & credentials — BLOCKER if found

- API keys / tokens: `sk-…`, `AKIA…`, `ghp_…`/`gho_…`/`github_pat_…`, `AIza…` (Google), `xox…` (Slack), Bearer tokens.
- `.env` / `.env.*` committed (only `.env.example` with placeholders is OK).
- Private keys: `-----BEGIN … PRIVATE KEY-----`, `id_rsa`, `.pem`, `.p12`, `.pfx`, `.keystore`.
- Cloud/DB credentials: connection strings with passwords, `aws_secret_access_key`, `client_secret`.
- `.dvc/config` / config files with **remote storage credentials** OR local-path remotes that leak the home dir + username.
- **Check git history too** — a key removed from HEAD but present in any past commit is still exposed once pushed. If found: purge with `git filter-repo` AND rotate the credential.

## 2. PII & personal data — judgment call

- **Intentional public business contact** (e.g. a business email in a README contact section) = OK. Confirm intent with the user if ambiguous.
- **Leaked personal PII** = BLOCKER: private email/phone/address in code or data, personal info of third parties.
- **Home paths** revealing macOS username (`/Users/<name>/…`) in tracked config/code = WARN (unprofessional + minor info leak); genericize.

## 3. Confidential / client / employer data — BLOCKER if real

- "Sample"/"example"/"demo" files that are actually **real client or employer documents** (the most dangerous case — looks innocent). Verify each sample is synthetic: generic names, round/invented numbers, no real org identifiers.
- Real customer/client names, contracts, internal pricing, NDAs, employer-internal material (e.g. from a day job).
- Internal strategy/financials that shouldn't be public (business plans, unreleased roadmaps, internal metrics).

## 4. Git history — BLOCKER if secrets/junk in past commits

- Secrets in any historical commit (see dimension 1).
- Large/binary/junk files bloating history even if removed from HEAD.
- Commit messages leaking secrets, slurs, or unprofessional content.

## 5. Repository hygiene — WARN

- `.gitignore` present and adequate: covers `.DS_Store`, `.env`, `__pycache__/`, virtualenvs, data/cache dirs, build artifacts.
- No OS junk tracked (`.DS_Store`, `Thumbs.db`, `__MACOSX`, iCloud dup files like `… 2.ext`).
- No accidentally-committed large data/binary files, caches, or generated artifacts that should be reproducible.

## 6. Professionalism / portfolio quality — WARN (BLOCKER if embarrassing)

- README present, clear, in the intended audience language; explains what/why/how-to-run.
- LICENSE present and appropriate (MIT for code, CC BY 4.0 for docs/frameworks). Absence reads as unfinished to a recruiter.
- No embarrassing/half-finished content: stray `TODO`/`FIXME`/`XXX`/`HACK`, debug prints, commented-out junk, profanity, internal jargon, personal notes, "test123".
- No over-claims or content that contradicts the honesty pass (e.g. inflated metrics) — must be defensible to a skeptic.
- Code is runnable / tests pass (a portfolio repo that doesn't run is worse than no repo).

## 7. Licensing & attribution — WARN/BLOCKER

- LICENSE file matches stated license.
- Third-party content/data attributed; dataset licenses respected (e.g. public-data terms).
- No copied proprietary/closed-source code presented as own.

## Output shape per repo

```
REPO: <name>
VERDICT: SAFE TO PUBLISH | FIX FIRST
BLOCKERS: [ {dimension, finding, evidence(file:line / commit), remediation} ]
WARNINGS: [ {dimension, finding, remediation} ]
OK_NOTES: short list of what's clean (useful as portfolio evidence)
```
