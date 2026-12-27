---
name: ask-question-about-paper
description: "Ask a question about a research paper and get the answer as a verbatim text excerpt from the source PDF, with page number and structural context. Appends an indexed entry to a per-paper journal file in the reconstruction directory. The journal is a YAML-document sequence consumed by downstream Cat-2 highlighting skills. Handles \"paper doesn't answer this\" by recording `status: null`. Use when the user invokes `/ask-question-about-paper` with a question they want answered by pointing to the paper's own words."
---

# ask-question-about-paper

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path.

**Category 1 skill: answer a question by locating the verbatim text excerpt in the source PDF that provides the answer.**

This is a sibling of `/content-to-highlight-in-paper`. Both skills produce structurally identical journal entries in the same YAML format. The difference is in the AI's *interpretation* of the user's input:

| Skill | User provides | AI finds |
|---|---|---|
| `/content-to-highlight-in-paper` | A context cue about content to highlight | The matching verbatim excerpt |
| **`/ask-question-about-paper`** (this skill) | **A question** | **The verbatim excerpt that answers it** |
| `/find-evidence-in-paper` | A claim or hypothesis | The verbatim excerpt supporting/contradicting it |

## The architectural commitment

**The AI is a spotlight, not an oracle.**

When the user asks "How many optimization variables does the explicit method use?", the answer is NOT a summary like "56 variables." The answer is the **verbatim passage** from the paper that states the number — with its page, its section, its surrounding context. The user reads the paper's own words in their original context and draws their own conclusions. The AI's job is to *navigate*, not *narrate*.

This means:
- The `excerpt` field is a verbatim quote from the paper, not an AI-generated summary
- The `comments` field may explain WHY this excerpt answers the question (bridging the gap between question and excerpt), but the comments are clearly labeled as AI interpretation, distinct from the paper's own words
- If the paper doesn't answer the question, `status: null` — never fabricate an answer

## Arguments

- `<paper_context>` — stem, PDF filename, or informal name. Inferred from session context if unambiguous.
- `<question>` — the user's question about the paper.

If zero arguments, ask interactively.

## Pipeline

### Step 1 — Gather context

Same as `/content-to-highlight-in-paper`. Identify source PDF path, stem, reconstruction directory, total page count, and the user's question. Ask for anything that can't be inferred.

### Step 2 — Ensure raw text layer exists

Same as `/content-to-highlight-in-paper`. Check for `<stem>_pageN_raw.txt` files for every page. Generate any missing ones via `extract_pdf_text.py`.

### Step 3 — Find the answering excerpt

This step differs from `/content-to-highlight-in-paper` because the user's input is a **question**, not a text cue. The AI must:

1. **Parse the question's intent**: what specific information is being asked for? E.g., "How many iterations does the explicit method need?" → looking for a number + the word "iterations" near "explicit."

2. **Search across all `_raw.txt` files** for passages that contain the answer. Search strategies:

   | Question type | Strategy |
   |---|---|
   | Factual ("How many X?", "What is the value of Y?") | Keyword search for the distinctive nouns (X, Y) across raw.txt files |
   | Comparative ("Which method is better at Z?") | Search for passages containing both method names + Z |
   | Definitional ("What is the stabilization term?") | Search for the term near defining verbs ("is defined as", "we define", "denotes") |
   | Structural ("What does Fig. 14 show?") | Search for "Fig. 14" or "Figure 14" and extract the surrounding caption + prose |
   | Interpretive ("Why does the implicit method fail on the ring?") | Broader search for passages discussing the failure; may require multiple candidate excerpts |

3. **Select the BEST excerpt** — the one that most directly and completely answers the question. If multiple passages are relevant, pick the most self-contained one and note alternatives in `comments`.

4. **The excerpt MUST come from the `_raw.txt` file** — copy-paste from the text layer, not from memory or visual reading. Even if you "know" the answer from prior conversation context, re-verify by searching the raw.txt files.

### Step 4 — Enrich with spatial context

Same as `/content-to-highlight-in-paper`. Visual Read of the identified page to extract section heading, nearby figures/tables/equations, paragraph position, printed page number.

### Step 5 — Handle "paper doesn't answer this"

If the paper genuinely doesn't address the question:

