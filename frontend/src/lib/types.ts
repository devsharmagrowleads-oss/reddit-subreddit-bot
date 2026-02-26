export type PostStatus = "draft" | "pending_review" | "approved" | "scheduled" | "posted" | "rejected" | "failed";
export type PostType = "text" | "link" | "discussion" | "tip" | "resource";
export type CommentStatus = "draft" | "pending_review" | "approved" | "posted" | "rejected" | "failed";
export type CommentStyle = "expert" | "engagement" | "welcome" | "mixed";
export type SourceType = "rss" | "topic" | "subreddit_scrape" | "manual";

export interface Post {
  id: number;
  title: string;
  body: string | null;
  url: string | null;
  post_type: PostType;
  status: PostStatus;
  source_type: string | null;
  reddit_post_id: string | null;
  reddit_url: string | null;
  upvotes: number;
  num_comments: number;
  scheduled_at: string | null;
  posted_at: string | null;
  edited_by_user: boolean;
  created_at: string;
  updated_at: string;
}

export interface Comment {
  id: number;
  body: string;
  style: CommentStyle;
  status: CommentStatus;
  target_reddit_post_id: string;
  target_post_title: string | null;
  target_post_author: string | null;
  reddit_comment_id: string | null;
  upvotes: number;
  scheduled_at: string | null;
  posted_at: string | null;
  created_at: string;
}

export interface ContentSource {
  id: number;
  name: string;
  source_type: SourceType;
  is_active: boolean;
  feed_url: string | null;
  topic: string | null;
  topic_keywords: string[] | null;
  target_subreddit: string | null;
  last_fetched_at: string | null;
  created_at: string;
}

export interface Setting {
  id: number;
  key: string;
  value: string | null;
  description: string | null;
  updated_at: string;
}

export interface DailyAnalytics {
  id: number;
  date: string;
  posts_created: number;
  posts_published: number;
  comments_created: number;
  comments_published: number;
  total_post_upvotes: number;
  total_comment_upvotes: number;
  total_engagement: number;
  subscriber_count: number;
  active_users: number;
}
