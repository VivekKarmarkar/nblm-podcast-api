---
name: audify-eleven
description: Convert a TAGGED narrative (Markdown or TXT, already enriched with eleven_v3 audio tags like [warmly], [excited], [pause], [whispers], [awe]) into a single MP3 via ElevenLabs eleven_v3 + warm narrator voice (Matilda default). Sibling of /audify — same input/output contract, but uses ElevenLabs instead of OpenAI TTS, and expects the input text to already contain inline audio tags. Use when the user says "audify with eleven_v3", "audify-eleven", "make this an emotional mp3", or asks to convert a tagged narrative to ElevenLabs audio. For untagged input that needs both enrichment + audio, use one of the /podcastify-plus skills instead.
---

# audify-eleven — Tagged Narrative → MP3 via ElevenLabs

> **Paths:** `${CLAUDE_SKILL_DIR}` is the folder this SKILL.md is in, and Claude Code fills it in. In other agents, replace it with that folder's absolute path.

The sibling of `/audify`. Same input → output contract (text file → single MP3), but the audio engine is ElevenLabs `eleven_v3` instead of OpenAI's TTS. The key difference is that ElevenLabs v3 supports **inline audio tags** in the prompt itself — `[warmly]`, `[excited]`, `[pause]`, `[whispers]`, `[awe]`, `[sighs]`, `[laughs]`, etc. The input narrative must already contain these tags; this skill does NOT add them (that's an upstream creative step handled by `/podcastify-plus` and siblings).

## When to use

- "audify-eleven X" / "audify with eleven_v3"
- "make this an emotional mp3 with ElevenLabs"
- "convert this tagged narrative to mp3"
- You already have a `.md` / `.txt` file with inline `[tag]` markers and want the audio

For untagged input that needs both tag enrichment AND audio, use `/podcastify-plus` (PDF→tagged+mp3 local), `/podcastify-plus-and-share` (PDF→tagged+mp3+Drive), or `/download-podcastify-plus-and-share` (paper-ref→tagged+mp3+Drive).

## Inputs supported

| Suffix | Handler |
|---|---|
| `.md`, `.markdown` | UTF-8 read + minimal markdown structural strip (tags preserved) |
| `.txt` | UTF-8 read |

PDF input is intentionally NOT supported — ElevenLabs v3 quality depends on hand-crafted tags, which doesn't make sense for raw PDF extraction.

## Standard workflow

```bash
# Dry-run first to confirm chunking + cost (free, no API call)
python3 "${CLAUDE_SKILL_DIR}/scripts/audify_eleven.py" /path/to/tagged.md --dry-run

# Real run — writes /path/to/tagged.mp3
python3 "${CLAUDE_SKILL_DIR}/scripts/audify_eleven.py" /path/to/tagged.md

# Override voice
python3 "${CLAUDE_SKILL_DIR}/scripts/audify_eleven.py" /path/to/tagged.md \
    --voice-id EXAVITQu4vr4xnSDxMaL   # Sarah (closer to OpenAI nova)
```

## CLI reference

```
audify_eleven.py INPUT [-o OUT.mp3] [--voice-id ID] [--model M]
                       [--stability S] [--similarity S] [--style S]
                       [--dry-run]
```

| Flag | Default | Notes |
|---|---|---|
| `-o, --output` | `<input>.mp3` | Output path |
| `--voice-id` | `XrExE9yKIg1WjnnlVkGX` (Matilda) | Library voice ID. Alternatives: `EXAVITQu4vr4xnSDxMaL` (Sarah, nova-analog), `pFZP5JQG7iQjIQuC4Bku` (Lily, British), `9BWtsMINqrJLrRacOk9x` (Aria, expressive) |
| `--model` | `eleven_v3` | The only model that supports audio tags. `eleven_multilingual_v2` works but ignores tags. |
| `--stability` | `0.5` | v3 maps continuous values to discrete modes: ~0.3=Creative (most expressive, hallucination risk), ~0.5=Natural (balanced default), ~0.7=Robust (stable but less tag-responsive) |
| `--similarity` | `0.75` | similarity_boost (0.0–1.0) |
| `--style` | `0.0` | v3's audio tags largely replace this; keep at 0 |
| `--dry-run` | off | Extract + chunk + cost estimate, no API call |

