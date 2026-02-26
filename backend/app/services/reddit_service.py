import praw
import logging
from typing import Optional, List, Dict, Any
from app.core.config import settings

logger = logging.getLogger(__name__)


class RedditService:
    def __init__(self):
        self._reddit = None

    @property
    def reddit(self) -> praw.Reddit:
        if self._reddit is None:
            self._reddit = praw.Reddit(
                client_id=settings.REDDIT_CLIENT_ID,
                client_secret=settings.REDDIT_CLIENT_SECRET,
                username=settings.REDDIT_USERNAME,
                password=settings.REDDIT_PASSWORD,
                user_agent=settings.REDDIT_USER_AGENT,
            )
        return self._reddit

    @property
    def subreddit(self):
        return self.reddit.subreddit(settings.SUBREDDIT_NAME)

    def submit_text_post(self, title: str, body: str) -> Dict[str, Any]:
        """Submit a text post to the subreddit."""
        try:
            submission = self.subreddit.submit(title=title, selftext=body)
            logger.info(f"Posted text post: {submission.id} - {title}")
            return {
                "reddit_post_id": submission.id,
                "reddit_url": submission.url,
                "success": True,
            }
        except Exception as e:
            logger.error(f"Failed to submit text post: {e}")
            return {"success": False, "error": str(e)}

    def submit_link_post(self, title: str, url: str) -> Dict[str, Any]:
        """Submit a link post to the subreddit."""
        try:
            submission = self.subreddit.submit(title=title, url=url)
            logger.info(f"Posted link post: {submission.id} - {title}")
            return {
                "reddit_post_id": submission.id,
                "reddit_url": submission.url,
                "success": True,
            }
        except Exception as e:
            logger.error(f"Failed to submit link post: {e}")
            return {"success": False, "error": str(e)}

    def submit_comment(self, post_id: str, body: str) -> Dict[str, Any]:
        """Comment on a post in the subreddit."""
        try:
            submission = self.reddit.submission(id=post_id)
            comment = submission.reply(body)
            logger.info(f"Commented on post {post_id}: {comment.id}")
            return {
                "reddit_comment_id": comment.id,
                "success": True,
            }
        except Exception as e:
            logger.error(f"Failed to comment on post {post_id}: {e}")
            return {"success": False, "error": str(e)}

    def get_new_posts(self, limit: int = 25) -> List[Dict[str, Any]]:
        """Fetch new posts from the subreddit."""
        posts = []
        for submission in self.subreddit.new(limit=limit):
            posts.append({
                "id": submission.id,
                "title": submission.title,
                "body": submission.selftext,
                "author": str(submission.author) if submission.author else "[deleted]",
                "url": submission.url,
                "score": submission.score,
                "num_comments": submission.num_comments,
                "created_utc": submission.created_utc,
            })
        return posts

    def get_hot_posts(self, limit: int = 25) -> List[Dict[str, Any]]:
        """Fetch hot/trending posts from the subreddit."""
        posts = []
        for submission in self.subreddit.hot(limit=limit):
            posts.append({
                "id": submission.id,
                "title": submission.title,
                "body": submission.selftext,
                "author": str(submission.author) if submission.author else "[deleted]",
                "score": submission.score,
                "num_comments": submission.num_comments,
                "created_utc": submission.created_utc,
            })
        return posts

    def get_subreddit_stats(self) -> Dict[str, Any]:
        """Get subreddit statistics."""
        sub = self.subreddit
        return {
            "name": sub.display_name,
            "subscribers": sub.subscribers,
            "active_users": sub.accounts_active,
            "description": sub.public_description,
            "created_utc": sub.created_utc,
        }

    def get_posts_needing_replies(self, bot_username: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Find posts that the bot hasn't replied to yet."""
        unreplied = []
        for submission in self.subreddit.new(limit=limit):
            # Skip posts by the bot itself
            if str(submission.author) == bot_username:
                continue

            # Check if bot already commented
            submission.comments.replace_more(limit=0)
            bot_replied = any(
                str(comment.author) == bot_username
                for comment in submission.comments.list()
                if comment.author
            )

            if not bot_replied:
                unreplied.append({
                    "id": submission.id,
                    "title": submission.title,
                    "body": submission.selftext,
                    "author": str(submission.author),
                    "score": submission.score,
                    "num_comments": submission.num_comments,
                    "created_utc": submission.created_utc,
                })
        return unreplied

    def scrape_subreddit(self, subreddit_name: str, sort: str = "hot", limit: int = 10) -> List[Dict[str, Any]]:
        """Scrape posts from another subreddit for content ideas."""
        posts = []
        sub = self.reddit.subreddit(subreddit_name)
        fetcher = getattr(sub, sort, sub.hot)
        for submission in fetcher(limit=limit):
            posts.append({
                "title": submission.title,
                "body": submission.selftext[:500],
                "score": submission.score,
                "num_comments": submission.num_comments,
                "subreddit": subreddit_name,
            })
        return posts


reddit_service = RedditService()
