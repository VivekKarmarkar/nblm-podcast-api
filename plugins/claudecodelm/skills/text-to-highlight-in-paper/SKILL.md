---
name: text-to-highlight-in-paper
description: "Locate a verbatim text excerpt in a source research-paper PDF given a user's context cue (verbatim quote, partial quote, or descriptive hint) and append an indexed entry to a per-paper journal file. The journal is a YAML-document sequence in a `.md` file inside the reconstruction directory, machine-friendly for downstream highlighting skills. Handles the pathological case of \"no excerpt found\" by recording a `status: null` entry with AI comments explaining why. Use when the user invokes `/text-to-highlight-in-paper` with text they want to later highlight in the paper."
---

# text-to-highlight-in-paper

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path.

**Category 1 skill: locate verbatim text in a source PDF and write an indexed journal entry.** The journal file is the handoff format to the downstream Cat-2 highlighting skills — Cat-1 produces it as a machine-readable record of queries, Cat-2 consumes it to apply actual highlights to the per-page reconstruction.

## The big picture (why this skill exists)

The reproduce-page-basic family produces a LaTeX reconstruction of a research paper. This skill (and its two sibling Cat-1 skills — `/ask-question-about-paper` and `/find-evidence-in-paper`) sits on top of that reconstruction and turns *"find this passage"* queries into a durable, machine-readable journal. The journal is the load-bearing bridge to the Cat-2 highlighting skills that will later wrap the matched passages in `\hl{...}` or `<mark>` tags.

The architectural commitment: **the AI is a spotlight, not an oracle.** Never summarize the paper. Never paraphrase. Never fabricate. Either find the verbatim excerpt and record it, or honestly report `status: null` with comments explaining why no match exists. The user's independence from the AI is load-bearing and non-negotiable.

## Arguments (optional — skill asks for missing pieces)

- `<paper_context>` — either a stem, PDF filename, or informal name (e.g. `wei`, `test_paper.pdf`, `"the Adam paper"`). The skill infers the source PDF path and reconstruction directory from this.
- `<request>` — the user's context cue about what text they want highlighted. Can be a verbatim quote, a partial quote, or a loose descriptive hint like "the part where they explain the 4354 iterations."

If zero arguments, ask interactively. Accept defaults for the paper based on session context (most recently worked-on paper is the natural default).

## Pipeline

### Step 1 — Gather context

Identify:
- **Source PDF path**: absolute path to the paper's original PDF
- **Stem**: filename prefix for per-page files (e.g. `wei`, `test_paper`)
- **Reconstruction directory**: where `<stem>_page<N>.tex`, `<stem>_page<N>_raw.txt`, and the journal file all live
- **User's request**: the context cue for what to highlight

If any of these are missing and can't be inferred, ask the user in a single consolidated question.

### Step 2 — Ensure the raw text layer exists for every page

The verbatim text excerpt comes from `pdftotext`, NOT from visual reading of the PDF, because `pdftotext` is character-exact while visual reading is hallucination-prone. This is the same invariant as the reproduce-page-basic family: **prose comes from the text layer.**

Check whether `<reconstruction_dir>/<stem>_page<N>_raw.txt` files exist for every page. If not, generate them on demand via:

```bash
python3 "${CLAUDE_SKILL_DIR}/helpers/extract_pdf_text.py" \
  <pdf_path> --page <N> > <reconstruction_dir>/<stem>_page<N>_raw.txt
```

(Loop over all N from 1 to total-pages. Use `${CLAUDE_SKILL_DIR}/helpers/get_total_pages.py` to discover the total.)

If the reconstruction directory doesn't exist yet, create it and populate the raw.txt files fresh.

### Step 3 — Search for the user's request across all raw.txt files

Read the user's request and decide how to match it:

| Request shape | Search strategy |
|---|---|
| Verbatim quote (looks like actual text from the paper) | Direct substring search across all raw.txt files |
| Partial quote / attempt at quoting | Substring search on the most distinctive phrase within the request |
| Loose descriptive hint ("the part where they explain X") | Keyword search for the distinctive nouns/verbs, then visual confirmation |

**Important**: the search target is the raw.txt files (text-layer output), NOT your memory of the paper. Even if you "know" where the passage is from prior conversation context, re-verify by grepping the raw.txt files. The verbatim text excerpt you record MUST be copy-pasted from the raw.txt file that matched.

### Step 4 — Verify spatial context via visual read (optional but recommended)

Once you've identified the page number `N` from Step 3, use the Read tool on the PDF with `pages: "<N>"` to visually confirm:
- The section / subsection the passage is in
- Whether it's near a figure, table, or equation (structural landmarks)
- What paragraph position it occupies (e.g., "second paragraph after Fig. 22")
- Whether the prose extends across a page boundary

This is the "page number in all its glory" enrichment. The raw.txt gave you the *text*; the visual read gives you the *layout context* that makes human navigation possible in 5 seconds.

### Step 5 — Handle the pathological case (no match)

