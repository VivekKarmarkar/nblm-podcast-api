---
name: podcastify-and-share
description: Turn a research-paper PDF into a delightful 16-17 minute single-host narrative podcast AND upload it to Google Drive shared with a recipient — all in one step, done by an autonomous background agent (information-expert principle — the agent that owns the mp3 also owns the share). Composes /podcastify + /upload-and-share into one autonomous run. Takes a recipient email argument. Use when the user says "podcastify and share this paper", "make a podcast from <pdf> and share it with X", or any combination of podcastify + share-with-email.
---

# podcastify-and-share — Paper PDF → Podcast → Drive Share

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path. Paths with `/../` point at sibling skills, so install the whole Claude Code LM set together.

One command that chains the full podcastify pipeline (PDF → 16–17 min single-host mp3 with grounded hallucination audit) with upload-and-share (mp3 → Drive → shared with recipient). The background agent does BOTH steps, so the orchestrator stays free and there's no main-session hop between podcast generation and delivery.

This is the application of the **information-expert principle** from the project's earlier architectural rounds: the entity that holds the artifact (the agent, which just produced the mp3) is the right one to ship it onward. No orchestrator middleman.

## Arguments

```
/podcastify-and-share <pdf-path> [email]
```

- Required: a path to a local PDF.
- Optional: recipient email. If absent, uses the `PODCAST_SHARE_EMAIL` environment variable; if that is unset too, ask once before starting.

Both positional `<email>` and named `--email=<addr>` forms are supported. Multiple recipients: comma-separated in either form.

Examples:
- `/podcastify-and-share papers/bouman_vswe.pdf`  (uses `PODCAST_SHARE_EMAIL`)
- `/podcastify-and-share papers/bouman_vswe.pdf alice@example.com`
- `/podcastify-and-share ./mishra.pdf --email=advisor@uni.edu,reviewer@journal.org`
- `/podcastify-and-share ~/Downloads/lecun.pdf adi@x.com, bob@y.com` (whitespace tolerant)

## What the parent Claude does

1. Resolve the PDF path (absolute it via `realpath` if relative).
2. Verify PDF exists, is a real PDF (`file` check), non-trivial size (> 50 KB).
3. Parse recipient email(s). If absent, use `PODCAST_SHARE_EMAIL`; if that is unset, ask the user once, before spawning the agent.
4. Spawn ONE background agent (`run_in_background: true`) with the prompt below. The agent is autonomous; do NOT ask the user mid-run.
5. Stay free on the main session while the agent works (~15–20 min). Relay milestone pings.
6. When the agent reports completion with a Drive link, confirm to the user and pass the link through.

## The agent prompt (template — fill in {{PDF_PATH}}, {{CONTEXT}}, {{CWD}}, {{EMAIL}})

