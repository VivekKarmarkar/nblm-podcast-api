---
name: download-podcastify-plus-and-share
description: From a paper reference (DOI, title, URL, arXiv ID, or vague description) — download the PDF, turn it into a delightful 16-17 minute single-host narrative podcast with ElevenLabs eleven_v3 emotional layering (warm narrator voice + inline audio tags), AND upload it to Google Drive shared with a recipient. The full chain. Sibling of /download-podcastify-and-share; same chain + same emotional-regulation upgrade as /podcastify-plus-and-share. Orchestrator does the download synchronously (Playwright fallback works more reliably in orchestrator context); a background agent does the podcastification+enrichment+share. Composes /paper-download-hack + /podcastify-plus-and-share. Takes a recipient email argument. Use when the user says "make me an emotional podcast on the Bouman VSWE paper", "v3 podcast from this DOI and share it", "grab and podcastify-plus <paper-ref>", or any combination of paper-reference + emotional-podcast + share-with-email.
---

# download-podcastify-plus-and-share — Paper Reference → PDF → Emotion-Rich Podcast → Drive

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path. Paths with `/../` point at sibling skills, so install the whole Claude Code LM set together.

Sibling of `/download-podcastify-and-share`. Same full chain (paper reference → PDF → podcast → Drive share), with the audio engine upgraded from OpenAI TTS to ElevenLabs `eleven_v3` for inline-tag emotional regulation (warm narrator voice Matilda; tags like `[warmly]`, `[excited]`, `[awe]`, `[whispers]`, `[sighs]`).

The split is identical to the baseline -and-share chain: `/paper-download-hack` runs synchronously in the orchestrator's tool context (where Playwright navigation is more reliable), then a background agent takes over for the heavier 15-20 min podcastification + enrichment + share work.

## Arguments

```
/download-podcastify-plus-and-share <paper-reference> [email]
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
- `/download-podcastify-plus-and-share Bouman Visual Surface Wave Elastography`
- `/download-podcastify-plus-and-share 10.1109/cvpr52688.2022.01575`
- `/download-podcastify-plus-and-share arxiv 2301.11167 advisor@uni.edu`
- `/download-podcastify-plus-and-share https://arxiv.org/abs/2603.26524 --email=alice@x.com,bob@y.com`

## What the parent Claude does

TWO sequential phases: SYNCHRONOUS download (orchestrator-owned) + ASYNCHRONOUS podcast-and-share (agent-owned).

### Phase 1 — Synchronous download (orchestrator)

1. Parse the paper reference and the optional email from the user message.
2. If no email was given, use `PODCAST_SHARE_EMAIL`; if that is unset, ask the user once, before starting.
3. Verify `ELEVENLABS_API_KEY` is set and account is on Starter or higher (free tier blocks API library voices with HTTP 402).
4. Decide the output directory for the PDF — default: `papers/` subdirectory of cwd (created if missing).
5. Invoke `/paper-download-hack` with the paper reference + `--folder papers`. Synchronous skill invocation; the orchestrator does the work in-session. Cascade through curl → Unpaywall → Playwright as designed.
6. Once the PDF lands, verify (file is "PDF document", size > 50 KB).
7. Capture the resolved PDF path.

### Phase 2 — Asynchronous podcast-and-share (background agent)

8. Spawn ONE background agent (`run_in_background: true`) with the prompt below. The agent does the full `/podcastify-plus-and-share` pipeline: Phases 1-5 (podcastify-plus) + Phase 6 (upload + share to {{EMAIL}}).
9. Stay free on the main session while the agent works (~15-20 min).
10. Relay milestone pings.
11. When the agent reports completion with a Drive link, confirm and pass through.

## The agent prompt (template — fill in {{PDF_PATH}}, {{CONTEXT}}, {{CWD}}, {{EMAIL}})

