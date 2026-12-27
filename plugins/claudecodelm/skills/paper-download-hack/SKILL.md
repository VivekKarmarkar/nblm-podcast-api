---
name: paper-download-hack
description: "Get the PDF of a research paper from a loose reference. Takes free-form context (DOI, URL, arXiv ID, title, or vague description) and works through arXiv, the publisher's direct PDF link, Unpaywall, and the publisher page in a browser until a real PDF lands on disk. Use when the user invokes `/paper-download-hack`, says \"go get this paper\", \"download this paper\", \"grab this paper for me\", or sends a paper reference expecting a PDF."
---

# Paper Download Hack

Takes free-form context about a research paper and works through the open routes to its PDF: arXiv, the publisher's direct link, Unpaywall, then the publisher page in a browser. If none of them serves the paper, it says so and stops.

## Arguments

**Positional (free-form context):** The user's description of the paper. Can be:
- A DOI: `10.1038/s41586-023-06221-2`
- A URL: `https://www.nature.com/articles/s41586-023-06221-2`
- A title + author description: `the Nature paper by Wang et al about AI scientific discovery`
- A vague description: `the 2018 Genome Biology paper about biodiversity genomics`
- Mixed natural language: `grab this paper for me — DOI is 10.1117/12.2185700, it's a SPIE one`

**Optional flag:** `--folder <subfolder>` — output subfolder name. Must be a subfolder of the current working directory. If omitted, defaults to `papers/`.

**Examples:**
- `/paper-download-hack 10.1038/s41586-023-06221-2`
- `/paper-download-hack the JACS paper about lithium-ion COFs by Jeong 2019`
- `/paper-download-hack https://www.sciencedirect.com/science/article/pii/S0263224123012617 --folder downloads`

## Workflow

### Step 1: Parse user context to extract a DOI

The user's input is free-form. Extract a canonical DOI by trying, in order:

**1a. Look for an explicit DOI pattern** in the text using the regex `10\.\d{4,9}/[-._;()/:A-Z0-9]+` (case-insensitive). If found, use it directly.

**1b. Look for a publisher URL** with a DOI in the path. Common patterns:
- `nature.com/articles/<DOI-tail>` → DOI is `10.1038/<DOI-tail>`
- `science.org/doi/<DOI>` → DOI is the path segment
- `pubs.acs.org/doi/<DOI>` → DOI is the path segment
- `onlinelibrary.wiley.com/doi/<DOI>` → DOI is the path segment
- `sciencedirect.com/science/article/pii/<PII>` → use Crossref API to resolve PII → DOI
- `link.springer.com/article/<DOI>` → DOI is the path segment

**Look for an arXiv ID or URL** (`2301.11167`, `arxiv.org/abs/2301.11167`). If found, skip the DOI: download `https://arxiv.org/pdf/<id>`, save it as `<id>.pdf`, and go to Step 4.

**1c. Free-form title/author search via Crossref:** If no DOI is extractable from text or URL, run a Crossref bibliographic search:
```bash
curl -s "https://api.crossref.org/works?query.bibliographic=<URL-encoded-context>&rows=3" | \
  python3 -c "import json,sys; d=json.load(sys.stdin); [print(i['DOI'], '-', i.get('title',['?'])[0]) for i in d['message']['items']]"
```
Show the top 3 results to the user with a 1-line note ("I parsed your context as the following candidates — confirm or pick"), and proceed only after confirmation.

**1d. If parsing fails completely**, ask the user once for clarification (DOI or full title). Do NOT pester multiple times — one ask, then proceed or give up.

### Step 2: Resolve output folder with safety check

```python
import os, sys, pathlib
cwd = pathlib.Path(os.getcwd()).resolve()
folder_arg = "<--folder value, or 'papers' if not provided>"
target = (cwd / folder_arg).resolve()

# Safety: target MUST be under cwd
try:
    target.relative_to(cwd)
except ValueError:
    print(f"ERROR: --folder path '{folder_arg}' resolves outside CWD ({cwd}). Refusing.")
    sys.exit(1)

# If --folder was provided and folder doesn't exist, complain
if folder_arg != "papers" and not target.exists():
    print(f"ERROR: --folder '{folder_arg}' does not exist in CWD. Create it first or use default.")
    sys.exit(1)

# Default papers/ — create if missing
target.mkdir(exist_ok=True)
```

