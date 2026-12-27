---
name: cc-team-tweets
description: Fetch recent tweets from the Claude Code team (bcherny, trq212, lydiahallie, amorriscode, adocomplete), strip duplicates and marketing, surface only genuinely useful novel Claude Code updates. The answer can be none.
---

# cc-team-tweets — What's actually new from the Claude Code team

## Arguments

None. This skill takes no arguments.

## Workflow

### Step 1: Fetch tweets from all five accounts

Run `/user-tweets` with count 20 on each of these handles, in parallel where possible:

- `bcherny`
- `trq212`
- `lydiahallie`
- `amorriscode`
- `adocomplete`

Collect all results.

### Step 2: Deduplicate

Remove duplicates by tweet ID. Also remove near-duplicates: if two tweets from different accounts quote or retweet the same original, keep only one (prefer the one with more context or commentary; if equal, keep the earlier one).

### Step 3: Filter out marketing

Remove any tweet that is primarily marketing, promotion, or hype. Specifically remove:

- Launch announcements that say "we shipped X" or "X is now available" without explaining what changed or how it works
- Engagement-farming threads ("here are 10 things you didn't know about Claude Code")
- Retweets of @claudeai or @AnthropicAI official announcements with no added substance
- "Check out this demo" or "look what Claude can do" showcase posts
- Hiring posts, event promos, partner announcements

Keep:

- Technical explanations of how something works
- Architecture decisions and their reasoning
- Tips that reveal non-obvious behavior or flags
- Bug acknowledgments or workaround advice
- Replies in threads where they answer a real technical question
- Opinions on design trade-offs (like MCPs vs CLIs, sandboxes, tool calling patterns)

### Step 4: Filter for genuinely novel updates

From what remains, keep only tweets that tell the reader something they would not already know from reading the Claude Code docs or changelog. A tweet qualifies if it:

- Reveals a capability, flag, or behavior not yet in the docs
- Explains a design decision that helps you use the tool differently
- Acknowledges a limitation or upcoming change
- Gives a concrete technical opinion that changes how you'd build something
- Describes an internal architectural choice with practical consequences

A tweet does NOT qualify if it:

- Restates what the docs already say
- Is a personal opinion unrelated to Claude Code
- Is about AI/LLMs in general without Claude Code specifics
- Is social chatter, jokes, or lifestyle content

### Step 5: Report

If tweets survived all three filters, present them:

For each tweet, show:
- **Who** (@handle)
- **When** (local time)
- **What they said** (full text)
- **Why it matters** (one sentence: what this tells you that you didn't know)
- Metrics (likes, views) in parentheses

If nothing survived the filters, say so plainly: "Nothing new from the Claude Code team this round." Do not pad with consolation content.

### Step 6: Summary line

End with one line: "X tweets fetched → Y after dedup → Z after marketing filter → N genuinely novel." This shows the funnel.

## Rules

- The answer can be none. Do not lower the bar to avoid an empty result.
- Do not editorialize beyond the one-sentence "why it matters." The tweet speaks for itself.
- If a tweet is ambiguous (could be marketing or could be substantive), err toward keeping it and note the ambiguity.
- This skill composes `/user-tweets`. If `/user-tweets` fails (missing venv, expired cookies), surface that error and stop.
