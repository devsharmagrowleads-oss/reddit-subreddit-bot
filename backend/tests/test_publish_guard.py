import asyncio
import sys
from unittest import mock

import pytest
from fastapi import HTTPException

# Importing the app builds a database engine, which needs a live driver, and a
# Reddit client. These tests use a fake session and a mocked reddit_service, so
# skip engine creation and stub praw.
with mock.patch("sqlalchemy.ext.asyncio.create_async_engine"), \
        mock.patch.dict(sys.modules, {"praw": mock.MagicMock()}):
    from app.api.endpoints import comments as comments_endpoint
    from app.api.endpoints import posts as posts_endpoint
    from app.models.comment import Comment, CommentStatus
    from app.models.post import Post, PostStatus, PostType


class FakeResult:
    def __init__(self, row):
        self.row = row

    def scalar_one_or_none(self):
        return self.row


class FakeSession:
    def __init__(self, row):
        self.row = row

    async def execute(self, query):
        return FakeResult(self.row)


def test_publishing_posted_post_is_rejected_without_resubmitting():
    post = Post(id=1, title="Example", body="Body", post_type=PostType.TEXT, status=PostStatus.POSTED)
    with mock.patch.object(posts_endpoint, "reddit_service") as reddit:
        with pytest.raises(HTTPException) as exc_info:
            asyncio.run(posts_endpoint.publish_post_now(post_id=1, db=FakeSession(post)))
    assert exc_info.value.status_code == 409
    reddit.submit_text_post.assert_not_called()
    reddit.submit_link_post.assert_not_called()
    assert post.status == PostStatus.POSTED


def test_publishing_posted_comment_is_rejected_without_resubmitting():
    comment = Comment(id=1, body="Reply", target_reddit_post_id="abc123", status=CommentStatus.POSTED)
    with mock.patch.object(comments_endpoint, "reddit_service") as reddit:
        with pytest.raises(HTTPException) as exc_info:
            asyncio.run(comments_endpoint.publish_comment_now(comment_id=1, db=FakeSession(comment)))
    assert exc_info.value.status_code == 409
    reddit.submit_comment.assert_not_called()
    assert comment.status == CommentStatus.POSTED
