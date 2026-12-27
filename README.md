# Claude Code LM

A paper-to-podcast pipeline that turns a research-paper PDF into a single-host narrative audio episode, with hallucination prevention built into the architecture.

## Overview

Most "AI podcast" tools are black boxes — give them a paper, get back an audio file, hope the contents aren't drifting from what the paper actually says. This project is the opposite: a composable pipeline of [Claude Code](https://claude.com/claude-code) skills where every substantive factual claim in the final narrative is **grounded in a verbatim excerpt** from the source PDF, with the grounding evidence written to disk as part of the build.

The aesthetic target is something like NotebookLM's two-host podcasts, transposed to single-host narration via OpenAI TTS. The accuracy guarantee is something NotebookLM doesn't offer: a per-paper journal file with one indexed YAML entry per claim, each containing the claim, the verbatim PDF excerpt that bears on it, the page citation, and the AI's classification of the evidential relationship (supports / contradicts / partially_supports / silent).

This repo holds the **installable plugin**, plus the specification, intermediate artifacts and worked examples behind it.

## Install

The skills depend on each other, so they ship together as one plugin:

```bash
npx plugins add VivekKarmarkar/nblm-podcast-api
```

Or with Claude Code's own commands:

```bash
claude plugin marketplace add VivekKarmarkar/nblm-podcast-api
claude plugin install claudecodelm@claudecodelm
```

Then ask for `/claudecodelm:podcastify-plus paper.pdf`.