The CWD safety check is non-negotiable. Reject `--folder ../foo`, `--folder /tmp/bar`, or anything that resolves outside the current working directory. Print an error and exit cleanly — do not attempt the download.

### Step 3: Cascade retrieval — try paths in order

Stop at the first path that produces a real PDF on disk. Verify each candidate is a real PDF (magic bytes `%PDF`, not HTML) before declaring success.

Output filename convention: `<sanitized-DOI>.pdf` (replace `/` with `_`). Example: DOI `10.1038/s41586-023-06221-2` → filename `10.1038_s41586-023-06221-2.pdf`.

**3a. Direct HTTP:**

Resolve the DOI to its publisher landing page via `https://doi.org/<DOI>` and capture the redirected URL. For known publishers, also construct a direct PDF URL pattern:
- Nature: `https://www.nature.com/articles/<DOI-tail>.pdf`
- BMC / Springer: `https://link.springer.com/content/pdf/<DOI>.pdf`
- Springer Nature Link: same as above

Attempt download with a real Chrome User-Agent:
```bash
curl -sL -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36" \
  -o "<output>" "<pdf-url>" -w "%{http_code} %{size_download}\n"
file "<output>"
```

If `file` reports "PDF document" and size > 50 KB → success, go to Step 4.
If `file` reports "HTML document" or status != 200 → fall through to 3b.

**3b. Unpaywall (open access):** Unpaywall asks for a contact address. Set `UNPAYWALL_EMAIL` to yours; skip this step if it is unset.

```bash
curl -s "https://api.unpaywall.org/v2/<DOI>?email=$UNPAYWALL_EMAIL" | \
  python3 -c "import json,sys; d=json.load(sys.stdin); loc=d.get('best_oa_location') or {}; print(loc.get('url_for_pdf') or '')"
```

If a `url_for_pdf` is returned, download it with the same Mozilla User-Agent. Verify it's a real PDF. If yes → success. If no → fall through.

**3c. Publisher page in a browser (Playwright):**

Navigate Playwright to the publisher landing page (`https://doi.org/<DOI>`). Capture the page snapshot. Look for:
- A `View PDF` button — click it, wait, screenshot, check if a PDF is rendered
- An `<a>` element with `href` ending in `.pdf` — extract that URL, download via curl

If a PDF URL is extractable from the page, download it. Verify. If success → Step 4. If failure → Step 5.

### Step 4: Verify and report

Final verification:
```bash
file "<output>"  # must say "PDF document"
pdftotext "<output>" - 2>/dev/null | head -5  # should produce real text
```

Report to user with the exact path that worked:

```
✓ Downloaded: <output-path>
Path used: <arXiv / direct publisher link / Unpaywall / publisher page>
Size: <bytes>
```

### Step 5: Failure handling — be honest, don't pester

If every path fails, report exactly which paths failed and why. Do NOT loop, do NOT ask the user to "try again," do NOT suggest manual downloads as if the user didn't know that's an option.

Honest failure message template:
```
✗ Could not retrieve this paper.
  - Direct HTTP: <result, e.g., 403>
  - Unpaywall API (OA check): <result, e.g., no_oa_copy>
  - Publisher Playwright: <result, e.g., page_loaded_no_pdf_link>

Likely reason: <best guess, e.g. subscription only>
Manual options: contact the corresponding author via email, or use your institution's interlibrary loan.
```

## Rules

1. **Free-form input is the design.** The skill must parse intent from natural language — DOI patterns, URL patterns, title+author bibliographic search, or vague descriptions. Never refuse input for being "wrong format."
2. **CWD safety is non-negotiable.** Reject any `--folder` value that resolves outside the current working directory. Reject any folder argument that doesn't already exist (with default `papers/` as the exception — that one is auto-created).
3. **One ask, max.** If DOI extraction fails completely, ask the user once for clarification. If they don't respond clearly, give up gracefully.
4. **Verify EVERY downloaded file.** A file with size 5 KB and `file` reporting "HTML document" is NOT a successful download — it's a Cloudflare challenge or paywall page. Reject and fall through.
5. **Open routes only.** Use the copies the publisher, arXiv or an open-access repository serves. Do not try to get around a paywall or CAPTCHA.
6. **Don't pester.** Run the cascade silently; report at the end. No intermediate "trying path 3 now..." chatter unless the user has explicitly asked for verbose mode.
7. **Honest failure.** When all paths fail, list each failure with its specific cause. Don't suggest "try again" or vague fixes.
