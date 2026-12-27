#!/usr/bin/env bash
# Runs twitter-cli with the X session cookies from the environment, or from ~/.agent-reach.
set -euo pipefail
VENV="${AGENT_REACH_VENV:-$HOME/.agent-reach-venv}"
CREDS="$HOME/.agent-reach"
if [ -z "${TWITTER_AUTH_TOKEN:-}" ] && [ -r "$CREDS/twitter_auth_token" ]; then
  TWITTER_AUTH_TOKEN="$(cat "$CREDS/twitter_auth_token")"; export TWITTER_AUTH_TOKEN
fi
if [ -z "${TWITTER_CT0:-}" ] && [ -r "$CREDS/twitter_ct0" ]; then
  TWITTER_CT0="$(cat "$CREDS/twitter_ct0")"; export TWITTER_CT0
fi
if [ -x "$VENV/bin/twitter" ]; then exec "$VENV/bin/twitter" "$@"; fi
if command -v twitter >/dev/null 2>&1; then exec twitter "$@"; fi
echo "twitter-cli is not installed. Run: python3 -m venv '$VENV' && '$VENV/bin/pip' install twitter-cli" >&2
exit 127