- `status: null`
- `excerpt`: omitted
- `location`: null
- `comments`: explain what the paper DOES say that's closest to the question, and why it doesn't constitute an answer. E.g.: "The paper discusses convergence rates for Adam (Section 4) but does not provide wall-clock timing benchmarks. The closest passage is on page 7 where SFO is noted as '5-10x slower per iteration,' but this is a comparison to SFO, not a standalone timing result."

**Important**: "the paper doesn't answer this" is different from "I can't find the answer." If you've searched all 22 raw.txt files and found nothing relevant, that's a legitimate null. If you found something *close* but it doesn't directly answer the question, say so in comments and let the user decide. Never stretch a partial match into a claimed answer.

### Step 6 — Construct entry and append

Same mechanism as `/content-to-highlight-in-paper`:

```bash
cat > /tmp/entry.yaml <<'EOF'
request: |
  <the user's question, verbatim>
excerpt: |
  <the verbatim passage from _raw.txt that answers the question>
location:
  page_pdf: <int>
  page_printed: <int or null>
  section: <string or null>
  surrounding_context: |
    <navigation description>
  before: |
    <preceding sentence(s)>
  after: |
    <following sentence(s)>
  bbox: null
comments: |
  <WHY this excerpt answers the question. Bridge the gap between the
   question's framing and the excerpt's words. Note any interpretive
   judgment, alternative passages considered, or caveats. If the excerpt
   only partially answers the question, say so explicitly.>
EOF

python3 "${CLAUDE_SKILL_DIR}/helpers/append_journal_entry.py" \
  "<reconstruction_dir>/ask-question-about-paper_<stem>.md" \
  /tmp/entry.yaml \
  --paper <stem> \
  --skill ask-question-about-paper
```

### Step 7 — Report to the user

**For a matched entry:**
```
Added entry [N] to ask-question-about-paper_<stem>.md:

  Question: "<the user's question>"
  Status:   matched
  Page:     PDF <N> (printed <M>)
  Answer excerpt: "<verbatim excerpt, first ~120 chars>..."
  Context:  <surrounding context>
  Comments: <why this answers the question>
```

**For a null entry:**
```
Added entry [N] to ask-question-about-paper_<stem>.md:

  Question: "<the user's question>"
  Status:   null (paper does not answer this question)
  Comments: <what the paper does say that's closest, and why it's not an answer>
```

Then **STOP**. Do NOT:
- Answer the question yourself using your own knowledge
- Summarize the paper's position on the topic
- Suggest rephrased questions
- Invoke any Cat-2 skill

## The difference between this skill and just asking the AI

When you ask an AI "what does this paper say about X?", the AI answers in its own words. You trust the AI or you don't. You have no efficient way to verify.

When you use this skill, the AI points you at a specific passage on a specific page. You read the passage yourself in 5 seconds. The AI is a *navigator* that saves you from scanning 22 pages; the *information* is the paper's, not the AI's. The `comments` field is transparently labeled as AI interpretation, separate from the verbatim excerpt.

This is the "spotlight vs oracle" distinction that the entire Cat-1 / Cat-2 skill family is built on.

## The invariant

> **The excerpt comes from `_raw.txt` text-layer output. Never from memory. Never fabricated. Never paraphrased. The `comments` field is the only place where AI interpretation belongs.**

## Journal file specification

Same format as `/content-to-highlight-in-paper` — YAML documents separated by `---`, metadata first, indexed entries after. Multi-line strings rendered with `|-` literal-block syntax.

**Filename**: `ask-question-about-paper_<stem>.md`
**Location**: `<reconstruction_dir>/`

## Resources

- **`helpers/append_journal_entry.py`** — the journal append helper (`CleanDumper` for literal-block YAML). Needs PyYAML.
- **`helpers/extract_pdf_text.py`** and **`helpers/get_total_pages.py`** — raw text per page and page count, via `pdftotext` / `pdfinfo` (poppler).

## Do-not-touch rules

- NEVER modify the source PDF. Read-only.
- NEVER modify existing `_raw.txt` or `.tex` files.
- NEVER delete or edit past journal entries. Append-only.
- NEVER fabricate an excerpt. `status: null` is the honest answer.
- NEVER answer the question in the `excerpt` field using your own words. Verbatim from `_raw.txt` only.
- NEVER put AI interpretation in the `excerpt` field. That goes in `comments`.
- NEVER compile any `.tex` file.
- NEVER invoke a Cat-2 highlighting skill.
