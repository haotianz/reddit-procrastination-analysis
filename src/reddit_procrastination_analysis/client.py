from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests


API_BASE = "https://oauth.reddit.com"


@dataclass(slots=True)
class RedditClient:
    access_token: str
    user_agent: str
    timeout: int = 30

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        response = requests.get(
            f"{API_BASE}{path}",
            headers={
                "Authorization": f"bearer {self.access_token}",
                "User-Agent": self.user_agent,
            },
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def search_subreddit(
        self,
        subreddit: str,
        query: str,
        *,
        limit: int = 25,
        sort: str = "new",
        time_filter: str = "all",
        after: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "q": query,
            "restrict_sr": "true",
            "limit": min(limit, 100),
            "sort": sort,
            "t": time_filter,
            "type": "link",
        }
        if after:
            params["after"] = after
        return self._get(f"/r/{subreddit}/search", params=params)

    def fetch_thread(
        self,
        subreddit: str,
        article_id: str,
        *,
        sort: str = "new",
        limit: int = 500,
        depth: int = 10,
    ) -> list[Any]:
        params = {
            "sort": sort,
            "limit": limit,
            "depth": depth,
            "raw_json": 1,
        }
        return self._get(f"/r/{subreddit}/comments/{article_id}", params=params)