If no match can be found in any raw.txt file:
- Do NOT fabricate. Do NOT guess. Do NOT paraphrase your memory into an excerpt.
- Record the entry with:
  - `status: null`
  - `excerpt:` empty string or omitted
  - `location:` null or empty
  - `comments:` explanation of why no match was found (e.g. "Paper does not address X — the closest discussion is on page Y about Z, but it's not a direct answer to the user's cue.")

The journal keeps the null entry as a record of what was asked. The downstream Cat-2 highlighting skills will skip null entries silently when applying highlights.

### Step 6 — Construct the entry YAML and append via the helper

Build the entry as a YAML file in a temp location, then call the helper:

```bash
cat > /tmp/entry.yaml <<'EOF'
request: |
  <the user's request, verbatim>
excerpt: |
  <the verbatim text from the raw.txt file>
location:
  page_pdf: <1-indexed PDF page>
  page_printed: <journal-printed page number, or null if not applicable>
  section: <section name if inferable>
  surrounding_context: |
    <human-readable description: "second paragraph after Fig. 22",
     "in the Discussion subsection, immediately before Table 5", etc.>
  before: |
    <the one or two sentences immediately before the excerpt, for boundary clarity>
  after: |
    <the one or two sentences immediately after the excerpt>
  bbox: null
comments: |
  <AI commentary: note any interpretive calls, ambiguities, alternative
   matches you considered and rejected, or why this match is the right one>
EOF

python3 "${CLAUDE_SKILL_DIR}/helpers/append_journal_entry.py" \
  <reconstruction_dir>/text-to-highlight-in-paper_<stem>.md \
  /tmp/entry.yaml \
  --paper <stem> \
  --skill text-to-highlight-in-paper
```

The helper auto-computes the new index, adds `date` and `status` fields, and appends the entry as a new YAML document in the journal file. It creates the journal file (with metadata header) on first use.

For the null case (Step 5), omit `excerpt`, `location`, and pass `status: null` explicitly in the entry YAML:
```yaml
status: null
request: |
  <user's request>
comments: |
  <explanation of why no match was found>
```

### Step 7 — Report to the user

Show the user the entry that was just added, cleanly formatted (not raw YAML):

```
Added entry [N] to text-to-highlight-in-paper_<stem>.md:

  Request: "<the user's request, truncated if long>"
  Status:  matched
  Page:    PDF <N> (printed <M>)
  Excerpt: "<the verbatim excerpt, truncated if long>"
  Context: <human-readable surrounding context>
  Comments: <AI comments, if any>
```

Or for the null case:

```
Added entry [N] to text-to-highlight-in-paper_<stem>.md:

  Request: "<the user's request>"
  Status:  null (no match found)
  Comments: <explanation>
```

Then STOP. Do NOT:
- Summarize the paper's findings about the user's topic
- Suggest alternative queries
- Ask "do you want me to look for something else?"

The user can invoke the skill again with a different request if they want more entries.

## The invariant you must preserve

> **The verbatim excerpt comes from the raw.txt text-layer output. Never from your memory. Never from visual reading of the PDF. Never fabricated or paraphrased.**

This is the same invariant as the reproduce-page-basic family, applied to a different surface. Text is from the text layer; layout is from visual reading; the two MUST NOT cross.

If the raw.txt has a weird character or the search is ambiguous, the raw.txt is still the source of truth. If the search genuinely finds nothing, record `status: null` and move on.

## Resources in this skill

- **`helpers/append_journal_entry.py`** — new; the journal append helper. Takes `<journal_path> <entry_yaml_path>` and auto-increments the entry index, adds date/status defaults, bootstraps the journal file with a metadata header on first use. Uses PyYAML for parsing and writing (confirmed available on the system).
- No NOTES.md symlink — this skill's judgment calls are about text search, not about LaTeX reconstruction conventions. If patterns emerge, extract a NOTES.md later.
- No examples folder — the journal files themselves will accumulate as examples of what entries look like.

## When to use this skill vs. siblings

| If the user wants to… | Use |
|---|---|
| Highlight a specific passage they roughly remember | **`/text-to-highlight-in-paper`** (this skill) |
| Ask a question and get the paper's answer quoted | `/ask-question-about-paper` |
| Find evidence supporting a claim | `/find-evidence-in-paper` |
| Apply the highlights from any of the above to a reconstructed PDF | `/highlight-text-in-paper` / `/highlight-answers-in-paper` / `/highlight-evidence-in-paper` (Cat-2) |

All three Cat-1 skills produce structurally identical journal entries — same fields, same format. They differ only in how the AI *interprets* the user's `request` field.

## Do-not-touch rules

- NEVER modify the source PDF. It is read-only.
- NEVER modify existing `<stem>_page<N>.tex` or `<stem>_page<N>_raw.txt` files.
- NEVER delete entries from the journal. Append-only.
- NEVER edit past entries to "improve" them retroactively. If something was wrong, add a new entry that supersedes it (with comments referencing the old entry's index).
- NEVER fabricate an excerpt. The `status: null` case is the honest answer when no match exists.
- NEVER paraphrase the paper into an excerpt field. Verbatim only.
- NEVER compile the reconstruction (this skill is source-only, like the -tex family).
- NEVER call a Cat-2 highlighting skill from within this skill. Producer and consumer are separate concerns.
