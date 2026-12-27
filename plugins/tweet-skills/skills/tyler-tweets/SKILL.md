---
name: tyler-tweets
description: Fetch the latest 20 tweets from @belltyler, dedup them, and summarize in simple English using the write-like-katie style (problem-first, physically grounded, no hype). Use when the user says "tyler tweets", "what's Tyler saying", "belltyler tweets", or invokes /tyler-tweets.
---

# tyler-tweets — Tyler's latest, deduped and summarized

## Workflow

### Step 1: Fetch tweets

Invoke the `user-tweets` skill with arguments `belltyler 20`.

### Step 2: Dedup

Remove duplicate tweets from the results. Duplicates include:
- Exact text matches
- Retweets of the same original tweet
- Quote-tweets that quote the same source with identical commentary

Keep the earliest instance of each.

### Step 3: Summarize

Using the `write-like-katie` style (loaded via the skill), rewrite the deduped tweets as a single cohesive summary in simple English. The summary should:
- Lead with what Tyler is focused on or talking about right now (the observable pattern)
- Group related tweets into themes rather than listing them one by one
- Use plain language — no Twitter jargon, no engagement metrics, no hashtags
- Calibrate significance with specifics, not hype adjectives
- Keep it to 2-4 short paragraphs

### Step 4: Present

Deliver the summary directly. After the summary, list the tweet count: "Based on N unique tweets (of 20 fetched)."
