---
name: user-tweets
description: Fetch the latest tweets from any X/Twitter user by handle. Takes a username (required) and an optional count (default 5). Uses twitter-cli and your own X session cookies.
---

# user-tweets — Fetch a user's latest tweets

## Arguments

`<username> [count]`

- `username` (required): the @handle without the @. Examples: `trq212`, `TeddyinMedia`, `claudeai`
- `count` (optional): number of tweets to fetch. Default: 5

Examples:
- `/user-tweets trq212` — last 5 tweets
- `/user-tweets TeddyinMedia 10` — last 10 tweets
- `/user-tweets claudeai 3` — last 3 tweets

## Workflow

### Step 1: Parse arguments

Extract `username` from the first argument. Extract `count` from the second argument if provided, otherwise default to 5.

If no username is provided, ask the user for one. Do not guess.

### Step 2: Fetch tweets

Run the script in this skill's folder. Claude Code fills in `${CLAUDE_SKILL_DIR}`; in other agents, use the absolute path of the folder this SKILL.md is in.

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/fetch-tweet.sh" user-posts <username> -n <count> --yaml --full-text
```

If it fails, tell the user what is missing:
- `twitter-cli` must be installed: `python3 -m venv ~/.agent-reach-venv && ~/.agent-reach-venv/bin/pip install twitter-cli`
- The X session cookies `auth_token` and `ct0` must be available, as `TWITTER_AUTH_TOKEN` and `TWITTER_CT0`, as files in `~/.agent-reach/`, or through a local browser that is signed in to x.com. Never ask the user to paste them into the chat.
- The machine must be able to reach x.com.

### Step 3: Present results

For each tweet, show:
- The tweet text (full, not truncated)
- Metrics: likes, retweets, views
- Timestamp (local time)
- If it quotes another tweet, show the quoted text too

Keep the presentation compact. No headers larger than bold. One tweet per block, separated by a blank line.

### Step 4: If user asks to view a specific tweet

If the user says "show me that one" or "expand tweet N" or gives a tweet ID, run:

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/fetch-tweet.sh" tweet <tweet_id> --yaml
```

This fetches the tweet with its full reply thread.

## Rules

- Never fabricate tweet content. Only report what twitter-cli returns.
- The `WARNING twitter_cli.client: Failed to init ClientTransaction` message is benign. Ignore it.
- If twitter-cli returns an auth error, tell the user their cookies may have expired and to re-export from Cookie-Editor.
