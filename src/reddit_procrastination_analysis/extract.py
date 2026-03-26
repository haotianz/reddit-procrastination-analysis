from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(slots=True)
class OPComment:
    comment_id: str
    parent_id: str
    parent_author: str | None
    body: str
    score: int | None
    created_utc: float | None
    permalink: str | None


@dataclass(slots=True)
class ThreadRecord:
    post_id: str
    subreddit: str
    title: str
    selftext: str
    author: str | None
    permalink: str | None
    created_utc: float | None
    num_comments: int | None
    op_top_level_comments: list[OPComment]
    op_replies_to_others: list[OPComment]

    def to_dict(self) -> dict[str, Any]:
        return {
            "post_id": self.post_id,
            "subreddit": self.subreddit,
            "title": self.title,
            "selftext": self.selftext,
            "author": self.author,
            "permalink": self.permalink,
            "created_utc": self.created_utc,
            "num_comments": self.num_comments,
            "op_top_level_comments": [asdict(item) for item in self.op_top_level_comments],
            "op_replies_to_others": [asdict(item) for item in self.op_replies_to_others],
        }


def extract_thread_record(thread_payload: list[Any]) -> ThreadRecord:
    if len(thread_payload) < 2:
        raise ValueError("Unexpected thread payload shape.")

    post_listing = thread_payload[0]["data"]["children"]
    comment_listing = thread_payload[1]["data"]["children"]
    if not post_listing:
        raise ValueError("Thread payload does not contain a submission.")

    submission = post_listing[0]["data"]
    op_author = submission.get("author")

    comments_by_id: dict[str, dict[str, Any]] = {}
    flattened_comments: list[dict[str, Any]] = []
    _walk_comment_listing(comment_listing, flattened_comments, comments_by_id)

    op_top_level_comments: list[OPComment] = []
    op_replies_to_others: list[OPComment] = []
    post_parent_id = f"t3_{submission['id']}"

    for comment in flattened_comments:
        if comment.get("author") != op_author:
            continue

        parent_id = comment.get("parent_id", "")
        parent_author = None
        if parent_id.startswith("t1_"):
            parent_author = comments_by_id.get(parent_id[3:], {}).get("author")

        record = OPComment(
            comment_id=comment["id"],
            parent_id=parent_id,
            parent_author=parent_author,
            body=comment.get("body", ""),
            score=comment.get("score"),
            created_utc=comment.get("created_utc"),
            permalink=comment.get("permalink"),
        )

        if parent_id == post_parent_id:
            op_top_level_comments.append(record)
        elif parent_author != op_author:
            op_replies_to_others.append(record)

    return ThreadRecord(
        post_id=submission["id"],
        subreddit=submission["subreddit"],
        title=submission.get("title", ""),
        selftext=submission.get("selftext", ""),
        author=op_author,
        permalink=submission.get("permalink"),
        created_utc=submission.get("created_utc"),
        num_comments=submission.get("num_comments"),
        op_top_level_comments=op_top_level_comments,
        op_replies_to_others=op_replies_to_others,
    )


def _walk_comment_listing(
    listing: list[dict[str, Any]],
    flattened_comments: list[dict[str, Any]],
    comments_by_id: dict[str, dict[str, Any]],
) -> None:
    for child in listing:
        if child.get("kind") != "t1":
            continue

        comment = child["data"]
        flattened_comments.append(comment)
        comments_by_id[comment["id"]] = comment

        replies = comment.get("replies")
        if isinstance(replies, dict):
            nested = replies.get("data", {}).get("children", [])
            _walk_comment_listing(nested, flattened_comments, comments_by_id)
