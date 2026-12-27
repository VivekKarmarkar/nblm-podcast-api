---
name: content-to-highlight-in-paper
description: "Locate verbatim content in a source research-paper PDF given a user's context cue (verbatim quote, partial quote, or descriptive hint about text, equations, figures, or tables) and append an indexed entry to a per-paper journal file in the reconstruction directory. The journal is a YAML-document sequence in a `.md` file, machine-friendly for downstream Cat-2 highlighting skills. Handles the pathological \"no match\" case by recording `status: null` with AI comments. Use when the user invokes `/content-to-highlight-in-paper` with content they want to later highlight in the paper reconstruction."
---

# content-to-highlight-in-paper

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path.

**Category 1 skill: locate verbatim content in a source PDF and write an indexed journal entry.**

The journal file is the handoff format to the downstream Cat-2 highlighting skills. This skill (Cat-1) **produces** it as a machine-readable record of queries. The Cat-2 skills **consume** it to apply actual highlights to the per-page LaTeX reconstruction via `\hl{...}` or `<mark>` wrapping.

## The architectural commitment

**The AI is a spotlight, not an oracle.**

- Never summarize the paper in the excerpt field. Never paraphrase. Never fabricate.
- Either find the verbatim content and record its location, or honestly report `status: null` with comments explaining why no match exists.
- The user's independence from the AI is load-bearing and non-negotiable. A fabricated excerpt puts the user back "at the mercy of the AI" — the exact failure mode this entire skill family exists to prevent.

## What "content" means (broader than "text")

The user's request may target:
- **Prose text** — a sentence, paragraph, or phrase in the paper's body
- **A figure caption** — "the caption for Fig. 22"
- **A table cell or row** — "the row in Table 1 where Sample 3 has 5% noise"
- **An equation label or surrounding context** — "the equation where they define the regret R(T)"
- **A section heading** — "the Discussion subsection heading"

In all cases, the skill's job is to locate the **verbatim text-layer content** that corresponds to the user's request and record it with its page number and structural context. The word "content" rather than "text" signals this broader scope.

## Arguments (optional — skill asks for missing pieces)

- `<paper_context>` — a stem, PDF filename, or informal name (e.g. `wei`, `test_paper.pdf`, `"the Adam paper"`). The skill infers the source PDF path and reconstruction directory from this. If ambiguous, ask.
- `<request>` — the user's context cue about what content they want highlighted. Can be a verbatim quote, a partial quote, a loose descriptive hint ("the part where they compare iteration counts"), or a structural reference ("the caption of Fig. 14").

If zero arguments, ask interactively. Accept defaults for the paper based on session context.

## Pipeline

### Step 1 — Gather context

Identify:
- **Source PDF path**: absolute path to the paper's original PDF
- **Stem**: filename prefix for per-page files (e.g. `wei`, `test_paper`)
- **Reconstruction directory**: where `<stem>_pageN_raw.txt`, per-page `.tex` files, and the journal file all live. Create it if it doesn't exist.
- **Total page count**: via `pdfinfo` or the existing `get_total_pages.py` helper
- **User's request**: the context cue for what content to highlight

If any of these are missing and can't be inferred from session context, ask the user in a single consolidated question.

### Step 2 — Ensure the raw text layer exists for every page

The verbatim content excerpt MUST come from `pdftotext` output (`<stem>_pageN_raw.txt`), NOT from visual reading of the PDF. This is the same invariant as the reproduce-page-basic family: **prose/text comes from the text layer, because it is character-exact.**

For each page `N` in `1..TOTAL`, check whether `<reconstruction_dir>/<stem>_page<N>_raw.txt` exists. If any are missing, generate them via the shared helper:

```bash
python3 "${CLAUDE_SKILL_DIR}/helpers/extract_pdf_text.py" \
  <pdf_path> --page <N> > <reconstruction_dir>/<stem>_page<N>_raw.txt
```

This step is idempotent — if the raw.txt files already exist (from a prior `reproduce-all-pages-basic-tex` run or similar), they are reused without regeneration.

### Step 3 — Search for the user's request across all raw.txt files

Read the user's request and decide the search strategy:

