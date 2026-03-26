# Reddit Procrastination Analysis

Read-only tooling for collecting public Reddit threads where people describe their own procrastination scenarios, then separating:

- original post text
- supplemental comments written by the original poster
- replies written by the original poster to other users

The intended use is qualitative review and aggregate analysis of procrastination situations such as studying, writing, paperwork, phone calls, chores, and scheduling.

## Scope

- Read-only access to public Reddit content
- No posting, commenting, voting, messaging, or moderation actions
- No AI/ML training on Reddit content
- Built as an external workflow, not a Devvit app

## Features

- App-only OAuth token flow for Reddit Data API access
- Subreddit search for candidate threads
- Thread fetch for a submission plus comment tree
- Extraction of OP-authored top-level follow-ups and replies to other users
- JSON output suitable for later analysis

## Project Layout

```text
src/reddit_procrastination_analysis/
  cli.py
  client.py
  extract.py
  oauth.py
```

## Quick Start

1. Create a Reddit app and get approved for Data API access.
2. Copy `.env.example` to `.env` and fill in your credentials.
3. Create a virtual environment and install the package:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

4. Search for candidate threads:

```bash
reddit-procrastination search \
  --subreddit productivity \
  --query "procrastinating OR procrastination OR \"can't make myself\"" \
  --limit 25 \
  --output data/productivity-search.json
```

5. Fetch one thread and extract OP contributions:

```bash
reddit-procrastination thread \
  --subreddit productivity \
  --post-id abc123 \
  --output data/abc123-thread.json
```

## Environment

The CLI reads credentials from environment variables or a local `.env` file:

```bash
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
REDDIT_USER_AGENT=script:reddit-procrastination-analysis:v0.1 (by /u/your_username)
```

## Notes

- Respect Reddit rate limits and approval terms.
- Re-check and remove deleted content in downstream storage as required by Reddit policy.
- Prefer productivity and study-related subreddits unless you have an approved reason to analyze more sensitive communities.
