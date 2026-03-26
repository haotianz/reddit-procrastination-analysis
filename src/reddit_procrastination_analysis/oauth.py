from __future__ import annotations

from dataclasses import dataclass

import requests


TOKEN_URL = "https://www.reddit.com/api/v1/access_token"


@dataclass(slots=True)
class RedditAppCredentials:
    client_id: str
    client_secret: str
    user_agent: str


def request_app_token(credentials: RedditAppCredentials, timeout: int = 30) -> str:
    response = requests.post(
        TOKEN_URL,
        auth=(credentials.client_id, credentials.client_secret),
        headers={"User-Agent": credentials.user_agent},
        data={"grant_type": "client_credentials"},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    return payload["access_token"]