| Request shape | Strategy |
|---|---|
| Verbatim quote (looks like actual paper text) | Direct substring search across all `_raw.txt` files |
| Partial quote / attempt at quoting | Substring search on the most distinctive phrase within the request |
| Loose descriptive hint ("the part where they explain X") | Keyword search for distinctive nouns/verbs across `_raw.txt` files, then verify candidates |
| Structural reference ("caption of Fig. 14") | Search for `"Fig. 14"` or `"Figure 14"` across `_raw.txt` files, extract the surrounding text |
| Equation reference ("the equation defining R(T)") | Search for `R(T)` in `_raw.txt` files; note that pdftotext mangles equations, so the match may be fragmented — use visual verification (Step 4) to confirm |

**Critical rule**: the text excerpt you record MUST be copy-pasted from the `_raw.txt` file that matched, NOT reconstructed from memory. Even if you "know" where the passage is from prior conversation context, re-verify by searching the `_raw.txt` files. If the user requests content that pdftotext renders as mangled fragments (common for equations), record the best-available text-layer representation and note the rendering limitation in the `comments` field.

### Step 4 — Enrich with spatial context via visual read

Once you've identified the page number `N` from Step 3, use the Read tool on the source PDF:

```
Read(<pdf_path>, pages: "<N>")
```

From the visual reading, extract:
- **Section / subsection heading** the passage is within
- **Nearby structural landmarks**: which figure, table, or equation is adjacent
- **Paragraph position**: "first paragraph", "third paragraph after Fig. 22", etc.
- **Page-boundary context**: if the passage spans a page break, note both pages
- **The printed journal page number** (may differ from the PDF page index)

This is the "page number in all its glory" enrichment. The raw.txt gives the *text*; the visual read gives the *layout context* that enables 5-second human navigation.

### Step 5 — Handle the pathological case (no match)

If no match can be found in any `_raw.txt` file:

1. Do NOT fabricate. Do NOT guess. Do NOT paraphrase from memory.
2. Record the entry with:
   - `status: null`
   - `excerpt`: omitted or empty string
   - `location`: null
   - `comments`: explain WHY no match was found — e.g.:
     - "Paper does not address topic X"
     - "Closest discussion is on page Y about Z, but it doesn't directly address the request"
     - "The request targets equation content that pdftotext renders as fragments; a visual-only match was found on page N but no clean text-layer excerpt is available"

The journal keeps the null entry as a record of what was asked. Downstream Cat-2 highlighting skills skip null entries silently when applying highlights.

### Step 6 — Construct the entry and append via the helper

Build the entry as a YAML file in `/tmp/`, then call the helper:

```bash
cat > /tmp/entry.yaml <<'EOF'
request: |
  <the user's request, verbatim>
excerpt: |
  <the verbatim text from the _raw.txt file — copy-pasted, not paraphrased>
location:
  page_pdf: <1-indexed PDF page number>
  page_printed: <journal-printed page number, or null if not applicable>
  section: <section/subsection name, or null if not inferable>
  surrounding_context: |
    <human-readable navigation description: "third paragraph after Fig. 14",
     "inside the Algorithm 1 box", "caption of Table 3", etc.>
  before: |
    <1-2 sentences immediately before the excerpt, for boundary clarity>
  after: |
    <1-2 sentences immediately after the excerpt>
  bbox: null
comments: |
  <AI commentary: interpretive calls, ambiguities, alternative matches
   considered and rejected, or why this match is the right one. Also note
   any pdftotext rendering limitations for equation/table content.>
EOF

python3 "${CLAUDE_SKILL_DIR}/helpers/append_journal_entry.py" \
  "<reconstruction_dir>/content-to-highlight-in-paper_<stem>.md" \
  /tmp/entry.yaml \
  --paper <stem> \
  --skill content-to-highlight-in-paper
```

The helper auto-computes the new index, adds `date` and `status` defaults, renders multi-line strings with clean `|` literal-block YAML syntax, and creates the journal file with a metadata header on first use.

For the null case (Step 5), set `status: null` explicitly and omit `excerpt` and `location`:

```yaml
status: null
request: |
  <the user's request>
comments: |
  <explanation of why no match was found>
```

