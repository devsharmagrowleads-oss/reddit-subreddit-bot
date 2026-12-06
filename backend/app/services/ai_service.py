import anthropic
import json
import logging
from typing import Optional, List, Dict
from app.core.config import settings

logger = logging.getLogger(__name__)


def parse_post_list(text: str) -> List[Dict[str, str]]:
    """Extract the JSON array of posts from a model reply.

    Entries that are not objects with non-empty string "title" and "body"
    are dropped, so one malformed item cannot fail the whole batch.
    """
    start = text.find("[")
    end = text.rfind("]") + 1
    if start == -1 or end <= start:
        return []
    items = json.loads(text[start:end])
    if not isinstance(items, list):
        return []

    posts = []
    for item in items:
        if (
            isinstance(item, dict)
            and isinstance(item.get("title"), str)
            and item["title"].strip()
            and isinstance(item.get("body"), str)
            and item["body"].strip()
        ):
            posts.append(item)
        else:
            logger.warning(f"Skipping malformed AI post entry: {item!r:.200}")
    return posts


class AIService:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "claude-sonnet-4-6"

    def generate_post(
        self,
        topic: str,
        post_type: str = "text",
        tone: str = "helpful and engaging",
        subreddit_context: str = "",
        examples: Optional[List[str]] = None,
    ) -> Dict[str, str]:
        """Generate a Reddit post using Claude."""
        examples_text = ""
        if examples:
            examples_text = "\n\nHere are some examples of popular posts in this community:\n" + "\n".join(
                f"- {ex}" for ex in examples[:5]
            )

        prompt = f"""You are a community leader and expert in the Marketing/Growth niche running a subreddit.

Generate a Reddit post about: {topic}
Post type: {post_type}
Tone: {tone}
{f"Subreddit context: {subreddit_context}" if subreddit_context else ""}
{examples_text}

Requirements:
- Write naturally, like a real Reddit user (not corporate or overly polished)
- Be genuinely helpful and insightful
- Encourage discussion
- NO hashtags, NO emojis overuse
- Title should be attention-grabbing but not clickbait
- Body should be 100-300 words for text posts

Return your response as JSON:
{{"title": "post title here", "body": "post body here"}}"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text

            # Parse JSON from response
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                result = json.loads(text[start:end])
                return {"title": result["title"], "body": result["body"]}

            return {"title": topic, "body": text}

        except Exception as e:
            logger.error(f"AI post generation failed: {e}")
            raise

    def generate_comment(
        self,
        post_title: str,
        post_body: str,
        post_author: str,
        style: str = "mixed",
    ) -> str:
        """Generate a comment reply to a post."""
        style_instructions = {
            "expert": "Provide genuine expertise, actionable tips, and real insights. Show deep knowledge.",
            "engagement": "Ask thoughtful follow-up questions to spark discussion. Show curiosity.",
            "welcome": "Welcome the poster warmly, acknowledge their contribution, and guide them.",
            "mixed": "Mix between giving expert insights and asking engaging follow-up questions.",
        }

        prompt = f"""You are a community leader and expert in Marketing/Growth running a subreddit.

A community member posted this:
Title: {post_title}
Body: {post_body}
Author: u/{post_author}

Write a reply comment.
Style: {style_instructions.get(style, style_instructions["mixed"])}

Requirements:
- Sound like a real, helpful Reddit user
- Be concise (2-5 sentences)
- Add genuine value
- NO generic responses like "Great post!" or "Thanks for sharing!"
- Reference specific points from their post
- NO emojis overuse, NO hashtags

Return ONLY the comment text, nothing else."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text.strip()

        except Exception as e:
            logger.error(f"AI comment generation failed: {e}")
            raise

    def generate_posts_from_rss(self, articles: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Generate Reddit posts based on RSS feed articles."""
        prompt = f"""You are a community leader in the Marketing/Growth niche running a subreddit.

Here are some recent articles from industry blogs:
{json.dumps(articles[:5], indent=2)}

For each article, create a unique Reddit discussion post that:
- Takes the key insight from the article and frames it as a discussion
- Adds your own take/opinion
- Asks the community for their thoughts
- Does NOT just copy/paste the article
- Sounds natural and conversational

Return a JSON array of posts:
[{{"title": "...", "body": "...", "source_url": "original article url"}}]"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                messages=[{"role": "user", "content": prompt}],
            )
            return parse_post_list(response.content[0].text)

        except Exception as e:
            logger.error(f"AI RSS post generation failed: {e}")
            raise

    def generate_posts_from_trends(self, trending_posts: List[Dict]) -> List[Dict[str, str]]:
        """Generate posts inspired by trending content in similar subreddits."""
        prompt = f"""You are a community leader in the Marketing/Growth niche running a subreddit.

Here are trending posts from similar subreddits:
{json.dumps(trending_posts[:10], indent=2)}

Create 3 ORIGINAL Reddit posts inspired by these trends. Do NOT copy them - create fresh content that:
- Addresses similar topics from a unique angle
- Brings your own expertise and perspective
- Encourages community discussion
- Fits a marketing/growth community

Return a JSON array:
[{{"title": "...", "body": "..."}}]"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                messages=[{"role": "user", "content": prompt}],
            )
            return parse_post_list(response.content[0].text)

        except Exception as e:
            logger.error(f"AI trend post generation failed: {e}")
            raise


ai_service = AIService()
