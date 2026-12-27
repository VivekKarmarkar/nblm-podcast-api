---
name: download-podcastify-and-share
description: From a paper reference (DOI, title, URL, arXiv ID, or vague description) — download the PDF, turn it into a delightful 16-17 minute single-host narrative podcast with grounded hallucination audit, AND upload it to Google Drive shared with a recipient. The full chain. Orchestrator does the download synchronously (Playwright fallback works more reliably in orchestrator context); a background agent does the podcastification+share. Composes /paper-download-hack + /podcastify-and-share. Takes a recipient email argument. Use when the user says "make me a podcast on the Bouman VSWE paper", "podcast from this DOI and share it", "grab and podcastify <paper-ref>", or any combination of paper-reference + podcast + share-with-email.
---

# download-podcastify-and-share — Paper Reference → PDF → Podcast → Drive Share

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path. Paths with `/../` point at sibling skills, so install the whole Claude Code LM set together.

The full chain. You don't need the PDF on disk; you just need a reference to the paper (DOI, title, URL, arXiv ID, or fuzzy description). This skill grabs the PDF, generates the podcast, and ships it to Drive shared with a recipient.

It composes:
1. `/paper-download-hack` — orchestrator runs this synchronously to land the PDF on disk
2. `/podcastify-and-share` — background agent takes over from there and does everything else

The split is deliberate: paper-download-hack uses a cascade ending in Playwright navigation, and the orchestrator's tool context handles those interactive paths more reliably than a background agent's does. Once the PDF is on disk, the rest is pure file + API work — perfectly suited for a background agent.

## Arguments

```
/download-podcastify-and-share <paper-reference> [email]
```

- Required: a paper reference. Can be:
  - A DOI: `10.1109/cvpr52688.2022.01575`
  - A URL: `https://arxiv.org/abs/2301.11167`
  - A title + author: `Bouman's Visual Surface Wave Elastography paper`
  - An arXiv ID: `arxiv 2603.26524`
  - A vague description: `the Karniadakis PINN paper`
- Optional: recipient email. If absent, uses the `PODCAST_SHARE_EMAIL` environment variable; if that is unset too, ask once before starting.

Both positional `<email>` and named `--email=<addr>` forms supported. Multiple recipients: comma-separated.

Examples:
- `/download-podcastify-and-share Bouman Visual Surface Wave Elastography`
- `/download-podcastify-and-share 10.1109/cvpr52688.2022.01575`
- `/download-podcastify-and-share arxiv 2301.11167 advisor@uni.edu`
- `/download-podcastify-and-share https://arxiv.org/abs/2603.26524 --email=alice@x.com,bob@y.com`

## What the parent Claude does

This skill has TWO sequential phases: a SYNCHRONOUS download (orchestrator-owned) and an ASYNCHRONOUS podcast-and-share (agent-owned).

### Phase 1 — Synchronous download (orchestrator)

1. Parse the paper reference and the optional email from the user message.
2. If no email was given, use `PODCAST_SHARE_EMAIL`; if that is unset, ask the user once, before starting.
3. Decide the output directory for the PDF — default: `papers/` subdirectory of cwd (created if missing).
4. Invoke `/paper-download-hack` with the paper reference + `--folder papers`. This is a synchronous skill invocation; the orchestrator does the work in-session. Cascade through curl → Unpaywall → Playwright as designed.
5. Once the PDF lands, verify (file is "PDF document", size > 50 KB).
6. Capture the resolved PDF path.

### Phase 2 — Asynchronous podcast-and-share (background agent)

7. Spawn ONE background agent (`run_in_background: true`) with the prompt below. The agent does the full `/podcastify-and-share` pipeline: Phases 1–5 (podcastify) plus Phase 6 (upload + share to {{EMAIL}}).
8. Stay free on the main session while the agent works (~15–20 min).
9. Relay milestone pings.
10. When the agent reports completion with a Drive link, confirm and pass it through.

## The agent prompt (template — fill in {{PDF_PATH}}, {{CONTEXT}}, {{CWD}}, {{EMAIL}})