Cost: ~1 credit per character on eleven_v3 (same as multilingual_v2 after the June 2025 price normalization). A 14K-char narrative ≈ 14K credits. ElevenLabs Creator tier ($11/mo, first month) provides ~120K credits/mo → ~8 podcasts.

## Default voice — why Matilda

Matilda (`XrExE9yKIg1WjnnlVkGX`) is the only default-library voice ElevenLabs explicitly tags as "friendly, narration, calm" — middle-aged American female, warm alto, breathy, with natural emphasis shifts that hold up over 16+ minute reads. Best plug-in replacement for OpenAI's `nova` baseline for warm coffee-shop-friend science narration.

## Audio tag taxonomy (eleven_v3)

Tags are **square-bracketed, lowercase, inline**. They apply to the following text until the next tag or end of paragraph. Stackable (e.g., `[happily][shouts]`). Officially documented categories:

- **Emotion:** `[excited]`, `[curious]`, `[warmly]`, `[awe]`, `[sad]`, `[tired]`, `[regretful]`, `[hesitant]`, `[surprised]`, `[reflective]`, `[playful]`, `[serious]`
- **Voice direction:** `[whispers]`, `[shouts]`, `[softly]`, `[loudly]`, `[deadpan]`, `[dramatic]`, `[emphasized]`, `[matter-of-fact]`, `[deliberate]`
- **Pacing:** `[pause]`, `[rushed]`, `[drawn out]` (also use `…` ellipses for in-line pauses)
- **Non-verbal sounds:** `[laughs]`, `[laughs softly]`, `[sighs]`, `[chuckles]`, `[clears throat]`
- **Accents:** `[British accent]`, `[American accent]`, etc.

The tag taxonomy is NOT a closed enum — eleven_v3 interprets plausible bracketed phrases. The official docs invite experimentation.

## Prerequisites

- `ELEVENLABS_API_KEY` env var set (paid plan, Starter or higher — free tier blocks API library voices).
- `elevenlabs` Python SDK ≥2.49 (`pip install --user elevenlabs`).
- `ffmpeg` on PATH.

## How it works (architecture)

```
tagged input → minimal cleanup → chunk (≤4500 chars) → ElevenLabs v3 per chunk
                                                              ↓
                                          ffmpeg concat -c copy → MP3
```

- **Chunking** targets 4500 chars (v3's hard cap is 5000), splitting on paragraph then sentence boundaries.
- **Concat** uses `ffmpeg -f concat -c copy` — stream copy, no re-encode.
- **previous_text / next_text continuity** params are NOT used (v3 rejects them with `unsupported_model` error — only v2-family models accept them). The chunker compensates by splitting on paragraph boundaries where the narrative naturally pauses.
- **VoiceSettings** omits `use_speaker_boost` (also unsupported on v3).

## Gotchas (real-world findings from build-out)

1. **eleven_v3 rejects `previous_text` / `next_text`.** Despite docs suggesting these for prosodic continuity, the v3 endpoint returns HTTP 400 `unsupported_model`. Engine gates these params on `model_id != eleven_v3`.

2. **`use_speaker_boost` not supported on v3.** Don't include it in `VoiceSettings` when calling v3.

3. **Free tier blocks ALL library-voice API calls.** Even with a valid API key, free-tier accounts get HTTP 402 `paid_plan_required`. Verify the user is on Starter or higher.

4. **Tag density.** ~1 tag per 2 sentences (≈1 per 300–400 chars) is the right zone. Denser feels over-directed; sparser undersells the v3 model.

5. **No SSML breaks.** v3 ignores `<break time="..."/>` SSML. Use `[pause]` tag or `…` ellipses for in-line pauses.

## Out of scope

- Tag enrichment (that's `/podcastify-plus` and siblings — distinct concern).
- PDF / session-JSONL input (use `/audify` for those — OpenAI TTS handles untagged input).
- Multi-speaker dialogue (would use Text-to-Dialogue endpoint with 2000-char cap — separate workflow).
- Voice cloning / Voice Designer (use ElevenLabs UI directly).

## Files

- `scripts/audify_eleven.py` — main CLI