### Step 7 — Report to the user

Show the user the entry that was just added, in a cleanly formatted summary (not raw YAML):

**For a matched entry:**
```
Added entry [N] to content-to-highlight-in-paper_<stem>.md:

  Request:  "<user's request, truncated if long>"
  Status:   matched
  Page:     PDF <N> (printed <M>)
  Excerpt:  "<verbatim excerpt, first ~100 chars>..."
  Context:  <surrounding context description>
  Comments: <AI comments summary>
```

**For a null entry:**
```
Added entry [N] to content-to-highlight-in-paper_<stem>.md:

  Request:  "<user's request>"
  Status:   null (no match found)
  Comments: <explanation>
```

Then **STOP**. Do NOT:
- Summarize the paper's findings about the user's topic
- Suggest alternative queries or "did you mean..."
- Ask "do you want me to look for something else?"
- Invoke any Cat-2 highlighting skill (producer and consumer are separate)

The user invokes the skill again with a different request for more entries.

## The invariant

> **The verbatim excerpt comes from the `_raw.txt` text-layer output. Never from memory. Never from visual reading. Never fabricated. Never paraphrased.**

Text is from pdftotext; layout context is from visual reading; the two MUST NOT cross. If the `_raw.txt` has a weird character or an ambiguous match, the `_raw.txt` is still the source of truth. If the search genuinely finds nothing, record `status: null`.

## Journal file specification

**Filename**: `content-to-highlight-in-paper_<stem>.md`
**Location**: `<reconstruction_dir>/`
**Format**: YAML documents separated by `---` markers

- **Document 0** (metadata): bootstrapped on first use
  ```yaml
  journal_metadata:
    paper: <stem>
    skill: content-to-highlight-in-paper
    created: <ISO date>
    format: <format description string>
  ```

- **Documents 1..N** (entries): one per `/content-to-highlight-in-paper` invocation
  ```yaml
  index: <auto-incremented integer>
  date: <ISO date>
  status: matched | null
  request: |
    <user's context cue, verbatim>
  excerpt: |
    <verbatim text from _raw.txt>
  location:
    page_pdf: <int>
    page_printed: <int or null>
    section: <string or null>
    surrounding_context: |
      <human-readable navigation description>
    before: |
      <preceding sentence(s)>
    after: |
      <following sentence(s)>
    bbox: null
  comments: |
    <AI commentary>
  ```

Multi-line strings use YAML literal-block `|` syntax (enforced by the helper's `CleanDumper`). The journal is append-only; entries are never modified or deleted after creation.

## Resources

- **`helpers/append_journal_entry.py`** — journal append helper with `CleanDumper` for literal-block YAML rendering. Auto-increments index, auto-fills date/status, bootstraps journal metadata on first use.
- **`helpers/extract_pdf_text.py`** and **`helpers/get_total_pages.py`** — raw text per page and page count, via `pdftotext` / `pdfinfo` (poppler).

## Sibling skills (same journal format, different input interpretation)

| Skill | User provides | AI finds |
|---|---|---|
| **`/content-to-highlight-in-paper`** (this skill) | Context cue about content to highlight | The matching verbatim excerpt |
| `/ask-question-about-paper` | A question | The verbatim excerpt that answers it |
| `/find-evidence-in-paper` | A claim or hypothesis | The verbatim excerpt that supports (or contradicts) it |

All three produce structurally identical journal entries and can be consumed by the same Cat-2 highlighting skills.

## Do-not-touch rules

- NEVER modify the source PDF. Read-only.
- NEVER modify existing `<stem>_pageN.tex` or `<stem>_pageN_raw.txt` files.
- NEVER delete or edit past journal entries. Append-only. If a prior entry was wrong, add a new entry with `comments` referencing the old entry's index.
- NEVER fabricate an excerpt. `status: null` is the honest answer when no match exists.
- NEVER paraphrase the paper into an excerpt field. Verbatim from `_raw.txt` only.
- NEVER compile any `.tex` file. This is a read-only query skill, not a build skill.
- NEVER invoke a Cat-2 highlighting skill from within this skill. Producer and consumer are architecturally separated.
