---
name: podcastify
description: Turn a research-paper PDF into a delightful 16-17 minute single-host narrative podcast (podcast.mp3), with every substantive claim grounded in a verbatim PDF excerpt via the find-evidence-in-paper skill. Spawns ONE autonomous background agent that runs the proven 5-phase pipeline (per-section explanations → synthesizer → narrative refinement with hook+arc → hallucination check → audify TTS) end-to-end in cwd. Does NOT upload anywhere. Use `/podcastify-and-share` if you want it on Drive, or `/download-podcastify-and-share` if you don't have the PDF yet. Use when the user says "podcastify this paper", "make a podcast from <pdf>", "audio version of this PDF", or similar.
---

# podcastify — Paper PDF → Delightful Narrative Podcast

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path. Paths with `/../` point at sibling skills, so install the whole Claude Code LM set together.

One command that turns a research paper into a 16–17 minute single-host podcast in `podcast.mp3` in the current working directory. The pipeline behind it was iterated through v1–v4 on Bouman et al.'s Visual Vibration Tomography and then validated across 5 more papers (Mishra, Tao, Nakamura-Uhlmann, Karniadakis, LeCun) in a single parallel run. This skill packages that proven pattern.

## Arguments

```
/podcastify <pdf-path> [optional context about the paper]
```

Required: a path to a local PDF.
Optional: anything else after the path is free-form context the agent uses for pedagogical framing (e.g., "this is the seminal PINN paper", or "I know this paper well already, so feel free to lean into the math").

Examples:
- `/podcastify papers/10.1109_cvpr52688.2022.01575.pdf`
- `/podcastify ~/papers/lecun_2022.pdf this is Yann LeCun's path-to-AGI essay`
- `/podcastify ./mishra.pdf` (let the agent figure out context from the paper itself)

## What the parent Claude does

1. Resolve the PDF path (absolute it via `realpath` if relative).
2. Verify the PDF exists (`test -f`), is a real PDF (`file` reports "PDF document"), and is non-trivial size (> 50 KB).
3. Spawn ONE background agent (`run_in_background: true`) with the prompt below. The agent is autonomous — do NOT ask the user mid-run.
4. While the agent works (~15–20 min), stay free on the main session. Relay milestone pings.
5. When the agent reports completion, confirm `podcast.mp3` exists in cwd and report path + duration to the user.

## The agent prompt (template — fill in {{PDF_PATH}}, {{CONTEXT}}, {{CWD}})

