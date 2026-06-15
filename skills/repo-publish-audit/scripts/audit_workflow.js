export const meta = {
  name: 'repo-publish-audit',
  description: 'Agentic pre-publish audit: per-repo 7-dimension auditor + adversarial verify of BLOCKERs + per-repo verdict',
  phases: [
    { title: 'Audit', detail: 'one auditor agent per repo across 7 dimensions' },
    { title: 'Verify', detail: 'adversarial verifier per BLOCKER finding' },
  ],
}

// Pass absolute repo paths as the Workflow `args` array, e.g.
// Workflow({ scriptPath: ".../audit_workflow.js", args: ["/Users/x/Documents/repoA", "/Users/x/Documents/repoB"] })
const repos = Array.isArray(args) ? args : (args ? [args] : [])
if (!repos.length) { log('No repo paths in args — pass absolute paths as args array.'); return { error: 'no repos' } }

const FINDING = {
  type: 'object',
  required: ['dimension', 'severity', 'finding', 'evidence', 'remediation'],
  properties: {
    dimension: { type: 'string', description: 'one of: secrets / pii / confidential / history / hygiene / professionalism / licensing' },
    severity: { type: 'string', description: 'BLOCKER | WARN | OK' },
    finding: { type: 'string' },
    evidence: { type: 'string', description: 'file:line or commit hash + short quote' },
    remediation: { type: 'string', description: 'one concrete fix' },
  },
}
const AUDIT_SCHEMA = {
  type: 'object',
  required: ['repo', 'verdict', 'findings', 'ok_notes'],
  properties: {
    repo: { type: 'string' },
    verdict: { type: 'string', description: 'SAFE TO PUBLISH | FIX FIRST (FIX FIRST if any BLOCKER)' },
    findings: { type: 'array', items: FINDING },
    ok_notes: { type: 'array', items: { type: 'string', description: 'what is clean — reusable as portfolio evidence' } },
  },
}
const VERDICT_SCHEMA = {
  type: 'object',
  required: ['is_real_blocker', 'reasoning'],
  properties: {
    is_real_blocker: { type: 'boolean', description: 'true if this is a genuine must-fix-before-public issue; false if false-positive/over-cautious' },
    reasoning: { type: 'string' },
    downgraded_to: { type: 'string', description: 'if not a real blocker: WARN or OK' },
  },
}

const auditPrompt = (repo) => `You are a pre-publish security & professionalism auditor. The repo at "${repo}" is about to be made PUBLIC on GitHub — permanent once pushed.
Audit it across 7 dimensions (read them as: 1 secrets/credentials, 2 PII/personal data, 3 confidential/client/employer data, 4 git history, 5 hygiene/.gitignore/junk, 6 professionalism/README/LICENSE, 7 licensing/attribution).
Concretely:
- Run \`git -C "${repo}" ls-files\` and READ every tracked file that could carry sensitive content (configs, data/*.json, .env*, examples/sample-*, READMEs, source).
- Inspect \`.dvc/config\` and any config for credentials or home-path/username leaks (/Users/<name>/...).
- Scan git history: \`git -C "${repo}" log --oneline\` and grep history for secrets if suspicious.
- For every "sample"/"example"/"demo" file: judge whether it is genuinely SYNTHETIC or possibly REAL client/employer data — this is the most dangerous case. State your evidence.
- Judge README/LICENSE presence and whether prose reads professional & honest (no embarrassing TODO/debug/jargon, no over-claims, no internal strategy/pricing/client identities leaked).
Be adversarial: assume something is hidden until you've read enough to clear it. Mark BLOCKER for anything that must be fixed before public, WARN for professionalism gaps, OK for clean items. Set verdict=FIX FIRST if any BLOCKER, else SAFE TO PUBLISH. Return structured findings with file:line/commit evidence and a one-line remediation each.`

// Phase Audit → per BLOCKER, adversarial verify (pipeline: each repo's verify starts as soon as its audit lands)
const results = await pipeline(
  repos,
  (repo) => agent(auditPrompt(repo), { label: `audit:${repo.split('/').pop()}`, phase: 'Audit', schema: AUDIT_SCHEMA }),
  async (audit, repo) => {
    if (!audit) return { repo, verdict: 'ERROR', findings: [], ok_notes: [] }
    const blockers = (audit.findings || []).filter(f => f.severity === 'BLOCKER')
    const verified = await parallel(blockers.map(b => () =>
      agent(`Adversarially verify this claimed BLOCKER before we treat it as must-fix-before-public. Repo "${repo}". Claim: ${b.finding}. Evidence: ${b.evidence}. Read the actual file/commit and decide: is this a GENUINE blocker for a public repo, or a false-positive / over-cautious flag (e.g. CSS in HTML matched a regex, an intentional public business email, a genuinely synthetic sample)? Default to is_real_blocker=true only if truly sensitive.`,
        { label: `verify:${(b.dimension||'?')}`, phase: 'Verify', schema: VERDICT_SCHEMA })
        .then(v => ({ ...b, verified: v }))
    ))
    // downgrade false-positives
    const reconciled = (audit.findings || []).map(f => {
      if (f.severity !== 'BLOCKER') return f
      const match = verified.find(v => v && v.finding === f.finding)
      if (match && match.verified && match.verified.is_real_blocker === false) {
        return { ...f, severity: (match.verified.downgraded_to || 'WARN'), note: 'downgraded by adversarial verify: ' + (match.verified.reasoning || '') }
      }
      return f
    })
    const realBlockers = reconciled.filter(f => f.severity === 'BLOCKER')
    return { ...audit, findings: reconciled, verdict: realBlockers.length ? 'FIX FIRST' : 'SAFE TO PUBLISH', blocker_count: realBlockers.length }
  }
)

return { audited: repos.length, results }
