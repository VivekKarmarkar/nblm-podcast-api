---
name: podcastify-modified-and-share
description: Take a pre-written narrative markdown + source PDF, run hallucination check, tag enrichment, ElevenLabs audio, then upload to Drive and share. Starts where podcastify-plus leaves off at Phase 4. Use when you already have a crafted narrative and want to turn it into a verified, emotionally-rich podcast and share it.
---

# podcastify-modified-and-share — Narrative MD → Verified Podcast → Shared

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path. Paths with `/../` point at sibling skills, so install the whole Claude Code LM set together.

A lean variant of `/podcastify-plus-and-share`. Instead of generating the narrative from
a PDF (Phases 1–3), this skill takes a **pre-written narrative markdown file** and a
**source PDF** for verification, then runs Phases 4–6:

- Phase 4: Hallucination check (narrative claims vs source PDF)
- Phase 4.5: Tag enrichment (eleven_v3 emotion tags)
- Phase 5: Audify with ElevenLabs Matilda
- Phase 6: Upload to Google Drive and share

Use this when you've hand-crafted or collaboratively written the narrative and want to
verify it against the source, turn it into emotional audio, and share it — without
re-running the full podcastify pipeline.

## Arguments

```
/podcastify-modified-and-share <narrative.md> <source.pdf> [email]
```

**Required:**
- `<narrative.md>` — path to the pre-written narrative markdown file
- `<source.pdf>` — path to the source paper PDF (used for hallucination checking)

**Optional:**
- `[email]` — recipient email for Drive sharing. If absent, uses the `PODCAST_SHARE_EMAIL` environment variable; if that is unset too, ask once before starting.

Examples:
- `/podcastify-modified-and-share narrative_draft.md paper.pdf`
- `/podcastify-modified-and-share story.md paper.pdf collaborator@example.com`

## What the parent Claude does

1. Resolve both paths (absolute via `realpath`).
2. Verify the markdown file exists and is non-empty.
3. Verify the PDF exists and is a real PDF (> 50 KB).
4. Verify `ELEVENLABS_API_KEY` is set, and resolve the recipient email as above.
5. Spawn ONE background agent with the prompt below. The agent is autonomous.
6. When the agent reports completion, confirm `podcast.mp3` exists and report to the user.

## The agent prompt (template — fill in {{NARRATIVE_MD}}, {{SOURCE_PDF}}, {{EMAIL}}, {{CWD}})

> You are an autonomous background agent. Your job is to take a pre-written narrative,
> verify it against a source PDF, add emotional audio tags, generate a podcast with
> ElevenLabs, upload it to Google Drive, and share it. Do NOT ask questions. Make
> judgment calls. Document them in your final summary.
>
> **Inputs:**
> - Narrative markdown: {{NARRATIVE_MD}}
> - Source PDF: {{SOURCE_PDF}}
> - Working directory: {{CWD}} (cd here first)
> - Share email: {{EMAIL}}
>
> **EXECUTION (Phases 4–6):**
>
> **Phase 4: Hallucination check.**
>   a) Extract per-page raw text from the source PDF:
>      ```bash
>      PDF="{{SOURCE_PDF}}"
>      STEM=$(basename "$PDF" .pdf)
>      mkdir -p reconstruction/"$STEM"
>      PAGES=$(pdfinfo "$PDF" | awk '/^Pages:/{print $2}')
>      for p in $(seq 1 $PAGES); do
>        python3 "${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/extract_pdf_text.py" "$PDF" --page $p --out reconstruction/"$STEM"/"${STEM}_page${p}_raw.txt"
>      done
>      ```
>   b) Read the narrative markdown. For each substantive claim, grep raw text for
>      a verbatim supporting excerpt.
>   c) Append journal entries via
>      `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/append_journal_entry.py`.
>   d) If any claim is contradicted by the source or has no support, correct it.
>   e) Write `narrative_final.md` (corrected narrative) + `hallucination_audit.md`.
>   f) Target 15–25 journal entries.
>
> **Phase 4.5: Tag enrichment.**
>   Read `narrative_final.md`. Write `narrative_v3_tagged.md` with eleven_v3 audio
>   tags inserted. Tags are square-bracketed, lowercase. ~1 tag per 300–400 chars.
>
>   Tag categories:
>   - Opening hooks: `[warmly]` or `[curious]`
>   - Surprise reveals: `[excited]` or `[awe]`
>   - Whispered asides: `[whispers]` or `[softly]`
>   - Section breaks: `[pause]`
>   - Caveats: `[sigh]` or `[tired]`
>   - Punchlines: `[laughs softly]` (max 1–2 per podcast)
>   - Reverent moments: `[awe]` or `[softly]`
>   - Load-bearing lines: `[emphasized]` or `[deliberate]`
>   - Pivots: `[curious]` or `[matter-of-fact]`
>   - Closing: `[softly]` then `[warmly]`
>
>   Constraints: NEVER modify spoken words. Only insert tags. 30–50 tags total.
>   Don't stack more than 2 tags per chunk.
>
> **Phase 5: Audify.**
>   ```bash
>   python3 "${CLAUDE_SKILL_DIR}/../audify-eleven/scripts/audify_eleven.py" \
>     narrative_v3_tagged.md \
>     -o podcast.mp3
>   ```
>
> **Phase 6: Upload and share.**
>   Use the `/upload-and-share` skill to upload `podcast.mp3` to Google Drive and
>   share it with {{EMAIL}}.
>
> **When done:** SendMessage your team lead a final summary with: artifact paths,
> podcast.mp3 duration, journal entry count, correction count, tag count, share
> status. Then go idle.

## Files produced (in cwd)

```
reconstruction/<stem>/<stem>_pageN_raw.txt   Phase 4 raw text
reconstruction/<stem>/find-evidence-in-paper_<stem>.md  Phase 4 journal
narrative_final.md                           Phase 4 corrected narrative
hallucination_audit.md                       Phase 4 audit
narrative_v3_tagged.md                       Phase 4.5 tagged version
podcast.mp3                                  Phase 5 final audio
```

## Error handling

- **Narrative file missing or empty** → fail before spawning.
- **PDF missing or not a PDF** → fail before spawning.
- **ELEVENLABS_API_KEY missing** → fail before spawning.
- **Hallucination check finds major issues** → agent corrects and documents in audit.
- **audify-eleven HTTP 402** → free tier; user needs Starter or higher.
- **Upload/share fails** → agent reports failure; podcast.mp3 still exists locally.
