# Tweet Skills

Skills that read, filter and summarize posts from X, and draft new ones. They call each other, so they ship together as one plugin.

| Skill | What it does | Other skills it needs | What it needs to run |
|---|---|---|---|
| `cc-team-summarized-tweets` | Plain-English briefing of what the Claude Code team posted | `cc-team-tweets`, which needs `user-tweets`; its style rules come from `write-like-katie` | X session cookies |
| `cc-team-tweets` | The same posts, filtered but not rewritten | `user-tweets` | X session cookies |
| `tyler-tweets` | Summary of @belltyler's latest 20 posts | `user-tweets`, `write-like-katie` | X session cookies |
| `user-tweets` | Latest posts from any handle | none | X session cookies, `twitter-cli` |
| `write-like-katie` | Writing style guide | none | nothing |
| `tweet` | Drafts a post and publishes it once you approve | none | Claude in Chrome, signed in to X |

None of them takes an API key. The four reading skills use the `auth_token` and `ct0` cookies of a signed-in X account. Those two cookies give full access to the account, so treat them like a password.

## Install

This installs the Tweet Skills plugin together with the podcast plugin from the same repository:

```bash
npx plugins add VivekKarmarkar/nblm-podcast-api
```

For the Tweet Skills plugin alone, use Claude Code's own commands:

```bash
claude plugin marketplace add VivekKarmarkar/nblm-podcast-api
claude plugin install tweet-skills@claudecodelm
```

For agents that take skills but not plugins:

```bash
npx skills add VivekKarmarkar/nblm-podcast-api --skill user-tweets cc-team-tweets cc-team-summarized-tweets tyler-tweets tweet write-like-katie
```

Then ask for `/tweet-skills:cc-team-summarized-tweets`.

## Set up

```bash
python3 -m venv ~/.agent-reach-venv
~/.agent-reach-venv/bin/pip install twitter-cli
```

Then set `TWITTER_AUTH_TOKEN` and `TWITTER_CT0` in your environment, or sign in to x.com in a browser on the same machine.
