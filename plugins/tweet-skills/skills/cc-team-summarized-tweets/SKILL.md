---
name: cc-team-summarized-tweets
description: Run cc-team-tweets, then rewrite what survived into a short, plain, engaging summary a human actually wants to read. No changelog gatekeeping — if the team tweeted it, it matters. No desktop app updates. No orphaned context. Draws on write-like-katie for clean prose.
---

# cc-team-summarized-tweets — What the Claude Code team said, plainly

## Arguments

None.

## Workflow

### Step 1: Run the upstream skill

Invoke `/cc-team-tweets`. It fetches, deduplicates, strips marketing, and returns only genuinely novel updates from the five Claude Code team accounts.

If it returns "Nothing new from the Claude Code team this round," report that and stop.

### Step 2: Drop desktop-app-only updates

From what `/cc-team-tweets` returned, remove any tweet that is exclusively about Claude Desktop, the mobile app, or Claude.ai web — unless it also affects Claude Code (the CLI / terminal tool). If a tweet mentions both, keep it but note only the Claude Code part.

### Step 3: Drop orphaned context

Remove any tweet that cannot be understood on its own. If it is a reply mid-thread and the parent is not in the set, and the tweet alone does not make sense, drop it. Do not chase parent tweets. The reader should not have to wonder "what is this responding to."

### Step 4: Write the summary

For each surviving tweet, write a short entry. The writing follows these rules drawn from the write-like-katie skill:

**Structure per entry:**
- One bolded sentence that states the fact. Lead with the observable thing, not the method. ("Claude Code now loads mods from the skills directory at startup" not "A new plugin loading mechanism was shipped.")
- One or two sentences of context: why this matters, what it changes for someone using Claude Code today. Use given-new chaining — each sentence picks up where the last left off.
- Attribution in parentheses at the end: (@handle, date).

**Style rules:**
- Plain English. Short sentences. One idea per sentence.
- No hype adjectives (novel, powerful, seamless, exciting). Let the fact carry the weight.
- No "here's why this matters" or "let's dive in" or any framing preamble.
- If the tweet gives a concrete example or tip, include it — concrete beats abstract.
- If the tweet states a trade-off or design opinion, state both sides, not just the conclusion.
- Calibrate significance with specifics and first-ness, not excitement. ("This is the first time mods can draw persistent UI" not "This is a game-changing update.")
- If a limitation is mentioned, state it flatly. Do not soften.

**What NOT to filter on:**
- Do NOT check the official changelog. A tweet qualifies on its own. The team member tweeted it; that is enough. It may not be in the changelog. It may be in the changelog. Neither matters. The reader cannot humanly read the changelog, so this summary replaces that.
- Do NOT require that something be "new to you." If it is new to the reader, it qualifies.

### Step 5: Assemble the briefing

If more than one entry survived, group by theme if a natural grouping exists (e.g., two tweets about the same feature from different people). Otherwise list in reverse chronological order.

Open with one sentence stating how many updates and the date range. No title, no headers, no numbered list. Just flowing short paragraphs, one per entry, separated by blank lines.

Close with the funnel line from cc-team-tweets: "X tweets fetched → Y after dedup → Z after marketing filter → N genuinely novel → M in this summary."

### Step 6: If nothing survives steps 2-3

If cc-team-tweets returned results but steps 2 and 3 removed everything, say: "The team tweeted N things this round, but they were all desktop-app-only or lacked enough context to summarize. Nothing for Claude Code CLI users this time." Do not pad.

## Rules

- This skill composes `/cc-team-tweets`. If that skill fails, surface the error and stop.
- The answer can be empty. Do not lower the bar.
- No orphaned tweets. No desktop-only updates. No hype. No filler.
- The summary should be something you'd actually want to read at the start of your day. If it is not, it is too long or too vague.
