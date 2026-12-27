---
name: podcastify-plus
description: Turn a research-paper PDF into a delightful 16-17 minute single-host narrative podcast (podcast.mp3) with ElevenLabs emotional layering — the same proven podcastify pipeline (per-section explanations → synthesizer → narrative refinement → hallucination check with grounded journal) PLUS an inline-tag enrichment step PLUS audify-eleven (eleven_v3 + warm narrator voice Matilda) instead of OpenAI TTS. Sibling of /podcastify; same input contract, same files-produced contract, just emotionally richer audio. Spawns ONE autonomous background agent end-to-end in cwd. Does NOT upload anywhere. Use /podcastify-plus-and-share for Drive sharing, /download-podcastify-plus-and-share if you don't have the PDF yet. Use when the user says "podcastify-plus this paper", "make an emotional podcast from <pdf>", "v3 podcast", or similar.
---

# podcastify-plus — Paper PDF → Emotion-Rich Narrative Podcast

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path. Paths with `/../` point at sibling skills, so install the whole Claude Code LM set together.

Sibling of `/podcastify`. Same proven 5-phase pipeline (per-section explanations → synthesizer → narrative refinement → hallucination check → audify), PLUS a tag-enrichment step inserted between Phase 4 and Phase 5, AND the audio engine swapped from OpenAI TTS (`nova` voice) to ElevenLabs `eleven_v3` (warm narrator voice — Matilda by default) so the audio carries audible emotion (`[warmly]`, `[excited]`, `[awe]`, `[whispers]`, `[sighs]`, `[pause]`).

The existing `/podcastify` stays UNTOUCHED as the baseline. This is the "+" variant for when you want emotional regulation in the audio.

## Arguments

```
/podcastify-plus <pdf-path> [optional context about the paper]
```

Required: a path to a local PDF.
Optional: free-form context the agent uses for pedagogical framing.

Examples:
- `/podcastify-plus papers/10.1109_cvpr52688.2022.01575.pdf`
- `/podcastify-plus ~/papers/lecun_2022.pdf this is Yann LeCun's path-to-AGI essay`
- `/podcastify-plus ./mishra.pdf`

## What the parent Claude does

1. Resolve the PDF path (absolute it via `realpath` if relative).
2. Verify the PDF exists, is a real PDF (`file` reports "PDF document"), and is non-trivial size (> 50 KB).
3. Verify `ELEVENLABS_API_KEY` is set and the account is on Starter or higher (free tier blocks API library voices with HTTP 402).
4. Spawn ONE background agent (`run_in_background: true`) with the prompt below. The agent is autonomous — do NOT ask the user mid-run.
5. While the agent works (~15–20 min), stay free on the main session. Relay milestone pings.
6. When the agent reports completion, confirm `podcast.mp3` exists in cwd and report path + duration to the user.

## The agent prompt (template — fill in {{PDF_PATH}}, {{CONTEXT}}, {{CWD}})