For agents that take skills but not plugins, use [skills.sh](https://skills.sh). Keep the `--skill '*'`, because picking skills one by one can leave out something they need:

```bash
npx skills add VivekKarmarkar/nblm-podcast-api --skill '*'
```

Both `npx` commands also install the six [Tweet Skills](plugins/tweet-skills/README.md), a separate small plugin kept in this repository. They need no API key, but reading posts needs a signed-in X account. The Claude Code commands above install the podcast plugin alone.

### Which skill needs which skill, and which key

| Skill | What it does | Other skills it needs | Keys and accounts |
|---|---|---|---|
| `podcastify` | PDF to podcast, OpenAI voice | `find-evidence-in-paper`, `audify` | `OPENAI_API_KEY` |
| `podcastify-plus` | PDF to podcast, ElevenLabs voice with emotion tags | `find-evidence-in-paper`, `audify-eleven`, `podcastify` (example files) | `ELEVENLABS_API_KEY` |
| `podcastify-modified` | Your own narrative and its PDF to podcast, ElevenLabs voice | `find-evidence-in-paper`, `audify-eleven` | `ELEVENLABS_API_KEY` |
| `podcastify-and-share` | `podcastify`, then share on Drive | `find-evidence-in-paper`, `audify`, `podcastify` (example files) | `OPENAI_API_KEY`, Google sign-in |
| `podcastify-plus-and-share` | `podcastify-plus`, then share on Drive | `find-evidence-in-paper`, `audify-eleven`, `podcastify` (example files) | `ELEVENLABS_API_KEY`, Google sign-in |
| `podcastify-modified-and-share` | `podcastify-modified`, then share on Drive | `find-evidence-in-paper`, `audify-eleven`, `upload-and-share` | `ELEVENLABS_API_KEY`, Google sign-in |
| `download-podcastify-and-share` | From a DOI, title or link, through to Drive | `paper-download-hack`, and all that `podcastify-and-share` needs | `OPENAI_API_KEY`, Google sign-in |
| `download-podcastify-plus-and-share` | The same, with the ElevenLabs voice | `paper-download-hack`, and all that `podcastify-plus-and-share` needs | `ELEVENLABS_API_KEY`, Google sign-in |
| `audify` | Any document to MP3, OpenAI voice | none | `OPENAI_API_KEY` |
| `audify-eleven` | Tagged text to MP3, ElevenLabs voice | none | `ELEVENLABS_API_KEY` |
| `find-evidence-in-paper` | Finds the passage that supports or contradicts a claim | none | none |
| `ask-question-about-paper` | Answers a question with the paper's own words | none | none |
| `text-to-highlight-in-paper`, `content-to-highlight-in-paper` | Finds a passage from a loose description | none | none |
| `paper-download-hack` | Reference to PDF: arXiv, publisher links, Unpaywall | none | optional `UNPAYWALL_EMAIL` |
| `upload`, `share` | Puts a file on Drive; shares a Drive file | none | Google sign-in |
| `upload-and-share` | Both in one step | builds on `upload` and `share` | Google sign-in |

`PODCAST_SHARE_EMAIL` is an optional default recipient for every podcast skill that ends in `-and-share`.

### Set up your keys

Copy [`.env.example`](.env.example) to `.env` and fill in only what you need:

```bash
OPENAI_API_KEY=         # OpenAI voice
ELEVENLABS_API_KEY=     # ElevenLabs voice, paid plan (Starter or higher)
PODCAST_SHARE_EMAIL=    # optional
UNPAYWALL_EMAIL=        # optional
```

The skills read these from the environment and do not open `.env` themselves, so load it before you start your agent:

```bash
set -a; source .env; set +a
```

Google Drive uses a sign-in instead of a key. Install the `gws` command line (`npm install -g @googleworkspace/cli`), then run `gws auth login -s drive`. Its [readme](https://github.com/googleworkspace/cli) covers the one-time Google Cloud setup.

### Set up your machine

- `pdftotext` and `pdfinfo`: `apt install poppler-utils` or `brew install poppler`
- `ffmpeg`: `apt install ffmpeg` or `brew install ffmpeg`
- Python 3 with `pip install pyyaml openai elevenlabs` (`openai` only for the OpenAI voice, `elevenlabs` only for ElevenLabs)
- Playwright, only if `paper-download-hack` has to open a publisher page

Installing the plugin needs no keys. Making audio is billed to your own OpenAI or ElevenLabs account.

### For agents

1. Install the whole plugin. The skills find each other by folder, so a partial install breaks the podcast skills.
2. Pick the skill from the table, then check that its keys are set and its commands are on the path before you start.
3. If a key is missing, tell the user which one and stop. Never print a key or write it to a file that git tracks.
4. A podcast run writes its files to the current folder and ends with `podcast.mp3`. Start each paper in its own empty folder.

## Project showcase — website + explainer videos

A single-page **project-showcase site** lives in `claudecodelm-website/` and is live at [vivekkarmarkar.vercel.app/claude-code-lm](https://vivekkarmarkar.vercel.app/claude-code-lm). It walks the project's story — the abstraction ladder, the post-pivot architecture as an interactive animated diagram, and the voice→spec→`/goal` design philosophy — and embeds the Nakamura–Uhlmann *-plus* podcast alongside three explainer videos:

- **Demo** (~1 min) — the product demo: https://youtu.be/Q_IQ2MiEk_g
- **Architecture explainer** (~2 min) — a narrated walkthrough of the pipeline: https://youtu.be/WaYVJCHWjaI
- **Comprehensive walkthrough** (~3 min) — demo + architecture stitched into one tour: https://youtu.be/xfFaYYOpf0k

The video source files live under `project-explainer-videos/` (not tracked in git — large binaries).

## The pipeline (7 phases)

| Phase | What happens | Load-bearing skill |
|---|---|---|
| 0 | Download the paper PDF | `paper-download-hack` (direct link → Unpaywall → publisher page) |
| 1 | Section discovery + per-section explanations | parallel agent swarm |
| 2 | Synthesize per-section explanations into one story draft | one synthesizer agent |
| 3 | Refine into a hook + 6-beat narrative arc | Claude orchestrator |
| 4 | Hallucination check — generate verification questions, ground each against the PDF | `find-evidence-in-paper`, `ask-question-about-paper` |
| 5 | Convert verified narrative to MP3 | `audify` (OpenAI TTS) |
| 6 | Deliver | `upload-and-share` (Google Drive) — optional, often handled as a separate composition |

The "delight brief" applied to all prose-generating phases: target 12–14 min audio, zero direct quotes (conversational paraphrase only), zero math notation, second-person address, sensory hooks, surprise-callouts, no academic register, technical terms either avoided or introduced with analogies the way `mode` is introduced with guitar / wineglass / drum examples.

## What's in this repo

```
.claude-plugin/marketplace.json     Lists the plugin, for the install commands
plugins/claudecodelm/               The plugin
  .claude-plugin/plugin.json
  skills/<name>/                    One folder per skill: SKILL.md, scripts, helpers
  skills/podcastify/references/     Worked examples that the podcast skills read
plugins/tweet-skills/               A second, separate plugin: skills for reading and writing posts on X
.env.example                        The keys, and which skills use them

runs/<paper>/                       Seven complete runs, one folder per paper
section_explanations/, draft_story.md, narrative_refined.md,
hallucination_audit.md, narrative_final.md, reconstruction/
                                    The reference run (Bouman et al., CVPR 2022)
problem_statement_podcast_from_scratch.md
                                    The build spec, for making the pipeline from scratch
CLAUDE.md                           Rules for working on this repository
docs/                               How the project got here: research, decisions, roadmaps
claudecodelm-website/               The original showcase page and its section notes
claude-design-demo-video/           Source of the demo video
```

The actual paper PDFs, the per-page raw text files, and the generated MP3s are deliberately **not** tracked in git (see `.gitignore`) — papers are copyright-sensitive, MP3s are large binary artifacts, and the per-page raw text is essentially the full paper text in plain form.

## The worked examples

The repo contains complete pipeline runs against **six** papers, exercising every part of the architecture.

**Reference run (root-level artifacts):** Berthy T. Feng, Alexander C. Ogren, Chiara Daraio, Katherine L. Bouman, *"Visual Vibration Tomography: Estimating Interior Material Properties from Monocular Video"* (CVPR 2022, DOI [10.1109/cvpr52688.2022.01575](https://doi.org/10.1109/cvpr52688.2022.01575)). This is the canonical run, iterated through v1 → v4.

**Multi-paper parallel run (per-paper subdirectories under `runs/`):** Five more papers, spanning pure math, applied physics, ML, and AI philosophy, run as 5 background agents in genuine parallel via a single-message dispatch:

| Run dir | Paper |
|---|---|
| `runs/mishra_neural_inverse_operator/` | Molinaro/Yang/Engquist/Mishra — Neural Inverse Operators for Solving PDE Inverse Problems (arXiv 2301.11167) |
| `runs/nakamura_ulm_inverse_elasticity/` | Nakamura-Uhlmann — Global uniqueness for an inverse boundary problem arising in elasticity (1994 Inventiones) |
| `runs/tao_ai_in_this_age/` | Terence Tao — Mathematical methods and human thought in the age of AI (arXiv 2603.26524) |
| `runs/karniadakis_pinn/` | Raissi/Perdikaris/Karniadakis — Physics Informed Deep Learning Part I (arXiv 1711.10561) |
| `runs/lecun_2022_path_autonomous_machine_intelligence/` | Yann LeCun — A Path Towards Autonomous Machine Intelligence (OpenReview, June 2022) |

For any of the runs, walk the artifacts in this order to retrace:

1. `problem_statement_podcast_from_scratch.md` (root) — the spec the run was fired against
2. `section_explanations/` — what Phase 1 produced
3. `draft_story.md` — Phase 2 synthesis
4. `narrative_refined.md` — Phase 3 refinement
5. `reconstruction/<paper-stem>/find-evidence-in-paper_<paper-stem>.md` — **the load-bearing audit trail**, an indexed YAML journal
6. `hallucination_audit.md` — how the audit consumed the journal to produce corrections
7. `narrative_final.md` — the narrative actually narrated in the podcast

MP3s are not tracked in git (binary, large, easier to regenerate than to version). The Drive links for the share-variant podcasts are in `docs/papers_to_sample_and_dogfood.md`.

## Hallucination prevention, concretely

The core architectural claim is that hallucination is not a hand-waving aspiration — it's prevented by a build step that writes its own audit trail to disk.

Phase 4 runs the `find-evidence-in-paper` skill (or its sibling `ask-question-about-paper`) once per substantive claim in the narrative. Each invocation:

1. Reads the per-page raw text of the PDF (`reconstruction/<stem>/<stem>_page{N}_raw.txt`)
2. Searches for the verbatim passage that bears on the claim
3. Classifies the evidential relationship: **supports** / **contradicts** / **partially_supports** / **silent**
4. Appends one indexed YAML entry to `reconstruction/<stem>/find-evidence-in-paper_<stem>.md`

Each entry contains the claim, the verbatim excerpt, the page number, the section, surrounding context, and the AI commentary explaining the evidential relationship. The journal is append-only and human-auditable.

If the claim is `contradicted` or `silent` (paper does not address it), the narrative is corrected using the verbatim excerpt as the ground truth. The audit document (`hallucination_audit.md`) records every correction made, so the final narrative's relationship to the paper is traceable end-to-end.

Across all 8 OpenAI-baseline runs (6 original + Bouman VSWE smoke test + FNO Phase 2 baseline): **~168 journal entries**, **5 corrections** applied, **0 outright hallucinations**. ~3% correction rate. For the reference Bouman VVT run alone: 17 entries, 16 supports + 1 partially_supports (the overgeneralization documented in `hallucination_audit.md`).

## Status

**Working, validated across 8 papers end-to-end, and now with an ElevenLabs-enhanced sibling track.** The reference Bouman VVT run was iterated v1 → v4 to tune the delight brief; the subsequent multi-paper parallel run shipped 5 more papers (Mishra, Tao, Nakamura-Uhlmann, Karniadakis, LeCun) using the v4-tuned brief in a single ~17 minute wall-clock parallel dispatch. Bouman VSWE was added as the smoke test of `/download-podcastify-and-share`. FNO (Li et al. ICLR 2021) was added as the Phase 2 manual ElevenLabs experimentation. The autonomous-background-agent architecture and the information-expert principle for upload-and-share were validated; the background-agent feasibility gate for ElevenLabs autonomy was also empirically passed.

Audio quality at voice `nova` + `audify --speed 0.85` lands consistently at 16–17 min per podcast. Content + pacing now match or beat NotebookLM in places — see e.g. the Mishra/N-to-D operator explanation that grounded the abstract operator-in / operator-out architecture as the physical "apply forces and watch displacements on the boundary" mapping.

**The ElevenLabs upgrade path has shipped.** Four new globally-available skills (`/audify-eleven`, `/podcastify-plus`, `/podcastify-plus-and-share`, `/download-podcastify-plus-and-share`) mirror the original audify + podcastify trio but use ElevenLabs `eleven_v3` with Matilda voice + inline audio tags (`[warmly]`, `[excited]`, `[awe]`, `[whispers]`, `[sighs]`, etc.) for emotional regulation. The existing 4 skills (`audify`, `podcastify`, `podcastify-and-share`, `download-podcastify-and-share`) remain untouched as the OpenAI-TTS baseline. See `docs/podcastify-plus-with-eleven-labs.md` for the build roadmap and `runs/fno_li2020/narrative_v3_tagged.md` for the reference hand-crafted tagged-narrative format. Nakamura-Uhlmann was used as the Phase 5 smoke test of the shipped `/podcastify-plus-and-share` skill — 53 tags, 16:06 enhanced mp3, baseline preserved in parent dir.

Shipped via the `docs/podcastify-plus-with-eleven-labs.md` roadmap (all 6 phases complete, 2026-05-24):
- ✅ Phase 1 ElevenLabs capability research (5 parallel lanes, official MCP confirmed, v3 tag taxonomy documented)
- ✅ Phase 2 FNO manual experimentation (baseline + hand-tagged + enhanced)
- ✅ Phase 3 background-agent feasibility gate (passed empirically on 700-char test narrative)
- ✅ Phase 4 4 -plus skills shipped (audify-eleven + 3 podcastify-plus variants)
- ✅ Phase 5 Nakamura-Uhlmann smoke test of `/podcastify-plus-and-share`
- ✅ Phase 6 closing sequence (sync-os + gitcommit + gitpush)

*No longer high-priority:* the originally-planned empirical-style-extraction project in `docs/notebooklm_audio_data_driven_learning.md` — current quality already matches/beats NotebookLM in places, so transcribing NotebookLM episodes to learn its style isn't the right next investment.

## Reproducing the pipeline

The quickest way is to install the plugin above. To rebuild the pipeline from its spec instead, you also need `swarm` and `new-md` from [claude-code-os](https://github.com/VivekKarmarkar/claude-code-os).

Fire the pipeline against a paper by giving the spec file to Claude Code as a `/goal` and letting the autonomous background agent in `problem_statement_podcast_from_scratch.md` run it.

## License

No license declared. This is a personal research-engineering experiment; reach out before reusing.

## Author

[Vivek Karmarkar](https://github.com/VivekKarmarkar). Built collaboratively with Claude (Opus 4.7, 1M context) over iterative sessions on 2026-05-23/24, with the ElevenLabs-enhanced sibling track added on 2026-05-24.