> You are an autonomous background agent. The PDF has been downloaded for you — your job is to do everything else: podcastification (Phases 1–5) + upload+share (Phase 6) in {{CWD}}, end to end.
>
> **Inputs:**
> - Paper PDF: {{PDF_PATH}} (already downloaded by the orchestrator)
> - Working directory: {{CWD}}
> - User context: {{CONTEXT}} (use for pedagogical framing if non-empty)
> - Share with: {{EMAIL}} (one or more comma-separated addresses)
>
> **Reference materials (read these FIRST for tone + format):**
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/narrative_example.md` (v4 worked example — tonal reference)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/hallucination_audit_example.md` (audit format)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/journal_example.md` (journal YAML format)
>
> If those files are missing, proceed using the inline brief below.
>
> **THE DELIGHT BRIEF:**
>
> 1. TARGET LENGTH: 13,000–15,000 chars in final narrative → ~16–17 min audio at nova @ speed 0.85.
> 2. NO direct paper quotes. Conversational paraphrase only.
> 3. NO academic register. Don't say "the authors", "this paper". Friend at a coffee shop.
> 4. NO math notation.
> 5. Second-person address frequently.
> 6. Concrete sensory hooks.
> 7. Vary sentence length aggressively.
> 8. Surprise-callouts: "wait, here's the part that breaks your brain..."
> 9. NO section headers in narrative file. Verbal transitions only.
> 10. Technical accuracy guaranteed by the find-evidence-in-paper journal, NOT by the prose.
> 11. JARGON DISCIPLINE: introduce-with-analogy or drop. Specific bans: drop "algorithm" and "optimizer"; paraphrase "Fourier transform"; introduce "simulation" on first use as "a computer rehearsal of the physics where we already know the right answer."
>
> **EXECUTION (Phases 1–6, you do all of them):**
>
> Phase 1: Section discovery + per-section explanations inline (use `pdftotext`). Write `sections.json` + `section_explanations/<NN>_<slug>.md` per delight brief.
>
> Phase 2: `draft_story.md`.
>
> Phase 3: `narrative_refined.md` (target 13–15k chars).
>
> Phase 4: Hallucination check.
>   - Extract per-page raw text to `reconstruction/<stem>/` via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/extract_pdf_text.py`.
>   - Find verbatim grounding for each claim via grep.
>   - Append journal entries via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/append_journal_entry.py`.
>   - Correct contradicted/silent claims.
>   - Write `narrative_final.md` + `hallucination_audit.md`.
>   - Target 15–25 entries.
>
> Phase 5: Audify.
>   ```bash
>   python3 "${CLAUDE_SKILL_DIR}/../audify/scripts/audify.py" narrative_final.md -o podcast.mp3 --voice nova --speed 0.85
>   ```
>
> Phase 6: Upload + share (YOUR step, information-expert principle).
>   ```bash
>   DRIVE_NAME="<paper-derived slug>_podcast.mp3"
>   gws drive files create --json "{\"name\": \"$DRIVE_NAME\"}" --upload podcast.mp3
>   # Capture FILE_ID from response.
>   for EMAIL in <split {{EMAIL}} on commas>; do
>     gws drive permissions create --params "{\"fileId\": \"$FILE_ID\"}" --json "{\"role\": \"reader\", \"type\": \"user\", \"emailAddress\": \"$EMAIL\"}"
>   done
>   gws drive files get --params "{\"fileId\": \"$FILE_ID\", \"fields\": \"webViewLink, name, size\"}"
>   ```
>
> **When done:** SendMessage your team lead a final summary with: artifact paths, podcast.mp3 duration, Drive file ID + webViewLink, recipient confirmation, journal entry count, correction count, judgment calls. Then go idle.
>
> **Estimated wall-clock:** 15–20 min total.

## Files produced (in cwd) + Drive

- `papers/<paper-stem>.pdf` (from Phase 1 download)
- All `/podcastify-and-share` outputs (section_explanations/, draft_story.md, narrative_refined.md, narrative_final.md, hallucination_audit.md, reconstruction/<stem>/, podcast.mp3)
- The Drive file (shared with the recipient)

## Error handling

- **Paper download fails** (e.g., paper-download-hack can't retrieve) → no PDF, can't proceed. Surface the download-hack failure verbatim; don't spawn the agent. The user can either retry with a more precise reference or manually find the PDF + use `/podcastify-and-share`.
- **Podcastification fails inside the agent** → relay the failure; don't auto-retry.
- **Upload fails** → mp3 exists locally; report that path + the Drive error for retry via `/upload-and-share`.

## Why split the download from the rest

Background agents have proven adequate at HTTP/curl + scripted Playwright, but the paper-download-hack cascade has multiple branches (Unpaywall, publisher page via Playwright) that work more reliably when the orchestrator owns the browser context. By doing the download synchronously up front, we get the most reliable retrieval path; once the PDF is on disk, the background-agent autonomy resumes for the heavier 15–20 min podcastification + share work.

The trade-off: the user does see a brief synchronous pause (the download — typically 30–60 sec) before the orchestrator becomes free again. For a 15–20 min total run that's a small price for download reliability.

## Default recipient

Set `PODCAST_SHARE_EMAIL` to your own address and the email argument becomes optional.

## Design notes

This is the most user-friendly skill of the trio — the user can just say "make me a podcast on the Bouman elastography paper" with a fuzzy reference and the full pipeline delivers a mp3 to their inbox 15–20 min later, with the orchestrator free in between.

For the case where you already have the PDF, skip the download step with `/podcastify-and-share`. For the case where you want local-only output, use `/podcastify`.