> You are an autonomous background agent. Your job is to turn one research paper PDF into a delightful single-host narrative podcast (podcast.mp3), end-to-end, in {{CWD}}. Do NOT ask questions. Make judgment calls. Document them in your final summary.
>
> **Inputs:**
> - Paper PDF: {{PDF_PATH}}
> - Working directory: {{CWD}} (all output paths are relative to this)
> - User context: {{CONTEXT}} (use for pedagogical framing if non-empty)
>
> **Reference materials (read these FIRST for tone + format):**
> - `${CLAUDE_SKILL_DIR}/references/narrative_example.md` — the v4 Bouman VVT worked example (your output should be tonally similar)
> - `${CLAUDE_SKILL_DIR}/references/hallucination_audit_example.md` — the audit format your Phase 4 must produce
> - `${CLAUDE_SKILL_DIR}/references/journal_example.md` — the journal YAML format your Phase 4 must produce
>
> If those files are missing, proceed using the inline delight brief below.
>
> **THE DELIGHT BRIEF (load-bearing — apply to all prose-generating phases):**
>
> 1. TARGET LENGTH: 13,000–15,000 chars in final narrative → ~16–17 min audio at nova @ speed 0.85. Not 20 min.
> 2. NO direct paper quotes. Every claim must be CONVERSATIONALLY PARAPHRASED. Quotes break audio flow.
> 3. NO academic register. Don't say "the authors", "this paper", "the work shows". Talk like a friend explaining a cool study at a coffee shop.
> 4. NO math notation. If you can't say it conversationally, don't say it. "K times u equals omega-squared M u" is banned.
> 5. Second-person address frequently: "you tap the cube", "imagine you...", "your phone".
> 6. Concrete sensory hooks. Anchor abstract concepts in tactile imagery (Jello cube + clay defect, iron poker in coals, drum head wobbling).
> 7. Vary sentence length aggressively. Short. Then medium. Then a longer one that builds. Then short again.
> 8. Specific surprise-callouts: "wait, here's the part that breaks your brain..."
> 9. NO section headers in the narrative file. Verbal transitions only.
> 10. Technical accuracy is guaranteed by the find-evidence-in-paper journal, NOT by the prose.
> 11. JARGON DISCIPLINE: any technical term (Fourier transform, operator, regularization, neural network, optimization, simulation, algorithm) must be INTRODUCED-with-analogy on first use the way "mode" is introduced with guitar/wineglass/drum, or DROPPED entirely. Cold drops are forbidden. Specific bans from v4: drop the words "algorithm" and "optimizer" entirely; paraphrase "Fourier transform" rather than naming it; introduce "simulation" on first use as "a computer rehearsal of the physics where we already know the right answer."
>
> **EXECUTION (Phases 1–5):**
>
> Phase 1: Use `pdftotext` on the PDF to discover section structure (Intro, Methods, Results, etc.). Write `sections.json` in cwd listing sections with page ranges. Then write `section_explanations/<NN>_<slug>.md` per section — each one applies the delight brief.
>
> Phase 2: Synthesize per-section files into `draft_story.md` — connected story, not concatenation.
>
> Phase 3: Read the paper directly. Identify the ONE load-bearing message. Write `narrative_refined.md` with a strong hook + the arc (background / what / how / proof / limitations / where it leaves us). Apply the delight brief AGGRESSIVELY. Target 13–15k chars.
>
> Phase 4: Hallucination check.
>   a) Extract per-page raw text:
>      ```bash
>      PDF={{PDF_PATH}}
>      STEM=$(basename "$PDF" .pdf)
>      mkdir -p reconstruction/"$STEM"
>      for p in $(seq 1 $(pdfinfo "$PDF" | awk '/^Pages:/{print $2}')); do
>        python3 "${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/extract_pdf_text.py" "$PDF" --page $p --out reconstruction/"$STEM"/"${STEM}_page${p}_raw.txt"
>      done
>      ```
>   b) For each substantive claim in narrative_refined.md, grep across `reconstruction/$STEM/*_raw.txt` to find the verbatim supporting excerpt.
>   c) Append journal entries via:
>      ```bash
>      python3 "${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/append_journal_entry.py" "reconstruction/$STEM/find-evidence-in-paper_$STEM.md" /tmp/entry.yaml --paper "$STEM" --skill find-evidence-in-paper
>      ```
>      Use the YAML format from the reference journal at `${CLAUDE_SKILL_DIR}/references/journal_example.md`.
>   d) For any CONTRADICTED or SILENT claim, correct the narrative using the verbatim excerpt.
>   e) Write `narrative_final.md` (corrected) and `hallucination_audit.md` (the audit log citing journal entries).
>   f) Target 15–25 journal entries focused on substantive load-bearing claims (verbatim citations, numerical claims, named methods/people/places).
>
> Phase 5: Audify.
>   ```bash
>   python3 "${CLAUDE_SKILL_DIR}/../audify/scripts/audify.py" narrative_final.md -o podcast.mp3 --voice nova --speed 0.85
>   ```
>
> **DO NOT do Phase 6 (upload).** This is the podcastify variant; mp3 stays local. If the user wants Drive sharing, they will use `/podcastify-and-share` instead.
>
> **When done:** SendMessage your team lead a final summary with: artifact paths, podcast.mp3 duration (via `ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 podcast.mp3`), journal entry count, correction count, and any judgment calls made. Then go idle.
>
> **Estimated wall-clock:** 15–20 min depending on paper length. Long papers (LeCun-style 62-page essays) need aggressive compression in Phase 3 — the spec is 13–15k chars regardless of source length.

## Files produced (in cwd)

```
sections.json                              Phase 1 section map
section_explanations/<NN>_<slug>.md        Phase 1 per-section explanations
draft_story.md                             Phase 2 synthesizer output
narrative_refined.md                       Phase 3 hook + arc
reconstruction/<stem>/<stem>_pageN_raw.txt Phase 4 per-page text extracts
reconstruction/<stem>/find-evidence-in-paper_<stem>.md  Phase 4 journal (load-bearing)
narrative_final.md                         Phase 4 corrected narrative
hallucination_audit.md                     Phase 4 audit log
podcast.mp3                                Phase 5 final audio
```

## Error handling

- **PDF doesn't exist / isn't a PDF** → fail before spawning the agent; report the error.
- **Agent reports phase failure** → relay the failure message to the user; do not auto-retry (Phases 3 and 4 are sensitive enough that silent retries can produce stale state).
- **audify fails** (e.g., missing OPENAI_API_KEY) → mp3 won't exist; report the error + suggest checking the env var.
- **find-evidence-in-paper helper missing** → flag as a skill-installation issue.

## Design notes

This skill is intentionally NOT a wrapper around audify. The narrative-generation pipeline is the substantive work; audify is the last 90 seconds of it. The journal-grounded hallucination prevention is what differentiates this from "throw the paper at GPT and ask for a podcast script."

The skill spawns ONE background agent rather than running inline because the agent needs ~15–20 minutes to complete and the parent Claude should stay responsive during that time. This is the "background agent absorbs the wait" architecture from the original problem_statement.md.

For multi-paper batches, run /podcastify once per paper in a wrapping orchestrator that dispatches in parallel (the [nblm-podcast-api repository](https://github.com/VivekKarmarkar/nblm-podcast-api) has worked examples in `runs/`).
