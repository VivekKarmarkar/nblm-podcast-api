---
name: podcastify-plus-and-share
description: Turn a research-paper PDF into a delightful 16-17 minute single-host narrative podcast with ElevenLabs eleven_v3 emotional layering (warm narrator voice Matilda + inline audio tags) AND upload it to Google Drive shared with a recipient — all in one step, done by an autonomous background agent (information-expert principle — the agent that owns the mp3 also owns the share). Sibling of /podcastify-and-share; same input contract + Drive delivery, just with emotional regulation. Composes /podcastify-plus + /upload-and-share into one autonomous run. Takes a recipient email argument. Use when the user says "podcastify-plus and share this paper", "make an emotional podcast from <pdf> and share with X", "v3 podcast and share", or any combination of podcastify-plus + share-with-email.
---

# podcastify-plus-and-share — Paper PDF → Emotion-Rich Podcast → Drive Share

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path. Paths with `/../` point at sibling skills, so install the whole Claude Code LM set together.

Sibling of `/podcastify-and-share`. Same one-command chain (PDF → 16-17 min single-host mp3 with grounded hallucination audit → Drive share), with the audio engine swapped from OpenAI TTS to ElevenLabs `eleven_v3` for inline-tag emotional regulation. The background agent does BOTH the podcastify-plus pipeline AND the upload — same information-expert principle as the existing trio.

## Arguments

```
/podcastify-plus-and-share <pdf-path> [email]
```

- Required: a path to a local PDF.
- Optional: recipient email. If absent, uses the `PODCAST_SHARE_EMAIL` environment variable; if that is unset too, ask once before starting.

Both positional `<email>` and named `--email=<addr>` forms supported. Multiple recipients: comma-separated.

Examples:
- `/podcastify-plus-and-share papers/bouman_vswe.pdf`  (uses `PODCAST_SHARE_EMAIL`)
- `/podcastify-plus-and-share papers/fno.pdf advisor@uni.edu`
- `/podcastify-plus-and-share ~/Downloads/lecun.pdf --email=alice@x.com,bob@y.com`

## What the parent Claude does

1. Resolve the PDF path (`realpath` if relative).
2. Verify PDF exists, is a real PDF, size > 50 KB.
3. Verify `ELEVENLABS_API_KEY` is set and the account is on Starter or higher (free tier blocks API library voices with HTTP 402).
4. Parse recipient email(s). If absent, use `PODCAST_SHARE_EMAIL`; if that is unset, ask the user once, before spawning the agent.
5. Spawn ONE background agent (`run_in_background: true`) with the prompt below. Autonomous; do NOT ask the user mid-run.
6. While the agent works (~15-20 min), stay free. Relay milestone pings.
7. When the agent reports completion with a Drive link, confirm and pass through.

## The agent prompt (template — fill in {{PDF_PATH}}, {{CONTEXT}}, {{CWD}}, {{EMAIL}})

