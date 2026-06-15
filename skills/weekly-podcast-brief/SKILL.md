---
name: weekly-podcast-brief
description: Use to turn a weekly consolidation note into a ready-to-use NotebookLM podcast pack — a clean narrative source brief plus an Audio Overview instruction+prompt — so the user can generate a "week in review" audio to listen to on a walk. Auto-invoke right after a weekly consolidation is produced (e.g. a Monday review session), or on phrases like „podcast z tygodnia", „brief na spacer", „materiał do notebooklm z tygodnia", „audio z weekly", „zrób podcast z konsolidacji". This is the podcast step of a weekly review loop — it does NOT generate the weekly consolidation itself, it consumes it. Skip when no weekly consolidation exists yet (produce that first).
---

# Weekly Podcast Brief

## Overview

Each week the user produces a dense `weekly consolidation` note (a Monday review session). It is hard to
cognitively hold 20–30 deliverables — they need to be re-shaped into a small number of interlocking
**threads** the user can absorb passively while walking. This skill distills the latest weekly consolidation
into a **NotebookLM podcast pack**: one clean, self-contained source brief plus a customize-prompt for
NotebookLM's Audio Overview. The output is for *listening, not canon* — insights return through a
human review gate.

**This is a manual loop, by design.** A true cron/scheduled job will NOT work here: (1) the distillation
needs an LLM, not a deterministic script; (2) the notes may live in a cloud-synced location invisible to
the OS scheduler. So the "weekly loop" = this skill firing inside the user's natural Monday session,
right after the weekly consolidation is written. No new scheduled job.

## When to use

- **Primary (auto):** immediately after a `weekly consolidation` note is created/updated in a Monday
  session — produce the podcast pack as the closing step of the weekly loop.
- **On-demand:** the user says „podcast z tygodnia", „brief na spacer", „audio z weekly", „materiał do
  notebooklm z tygodnia", etc.
- **Skip:** if no weekly consolidation exists for the period yet → produce/locate that first. This skill
  consumes the consolidation, never replaces it.

## Workflow

Read `references/templates.md` for the exact brief structure, the NotebookLM customize-prompt template,
the cleanliness NIE-list, and the file-naming convention. Keep that detail in the reference, not here.

1. **Locate the source.** Find the newest weekly consolidation:
   `<vault>/AI-wiki/sessions/<DATE> — weekly consolidation.md`
   List the folder, pick the latest dated file, read it in full. Optionally skim any current live-status
   notes for framing (tone, what is "now").

2. **Distill into 4–6 causal threads, not a list.** This is the whole point: cognitive compression.
   Collapse the week's deliverables into a handful of threads that *cause one another* (typical spine:
   funnel → portfolio → ladder/strategy → rigor-layer/tools → core tension). End on the real
   tension/decision, not a tidy wrap-up. Use the thread skeleton in `references/templates.md`.

3. **Apply the cleanliness gate (hard, privacy).** The source goes to NotebookLM = Google. Strip every
   confidential client/pilot name and every cost figure; describe those threads generically. Public job
   postings the user applied to are acceptable but used sparingly. See the NIE-list in
   `references/templates.md`.

4. **Write the source brief.** Self-contained (NotebookLM does not know the source notes), narrative but
   structured, ~2000–3500 words, third-person about the user, ending with 3 "pytania na spacer" + "cyfry
   tygodnia". Save to:
   `<project>/prompts/<DATE> — Brief — co zrobiliśmy <okres> (źródło do podcast).md`

5. **Write the instruction + prompt file (separate file).** Setup steps (paste-as-"Copied text"
   workflow) + a customize prompt that walks the two hosts through exactly the threads from step 2 and
   keeps the tension sharp. Save to:
   `<project>/prompts/<DATE> — NotebookLM podcast retro tygodnia (instrukcja + prompt).md`

6. **Report briefly.** Give the user both file paths, the thread list (so they see the structure before
   listening), and the one-line cleanliness note. Remind: output = candidate; bring 2–3 insights back
   through the review gate.

## Guardrails

- **Do not invent facts or numbers.** Everything traces to the weekly consolidation / live-status notes.
  If a number is not in the source, omit it — never fabricate connective "spoiwo".
- **Two files, kept separate.** The source brief is pasted into NotebookLM in full; the instruction/prompt
  lives in its own file so it is not ingested as a source.
- **Reuse, do not duplicate.** This skill is only the podcast step of the weekly loop. It never
  regenerates the weekly consolidation and never writes to `sessions/` — it writes only the two files in
  `prompts/`.
- **Output is candidate, not canon.** NotebookLM audio is for learning on a walk; anything worth keeping
  re-enters the notes through the human review gate (fact-check vs the live-status notes).

## References

- `references/templates.md` — brief skeleton, customize-prompt template, cleanliness NIE-list, naming
  convention, and a worked example.