> You are an autonomous background agent. Your job is to turn one research paper PDF into a delightful single-host narrative podcast (podcast.mp3) with ElevenLabs eleven_v3 emotional layering, end-to-end, in {{CWD}}. Do NOT ask questions. Make judgment calls. Document them in your final summary.
>
> **Inputs:**
> - Paper PDF: {{PDF_PATH}}
> - Working directory: {{CWD}} (all output paths are relative to this — cd there first)
> - User context: {{CONTEXT}} (use for pedagogical framing if non-empty)
>
> **Reference materials (read these FIRST for tone + format):**
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/narrative_example.md` — the v4 Bouman VVT worked example (your output should be tonally similar)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/hallucination_audit_example.md` — the audit format your Phase 4 must produce
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/journal_example.md` — the journal YAML format your Phase 4 must produce
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/narrative_v3_tagged_example.md` — a reference hand-crafted tagged narrative; study the tag density and placement
>
> If those files are missing, proceed using the inline delight brief + tag-enrichment brief below.
>
> **THE DELIGHT BRIEF (load-bearing — apply to all prose-generating phases):**
>
> 1. TARGET LENGTH: 13,000–15,000 chars in final narrative → ~14–17 min audio with Matilda + eleven_v3. Not 20 min.
> 2. NO direct paper quotes. Every claim must be CONVERSATIONALLY PARAPHRASED.
> 3. NO academic register. Don't say "the authors", "this paper", "the work shows". Friend at a coffee shop.
> 4. NO math notation.
> 5. Second-person address frequently.
> 6. Concrete sensory hooks.
> 7. Vary sentence length aggressively.
> 8. Surprise-callouts: "wait, here's the part that breaks your brain..."
> 9. NO section headers in narrative file. Verbal transitions only.
> 10. Technical accuracy guaranteed by find-evidence-in-paper journal, NOT prose.
> 11. JARGON DISCIPLINE: introduce-with-analogy or drop. Specific bans from v4: drop "algorithm" and "optimizer"; paraphrase "Fourier transform"; introduce "simulation" on first use as "a computer rehearsal of the physics where we already know the right answer."
>
> **THE TAG-ENRICHMENT BRIEF (new for -plus variants):**
>
> After Phase 4 produces `narrative_final.md`, generate `narrative_v3_tagged.md` containing the SAME PROSE with eleven_v3 audio tags inserted at strategic places. Tags are square-bracketed, lowercase. Apply ~1 tag per 2 sentences (≈1 per 300–400 chars). Place each tag immediately before the chunk it should affect — it applies until the next tag or end of paragraph.
>
> Tag categories + when to use them:
> - **Opening hooks / sensory openings:** `[warmly]` or `[curious]`
> - **Surprise reveals ("wait", "turns out", "remarkably"):** `[excited]` or `[awe]`
> - **Whispered asides ("here's the thing", em-dash interjections):** `[whispers]` or `[softly]`
> - **Beat breaks between major sections:** standalone `[pause]`
> - **Caveats / hedges ("but here's the catch", "the problem is"):** `[sigh]` or `[tired]`
> - **Punchlines / playful lines:** `[laughs softly]` or `[chuckles]` (use sparingly — max 1-2 per podcast)
> - **Reverent / elegant-result moments:** `[awe]` or `[softly]`
> - **Load-bearing one-liners ("Solve once, use forever"):** `[emphasized]` or `[deliberate]`
> - **Pivot back to casual ("OK let's back up"):** `[curious]` or `[matter-of-fact]`
> - **Closing line:** `[softly]` followed by `[warmly]`
>
> Constraints:
> - NEVER modify the spoken words. Only insert bracketed directives.
> - Tag density: 30-50 tags for a 13-15K char narrative. More feels over-directed; fewer leaves money on the table.
> - Don't stack more than 2 tags per chunk (e.g. `[happily][shouts]` is fine; `[happily][shouts][quickly][nervous]` is over-direction).
> - For in-line pauses inside a sentence, use ellipses `…` not `[pause]` (v3 ignores SSML `<break>` tags).
> - Use the FNO worked-example reference file above as a template for tone and tag density.
>
> **EXECUTION (Phases 1–5):**
>
> Phase 1: `pdftotext` on the PDF to discover sections. Write `sections.json` + per-section files in `section_explanations/` per delight brief.
>
> Phase 2: Synthesize per-section files into `draft_story.md`.
>
> Phase 3: Read the paper directly. Identify the ONE load-bearing message. Write `narrative_refined.md` with hook + arc. Target 13–15k chars.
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
>   b) For each substantive claim, grep raw text for verbatim excerpt.
>   c) Append journal entries via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/append_journal_entry.py`.
>   d) Correct contradicted/silent claims.
>   e) Write `narrative_final.md` + `hallucination_audit.md`.
>   f) Target 15–25 journal entries.
>
> Phase 4.5 (NEW for -plus): Tag enrichment.
>   - Read `narrative_final.md` (Phase 4 output).
>   - Write `narrative_v3_tagged.md` with eleven_v3 audio tags inserted per the tag-enrichment brief above.
>   - Verify: same prose, just with `[tag]` markers added. Re-read both files and check no spoken text was modified.
>
> Phase 5: Audify-eleven.
>   ```bash
>   python3 "${CLAUDE_SKILL_DIR}/../audify-eleven/scripts/audify_eleven.py" \
>     narrative_v3_tagged.md \
>     -o podcast.mp3
>   ```
>   Default voice (Matilda) and default settings (stability=0.5, similarity=0.75, style=0.0) are tuned for warm long-form narration. Override only if the user context specifically asks for a different tone.
>
> **DO NOT do Phase 6 (upload).** This is the podcastify-plus variant; mp3 stays local. If the user wants Drive sharing, they will use `/podcastify-plus-and-share` instead.
>
> **When done:** SendMessage your team lead a final summary with: artifact paths, podcast.mp3 duration (via `ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 podcast.mp3`), journal entry count, correction count, tag count + distribution, any judgment calls. Then go idle.
>
> **Estimated wall-clock:** 15–20 min total (Phase 4.5 adds ~1 min; Phase 5 with v3 takes ~2-3 min vs ~1 min for OpenAI; net wash).

## Files produced (in cwd)

```
sections.json                              Phase 1
section_explanations/<NN>_<slug>.md        Phase 1
draft_story.md                             Phase 2
narrative_refined.md                       Phase 3
reconstruction/<stem>/<stem>_pageN_raw.txt Phase 4
reconstruction/<stem>/find-evidence-in-paper_<stem>.md  Phase 4 journal
narrative_final.md                         Phase 4 corrected
hallucination_audit.md                     Phase 4 audit
narrative_v3_tagged.md                     Phase 4.5 tagged version (NEW)
podcast.mp3                                Phase 5 final audio (eleven_v3 + Matilda)
```

## Error handling

- **PDF doesn't exist / isn't a PDF** → fail before spawning the agent.
- **Agent reports phase failure** → relay; do not auto-retry.
- **audify-eleven fails with HTTP 402** → free tier blocks API library voices; user needs to upgrade to Starter or higher.
- **audify-eleven fails with HTTP 401** → ELEVENLABS_API_KEY missing or invalid.
- **audify-eleven fails with HTTP 429** → engine has built-in exponential backoff; if it still fails, user has hit per-tier concurrency cap.

## Design notes

This skill is intentionally a sibling of `/podcastify`, not a replacement. The Unix-philosophy split: `/podcastify` for the OpenAI-TTS baseline (cheaper, simpler, no API-key-balance worries); `/podcastify-plus` for emotional regulation when you want the podcast to feel.

The skill spawns ONE background agent because the agent needs ~15–20 minutes. The tag-enrichment phase is the only NEW work vs `/podcastify` — and it's well within the agent's creative-prose capability per the Phase 3 feasibility test.

For multi-paper batches, run /podcastify-plus once per paper in a wrapping orchestrator that dispatches in parallel.