> You are an autonomous background agent. Your job is to turn one research paper PDF into a delightful single-host narrative podcast, upload it to Google Drive, and share it with {{EMAIL}} — end to end, in {{CWD}}. You do BOTH the podcastification AND the upload+share (information-expert principle). Do NOT ask questions; make judgment calls and document them.
>
> **Inputs:**
> - Paper PDF: {{PDF_PATH}}
> - Working directory: {{CWD}}
> - User context: {{CONTEXT}} (use for pedagogical framing if non-empty)
> - Share with: {{EMAIL}} (one or more comma-separated addresses)
>
> **Reference materials (read these FIRST for tone + format):**
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/narrative_example.md` (the v4 worked example — tonal reference)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/hallucination_audit_example.md` (audit format)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/journal_example.md` (journal YAML format)
>
> If those files are missing, proceed using the inline brief below.
>
> **THE DELIGHT BRIEF (load-bearing — apply to all prose-generating phases):**
>
> 1. TARGET LENGTH: 13,000–15,000 chars in final narrative → ~16–17 min audio at nova @ speed 0.85. Not 20 min.
> 2. NO direct paper quotes. Conversational paraphrase only.
> 3. NO academic register. Don't say "the authors", "this paper", "the work shows". Talk like a friend at a coffee shop.
> 4. NO math notation. If you can't say it conversationally, don't say it.
> 5. Second-person address frequently.
> 6. Concrete sensory hooks. Anchor abstract concepts in tactile imagery.
> 7. Vary sentence length aggressively.
> 8. Specific surprise-callouts: "wait, here's the part that breaks your brain..."
> 9. NO section headers in narrative file. Verbal transitions only.
> 10. Technical accuracy is guaranteed by the find-evidence-in-paper journal, NOT by the prose.
> 11. JARGON DISCIPLINE: introduce any technical term with analogy (the way "mode" gets guitar/wineglass/drum) or drop the term entirely. Specific bans from v4: drop "algorithm" and "optimizer"; paraphrase "Fourier transform"; introduce "simulation" on first use as "a computer rehearsal of the physics where we already know the right answer."
>
> **EXECUTION (Phases 1–6):**
>
> Phase 1: Use `pdftotext` to discover sections. Write `sections.json` + per-section files in `section_explanations/` per delight brief.
>
> Phase 2: Synthesize → `draft_story.md`.
>
> Phase 3: Read paper, identify load-bearing message, write `narrative_refined.md` with hook + arc. Target 13–15k chars.
>
> Phase 4: Hallucination check.
>   a) Extract per-page raw text to `reconstruction/<stem>/` via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/extract_pdf_text.py`.
>   b) For each substantive claim, grep raw text for the verbatim supporting excerpt.
>   c) Append journal entries via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/append_journal_entry.py`. Use YAML format matching the reference journal.
>   d) Correct any CONTRADICTED / SILENT claims using verbatim excerpts.
>   e) Write `narrative_final.md` (corrected) and `hallucination_audit.md` (cites journal entries).
>   f) Target 15–25 journal entries on load-bearing claims.
>
> Phase 5: Audify.
>   ```bash
>   python3 "${CLAUDE_SKILL_DIR}/../audify/scripts/audify.py" narrative_final.md -o podcast.mp3 --voice nova --speed 0.85
>   ```
>
> Phase 6: Upload + share. This is YOUR step (information-expert principle).
>   ```bash
>   # Make a short, descriptive Drive filename — paper-derived slug + "_podcast.mp3"
>   # Example: Bouman_VSWE_podcast.mp3, Mishra_Neural_Inverse_Operator_podcast.mp3
>   DRIVE_NAME="<derived from paper title>"
>   gws drive files create --json "{\"name\": \"$DRIVE_NAME\"}" --upload podcast.mp3
>   # Capture the returned file ID from the JSON response.
>   FILE_ID="<extracted from response>"
>   # For each recipient email (comma-separated in {{EMAIL}}):
>   for EMAIL in <split {{EMAIL}} on commas>; do
>     gws drive permissions create --params "{\"fileId\": \"$FILE_ID\"}" --json "{\"role\": \"reader\", \"type\": \"user\", \"emailAddress\": \"$EMAIL\"}"
>   done
>   # Get shareable link:
>   gws drive files get --params "{\"fileId\": \"$FILE_ID\", \"fields\": \"webViewLink, name, size\"}"
>   ```
>
> **When done:** SendMessage your team lead a final summary with:
> - All artifact paths
> - podcast.mp3 duration (via `ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 podcast.mp3`)
> - Drive file ID + webViewLink
> - Confirmation of each recipient added
> - Journal entry count, correction count, any judgment calls
>
> Then go idle.
>
> **Estimated wall-clock:** 15–20 min total. Phase 6 (upload+share) adds maybe 30 seconds to that.

## Files produced (in cwd) + Drive

Same as `/podcastify` outputs, PLUS the Drive file shared with the recipient(s). The local `podcast.mp3` stays in cwd as the source of truth; the Drive copy is a delivery artifact.

## Error handling

- **Podcastification fails** in any of Phases 1–5 → no mp3 to upload; don't attempt Phase 6. Report the failure.
- **Audify succeeds but Drive upload fails** → mp3 exists locally; report local path + Drive error so user can retry with `/upload-and-share`.
- **Upload succeeds but permission grant fails** → report the file ID so user can `gws drive permissions create` manually.
- **gws auth expired** → tell the user to run `gws auth login` and retry.

## Default recipient

Set `PODCAST_SHARE_EMAIL` to your own address and the email argument becomes optional.

## Design notes

This skill is the composition of `/podcastify` and `/upload-and-share` packaged so the user doesn't have to chain them manually. Crucially, BOTH steps happen inside the background agent — the orchestrator never holds the mp3, never holds the Drive credentials, never sees the file ID. The agent has all the information; the agent acts.

For pure-local podcasts where you don't want Drive sharing, use `/podcastify` instead. For the case where you don't even have the PDF yet, use `/download-podcastify-and-share`.
