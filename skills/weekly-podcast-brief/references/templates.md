# Templates & rules — weekly-podcast-brief

Detail for the skill. Two output files per run, both in
`<project>/prompts/`. Output language: **Polish** (source brief and prompt in Polish;
NotebookLM Audio Overview generated in Polish).

---

## 1. File naming convention

- Source brief: `<DATE> — Brief — co zrobiliśmy <okres> (źródło do podcast).md`
- Instruction+prompt: `<DATE> — NotebookLM podcast retro tygodnia (instrukcja + prompt).md`

`<DATE>` = the consolidation's date in `YYYY-MM-DD`. `<okres>` = the week span, e.g. `08-15.06`.

---

## 2. Source brief skeleton (file 1)

Self-contained, narrative-but-structured, ~2000–3500 words, **third person about the user** (the podcast
hosts talk *about* them). Frontmatter:

```
---
date: <DATE>
type: brief
tool: NotebookLM
purpose: źródło do podcastu retro — kognitywne ułożenie tygodnia <okres>
status: gotowe
tags: [notebooklm, audio, retro, weekly, brief]
---
```

Body structure (adapt thread count/titles to the actual week — 4 to 6 threads):

1. **Title + one-line framing** — "Tydzień <okres> — co naprawdę się wydarzyło i dlaczego" + a sentence
   saying the goal is *structure, not a list of 30 things*.
2. **Context block** — who the user is and where their current focus stands, in calibrated terms (no
   drama — describe their real state factually). One sentence that spans the whole week (the through-line).
3. **4–6 causal threads** — each a `## Wątek N — <title>` section. Threads should *cause one another*.
   A reliable spine (adapt to the user's actual situation):
   - Funnel / survival (applications, follow-ups — what actually moves income)
   - Portfolio-instead-of-tenure (site, demos, repos — bypassing an experience barrier)
   - Ladder / strategy (the near-term path → the next skill gate → the longer-term goal)
   - Rigor layer / tools built (compound, builds credibility, but not direct survival)
   - **Core tension** (execution vs system-building; displacement vs compound) — do NOT flatten this; it
     is the cognitive payload the user most wants to understand.
4. **"Trzy pytania na spacer"** — 3 open questions tied to the real tensions; leave them open (the user
   answers on the walk).
5. **"Cyfry tygodnia"** — the concrete numbers, pulled verbatim from the consolidation (applications,
   builds, decisions, etc.). Never fabricate.

Tone: partnerski, konkretny, bez korporacyjnej waty, bez hype'u, lekki tough-love OK.

---

## 3. Instruction + prompt skeleton (file 2)

Frontmatter `type: prompt, tool: NotebookLM, status: gotowe`. Body:

- **Cel** — one paragraph: cognitive ordering of the week into N threads; output = listen, not canon.
- **Granica** — one line restating the cleanliness rule (clean source, no client/cost data → Google).
- **Krok po kroku** — 3 steps: new/append notebook → paste file 1 as "Copied text" (open the note,
  Cmd+A, copy, "+ Add source" → "Copied text") → Audio Overview → Customize → paste prompt → Generate,
  język polski. Optional: add the full weekly consolidation as a 2nd source for a sharper read.
- **Prompt do "Customize"** — a fenced block. It must: name the format (szczera rozmowa dwóch osób
  pomagających użytkownikowi poukładać tydzień), set length (~12–14 min), **walk the hosts through exactly
  the N threads from file 1 in order**, explicitly refuse to flatten the core tension, press on the small
  blocking decisions of the week, and end by voicing the three "pytania na spacer" and leaving them open.
- **Po odsłuchu** — tuning + gate reminder (return 2–3 insights → review gate, fact-check vs live-status notes).
- **Powiązane** — wikilinks to file 1 and any local NotebookLM how-to guide.

---

## 4. Cleanliness gate — NIE-list (hard, RODO)

The source goes to NotebookLM = Google. Cleanliness rules:

- **NIE** confidential client/pilot names (e.g. pilot partners). Describe generically: "poufne dane
  klienta", "pierwszy pilot".
- **NIE** cost figures / API spend / pricing internals. Describe generically: "wrażliwe koszty".
- **NIE** secrets, tokens, personal data of third parties.
- **Sparingly OK:** names of public job postings the user applied to (they are public) — but prefer
  describing the *type* of role over listing many company names; the cognitive value is the structure,
  not the roster.
- **NIE** dumping source files with client data as extra sources.

When in doubt, generalize. The brief's value is the thread structure, never the sensitive specifics.

---

## 5. Illustrative example (shape, not real data)

A typical run distills a week's consolidation into ~5 causal threads. Example shape:

1. **Lejek / survival** (np. „1 → 17 aplikacji") — why funnel freshness, not another built system, is now #1
2. **Portfolio zamiast stażu** (strona, demo, repa) — bypassing an experience barrier
3. **Drabina / strategia** (near-term path → next skill gate → longer-term goal; identity = builder)
4. **Warstwa rygoru** (tools built, process, routines) — credibility, compound, not direct survival
5. **Główne napięcie** (egzekucja vs budowanie systemu — displacement vs compound) + the small
   blocking decisions of the week

Three "pytania na spacer" should tie to the real tensions and stay open (the user answers on the walk).
Files follow the naming convention in section 1, e.g.:
`<DATE> — Brief — co zrobiliśmy <okres> (źródło do podcast).md` +
`<DATE> — NotebookLM podcast retro tygodnia (instrukcja + prompt).md`. Use this shape as the quality bar.
