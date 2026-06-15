#!/usr/bin/env bash
# repo-publish-audit — deterministic pre-scan (Step 1)
# Greps TRACKED files + full git history for secret/PII patterns, lists risky files,
# dumps .dvc/config (local remotes leak home paths), reports .gitignore/LICENSE/.DS_Store.
# Usage: bash scan_secrets.sh <repo-path> [<repo-path> ...]
# High-signal but noisy: expect false positives (CSS in HTML, `token` vars, lockfile URLs).
# This is the floor, not the verdict — the agentic audit (Step 2) makes the judgment calls.

set -u

SECRET_PAT='sk-[a-zA-Z0-9]{20}|AKIA[0-9A-Z]{16}|ghp_[a-zA-Z0-9]{20}|gho_[a-zA-Z0-9]|github_pat_|xox[baprs]-|AIza[0-9A-Za-z_-]{20}|-----BEGIN [A-Z ]*PRIVATE KEY-----|aws_secret_access_key|client_secret|Bearer [a-zA-Z0-9._-]{20}'
PII_PAT='/Users/[a-z._-]+|/home/[a-z._-]+|\+48[0-9 ]{9}|password\s*[=:]|passwd\s*[=:]|api[_-]?key\s*[=:]|secret\s*[=:]|access[_-]?token\s*[=:]'
RISKY_FILES='\.env($|\.|/)|secret|credential|\.pem$|\.key$|id_rsa|\.pfx$|\.p12$|\.keystore$'

if [ "$#" -eq 0 ]; then echo "usage: bash scan_secrets.sh <repo-path> [...]" >&2; exit 2; fi

overall=0
for D in "$@"; do
  echo "============================================================"
  echo "REPO: $D"
  echo "============================================================"
  if [ ! -d "$D/.git" ]; then echo "  ⚠️  not a git repo (no .git)"; echo; continue; fi

  files=$(git -C "$D" ls-files)
  echo "--- meta ---"
  echo "  commits: $(git -C "$D" rev-list --count HEAD 2>/dev/null)  tracked files: $(echo "$files" | grep -c . )"
  test -f "$D/.gitignore" && echo "  .gitignore: present" || { echo "  .gitignore: ⚠️ MISSING"; overall=1; }
  ls "$D" 2>/dev/null | grep -qiE '^license' && echo "  LICENSE: present" || echo "  LICENSE: ⚠️ missing (professionalism)"
  dscount=$(find "$D" -name .DS_Store -not -path '*/.git/*' 2>/dev/null | wc -l | tr -d ' ')
  echo "  .DS_Store on disk: $dscount (tracked: $(echo "$files" | grep -c DS_Store))"

  echo "--- risky filenames (TRACKED) ---"
  echo "$files" | grep -iE "$RISKY_FILES" && overall=1 || echo "  (none)"

  echo "--- .dvc/config (local remote leaks home path/username) ---"
  test -f "$D/.dvc/config" && cat "$D/.dvc/config" | sed 's/^/  /' || echo "  (none)"

  echo "--- SECRET patterns in TRACKED files ---"
  if [ -n "$files" ]; then git -C "$D" grep -nIE "$SECRET_PAT" -- $files 2>/dev/null | head -30 || echo "  (no hits)"; fi
  echo "--- PII/path patterns in TRACKED files ---"
  if [ -n "$files" ]; then git -C "$D" grep -nIE "$PII_PAT" -- $files 2>/dev/null | head -30 || echo "  (no hits)"; fi

  echo "--- SECRET patterns across FULL GIT HISTORY (deleted-but-still-exposed) ---"
  allrefs=$(git -C "$D" rev-list --all 2>/dev/null)
  if [ -n "$allrefs" ]; then git -C "$D" grep -nIE "$SECRET_PAT" $allrefs 2>/dev/null | head -15 || echo "  (no hits in history)"; fi
  echo
done

echo "============================================================"
echo "pre-scan done. overall structural flag: $overall (0=ok, 1=missing .gitignore/risky files found)"
echo "NOTE: grep hits need human/agent triage — many are false positives. Run Step 2 (agentic audit) next."
exit 0