> You are an autonomous background agent. The PDF has been downloaded for you — your job is to do everything else: podcastification with ElevenLabs eleven_v3 emotional layering (Phases 1-4.5) + audify-eleven (Phase 5) + upload+share (Phase 6) in {{CWD}}, end to end.
>
> **Inputs:**
> - Paper PDF: {{PDF_PATH}} (already downloaded by the orchestrator)
> - Working directory: {{CWD}} (cd there first)
> - User context: {{CONTEXT}} (use for pedagogical framing if non-empty)
> - Share with: {{EMAIL}} (comma-separated)
>
> **Reference materials:**
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/narrative_example.md` (v4 tonal reference)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/hallucination_audit_example.md`
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/journal_example.md`
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/narrative_v3_tagged_example.md` (reference tagged narrative — study density + placement)
>
> If those files are missing, use the inline briefs below.
>
> **THE DELIGHT BRIEF:**
> 1. TARGET 13-15K chars → ~14-17 min audio with Matilda + eleven_v3.
> 2. NO direct paper quotes; conversational paraphrase.
> 3. NO academic register. Friend at a coffee shop.
> 4. NO math notation.
> 5. Second-person address frequently.
> 6. Concrete sensory hooks.
> 7. Vary sentence length aggressively.
> 8. Surprise-callouts: "wait, here's the part that breaks your brain..."
> 9. NO section headers in narrative file. Verbal transitions only.
> 10. Technical accuracy guaranteed by find-evidence-in-paper journal, NOT prose.
> 11. JARGON DISCIPLINE: introduce-with-analogy or drop. Bans: "algorithm", "optimizer"; paraphrase "Fourier transform"; "simulation" → "a computer rehearsal of the physics where we already know the right answer."
>
> **THE TAG-ENRICHMENT BRIEF:**
> After Phase 4, generate narrative_v3_tagged.md with eleven_v3 audio tags (~1 per 2 sentences = 30-50 tags for 13-15K narrative):
> - Opening hooks: `[warmly]` or `[curious]`
> - Surprise reveals: `[excited]` or `[awe]`
> - Whispered asides: `[whispers]` or `[softly]`
> - Beat breaks: `[pause]`
> - Caveats: `[sigh]` or `[tired]`
> - Punchlines (sparingly): `[laughs softly]`
> - Reverent moments: `[awe]`
> - Load-bearing one-liners: `[emphasized]` or `[deliberate]`
> - Closing: `[softly]` then `[warmly]`
> NEVER modify spoken words; max 2 stacked tags; in-line pauses use `…` not `[pause]`.
>
> **EXECUTION (Phases 1-6):**
>
> Phase 1: pdftotext → sections → `sections.json` + `section_explanations/`.
>
> Phase 2: → `draft_story.md`.
>
> Phase 3: → `narrative_refined.md` (13-15K chars).
>
> Phase 4: Hallucination check.
>   - Per-page raw text via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/extract_pdf_text.py`.
>   - Grep verbatim grounding per substantive claim.
>   - Journal entries via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/append_journal_entry.py`.
>   - Correct contradicted/silent claims.
>   - Write `narrative_final.md` + `hallucination_audit.md`. Target 15-25 entries.
>
> Phase 4.5: Read narrative_final.md, write narrative_v3_tagged.md per tag-enrichment brief.
>
> Phase 5: Audify-eleven.
>   ```bash
>   python3 "${CLAUDE_SKILL_DIR}/../audify-eleven/scripts/audify_eleven.py" \
>     narrative_v3_tagged.md \
>     -o podcast.mp3
>   ```
>
> Phase 6: Upload + share (YOUR step, information-expert principle).
>   ```bash
>   # IMPORTANT: gws drive files create --upload rejects paths outside cwd.
>   # cd into the mp3's directory before calling.
>   cd {{CWD}}
>   DRIVE_NAME="<paper-derived slug>_podcast_plus.mp3"
>   UPLOAD=$(gws drive files create --json "{\"name\": \"$DRIVE_NAME\"}" --upload podcast.mp3 2>&1)
>   echo "$UPLOAD"
>   FILE_ID=$(echo "$UPLOAD" | python3 -c "import json,sys,re; raw=sys.stdin.read(); m=re.search(r'\{[\s\S]*\}', raw); print(json.loads(m.group(0))['id'] if m else '')")
>   for EMAIL in <split {{EMAIL}} on commas>; do
>     gws drive permissions create --params "{\"fileId\": \"$FILE_ID\"}" --json "{\"role\": \"reader\", \"type\": \"user\", \"emailAddress\": \"$EMAIL\"}"
>   done
>   gws drive files get --params "{\"fileId\": \"$FILE_ID\", \"fields\": \"webViewLink\"}"
>   ```
>
> **When done:** SendMessage your team lead a final summary with: artifact paths, podcast.mp3 duration, tag count + distribution, journal entry count, correction count, Drive file ID + webViewLink, recipient confirmation, any judgment calls. Then go idle.
>
> **Estimated wall-clock:** 15-20 min.

## Files produced (in cwd) + Drive

- `papers/<paper-stem>.pdf` (from Phase 1 download)
- All `/podcastify-plus-and-share` outputs (section_explanations/, draft_story.md, narrative_refined.md, narrative_final.md, narrative_v3_tagged.md, hallucination_audit.md, reconstruction/<stem>/, podcast.mp3)
- The Drive file (shared with recipient)

## Error handling

- **Paper download fails** → no PDF, can't proceed. Surface download-hack failure verbatim; don't spawn the agent. User can retry with more precise reference or use `/podcastify-plus-and-share` after manual download.
- **Phase 5 fails HTTP 402** → free tier blocks API library voices; user needs Starter or higher.
- **Phase 5 fails HTTP 401** → ELEVENLABS_API_KEY missing/invalid.
- **Upload fails with "outside CWD"** → cd into mp3 dir before `gws drive files create --upload`.
- **Other upload failure** → mp3 exists locally; report path + Drive error for retry via `/upload-and-share`.

## Why split the download from the rest

Same rationale as the baseline -and-share: background agents are adequate at HTTP/curl + scripted Playwright, but `/paper-download-hack`'s cascade has multiple branches (Unpaywall, publisher page via Playwright) that work more reliably when the orchestrator owns the browser context. Synchronous up-front download = most reliable retrieval path; agent-async for the heavier 15-20 min downstream work.

Trade-off: brief synchronous pause for download (30-60 sec). Small price for download reliability.

## Default recipient

Set `PODCAST_SHARE_EMAIL` to your own address and the email argument becomes optional.

## Design notes

The most user-friendly skill of the -plus trio — user says "make me an emotional podcast on the Bouman elastography paper" with a fuzzy reference and the full pipeline delivers a v3 mp3 to their inbox 15-20 min later, with the orchestrator free in between.

For the case where you already have the PDF, skip the download with `/podcastify-plus-and-share`. For local-only output, `/podcastify-plus`.
