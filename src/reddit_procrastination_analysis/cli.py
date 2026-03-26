from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

from .client import RedditClient
from .extract import extract_thread_record
from .oauth import RedditAppCredentials, request_app_token


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="reddit-procrastination",
        description="Collect public Reddit threads for procrastination scenario analysis.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    search_parser = subparsers.add_parser("search", help="Search a subreddit for candidate posts.")
    search_parser.add_argument("--subreddit", required=True)
    search_parser.add_argument("--query", required=True)
    search_parser.add_argument("--limit", type=int, default=25)
    search_parser.add_argument("--sort", default="new")
    search_parser.add_argument("--time-filter", default="all")
    search_parser.add_argument("--after")
    search_parser.add_argument("--output", required=True)

    thread_parser = subparsers.add_parser("thread", help="Fetch one thread and extract OP content.")
    thread_parser.add_argument("--subreddit", required=True)
    thread_parser.add_argument("--post-id", required=True)
    thread_parser.add_argument("--sort", default="new")
    thread_parser.add_argument("--limit", type=int, default=500)
    thread_parser.add_argument("--depth", type=int, default=10)
    thread_parser.add_argument("--output", required=True)

    args = parser.parse_args()
    _load_local_env()
    credentials = _credentials_from_env()
    access_token = request_app_token(credentials)
    client = RedditClient(access_token=access_token, user_agent=credentials.user_agent)

    if args.command == "search":
        payload = client.search_subreddit(
            args.subreddit,
            args.query,
            limit=args.limit,
            sort=args.sort,
            time_filter=args.time_filter,
            after=args.after,
        )
        _write_json(payload, args.output)
        return

    thread_payload = client.fetch_thread(
        args.subreddit,
        args.post_id,
        sort=args.sort,
        limit=args.limit,
        depth=args.depth,
    )
    thread_record = extract_thread_record(thread_payload)
    _write_json(thread_record.to_dict(), args.output)


def _credentials_from_env() -> RedditAppCredentials:
    client_id = os.environ.get("REDDIT_CLIENT_ID")
    client_secret = os.environ.get("REDDIT_CLIENT_SECRET")
    user_agent = os.environ.get("REDDIT_USER_AGENT")
    missing = [
        name
        for name, value in {
            "REDDIT_CLIENT_ID": client_id,
            "REDDIT_CLIENT_SECRET": client_secret,
            "REDDIT_USER_AGENT": user_agent,
        }.items()
        if not value
    ]
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(f"Missing required environment variables: {joined}")
    return RedditAppCredentials(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )


def _load_local_env() -> None:
    env_path = Path(".env")
    if not env_path.exists():
        return

    for raw_line in env_path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def _write_json(payload: dict[str, Any], output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