> You are an autonomous background agent. Your job is to turn one research paper PDF into a delightful single-host narrative podcast with ElevenLabs eleven_v3 emotional layering, upload it to Google Drive, and share it with {{EMAIL}} — end to end, in {{CWD}}. You do BOTH the podcastify-plus pipeline AND the upload+share (information-expert principle). Do NOT ask questions; make judgment calls and document them.
>
> **Inputs:**
> - Paper PDF: {{PDF_PATH}}
> - Working directory: {{CWD}} (cd there first)
> - User context: {{CONTEXT}}
> - Share with: {{EMAIL}} (comma-separated)
>
> **Reference materials:**
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/narrative_example.md` (v4 tonal reference)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/hallucination_audit_example.md` (audit format)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/journal_example.md` (journal YAML format)
> - `${CLAUDE_SKILL_DIR}/../podcastify/references/narrative_v3_tagged_example.md` (reference tagged narrative — study density + placement)
>
> If those files are missing, use the inline briefs below.
>
> **THE DELIGHT BRIEF:**
> 1. TARGET 13-15K chars → ~14-17 min audio with Matilda + eleven_v3.
> 2. NO direct paper quotes; conversational paraphrase only.
> 3. NO academic register. Friend at a coffee shop.
> 4. NO math notation.
> 5. Second-person address frequently.
> 6. Concrete sensory hooks.
> 7. Vary sentence length aggressively.
> 8. Surprise-callouts: "wait, here's the part that breaks your brain..."
> 9. NO section headers in narrative file. Verbal transitions only.
> 10. Technical accuracy guaranteed by find-evidence-in-paper journal, NOT prose.
> 11. JARGON DISCIPLINE: introduce-with-analogy or drop. Bans: "algorithm", "optimizer"; paraphrase "Fourier transform"; introduce "simulation" as "a computer rehearsal of the physics where we already know the right answer."
>
> **THE TAG-ENRICHMENT BRIEF:**
> After Phase 4 produces narrative_final.md, generate narrative_v3_tagged.md with eleven_v3 audio tags inserted at strategic places (~1 tag per 2 sentences = 30-50 tags for a 13-15K narrative). Tag categories:
> - Opening hooks / sensory openings: `[warmly]` or `[curious]`
> - Surprise reveals: `[excited]` or `[awe]`
> - Whispered asides ("here's the thing"): `[whispers]` or `[softly]`
> - Beat breaks: standalone `[pause]`
> - Caveats / hedges: `[sigh]` or `[tired]`
> - Punchlines (sparingly, max 1-2): `[laughs softly]` or `[chuckles]`
> - Reverent moments: `[awe]` or `[softly]`
> - Load-bearing one-liners: `[emphasized]` or `[deliberate]`
> - Pivot to casual: `[curious]` or `[matter-of-fact]`
> - Closing: `[softly]` then `[warmly]`
> Rules: NEVER modify spoken words; place tags immediately before the chunk; max 2 stacked tags; in-line pauses use `…` not `[pause]`.
>
> **EXECUTION (Phases 1-6):**
>
> Phase 1: pdftotext → discover sections → `sections.json` + `section_explanations/`.
>
> Phase 2: → `draft_story.md`.
>
> Phase 3: Read paper, identify load-bearing message → `narrative_refined.md`. Target 13-15K chars.
>
> Phase 4: Hallucination check.
>   - Extract per-page raw text via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/extract_pdf_text.py`.
>   - Grep verbatim grounding for each substantive claim.
>   - Append journal entries via `${CLAUDE_SKILL_DIR}/../find-evidence-in-paper/helpers/append_journal_entry.py`.
>   - Correct contradicted/silent claims.
>   - Write `narrative_final.md` + `hallucination_audit.md`.
>   - Target 15-25 journal entries.
>
> Phase 4.5: Tag enrichment.
>   - Read narrative_final.md, write narrative_v3_tagged.md with tags inserted per the tag-enrichment brief. Verify spoken words unchanged.
>
> Phase 5: Audify-eleven.
>   ```bash
>   python3 "${CLAUDE_SKILL_DIR}/../audify-eleven/scripts/audify_eleven.py" \
>     narrative_v3_tagged.md \
>     -o podcast.mp3
>   ```
>   Default voice (Matilda, voice_id XrExE9yKIg1WjnnlVkGX) and settings (stability=0.5, similarity=0.75, style=0.0) are tuned for warm long-form narration.
>
> Phase 6: Upload + share. YOUR step (information-expert principle).
>   ```bash
>   # IMPORTANT: gws drive files create --upload rejects paths outside cwd.
>   # cd into the mp3's directory before calling.
>   cd {{CWD}}
>   DRIVE_NAME="<paper-derived slug>_podcast_plus.mp3"
>   UPLOAD=$(gws drive files create --json "{\"name\": \"$DRIVE_NAME\"}" --upload podcast.mp3 2>&1)
>   echo "$UPLOAD"
>   # Extract FILE_ID — skip the "Using keyring backend" stderr noise via regex match.
>   FILE_ID=$(echo "$UPLOAD" | python3 -c "import json,sys,re; raw=sys.stdin.read(); m=re.search(r'\{[\s\S]*\}', raw); print(json.loads(m.group(0))['id'] if m else '')")
>   for EMAIL in <split {{EMAIL}} on commas>; do
>     gws drive permissions create --params "{\"fileId\": \"$FILE_ID\"}" --json "{\"role\": \"reader\", \"type\": \"user\", \"emailAddress\": \"$EMAIL\"}"
>   done
>   gws drive files get --params "{\"fileId\": \"$FILE_ID\", \"fields\": \"webViewLink\"}"
>   ```
>
> **When done:** SendMessage your team lead a final summary with: artifact paths, podcast.mp3 duration (via `ffprobe`), tag count + distribution, journal entry count, correction count, Drive file ID + webViewLink, recipient confirmation, any judgment calls. Then go idle.
>
> **Estimated wall-clock:** 15-20 min. Phase 6 adds ~30 sec.

## Files produced (in cwd) + Drive

Same as /podcastify-plus, PLUS the Drive file shared with recipient(s).

## Error handling

- **Podcastification fails Phases 1-5** → no mp3, don't attempt Phase 6.
- **Phase 5 (audify-eleven) fails HTTP 402** → account on free tier, upgrade required.
- **Phase 5 fails HTTP 401** → ELEVENLABS_API_KEY missing/invalid.
- **Drive upload fails with "outside CWD" error** → fix was `cd {{CWD}}` before `gws drive files create --upload`. If the agent forgot, retry with cd.
- **Drive upload succeeds but permission grant fails** → file ID reported for manual `gws drive permissions create`.
- **gws auth expired** → tell user to run `gws auth login` and retry.

## Default recipient

Set `PODCAST_SHARE_EMAIL` to your own address and the email argument becomes optional.

## Design notes

Composition of `/podcastify-plus` + `/upload-and-share` packaged so the user doesn't manually chain. BOTH steps inside one background agent — orchestrator never holds the mp3 or Drive credentials. Agent has all info; agent acts.

For pure-local emotion-rich podcasts: `/podcastify-plus`. Without the PDF yet: `/download-podcastify-plus-and-share`.
