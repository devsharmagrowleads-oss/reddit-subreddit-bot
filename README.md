# Reddit Subreddit Automation Bot

A full-stack automation system for managing your own Reddit subreddit. AI generates posts and comments, you review and approve them from a web dashboard, and the bot publishes on schedule.

## How It Works

```
Content Sources ──> AI Drafts ──> Review Queue ──> You Approve ──> Bot Posts to Reddit
(RSS, Topics,       (Claude)      (Dashboard)      (1-click)       (Scheduled)
 Trending)
```

1. **Add content sources** — RSS feeds, topic pillars, or subreddits to scrape for ideas
2. **AI generates drafts** — Claude creates posts and comment replies automatically
3. **You review** — approve, edit, or reject from the web dashboard
4. **Bot publishes** — approved content goes live on your subreddit on schedule

## Features

- **Auto-posting** — 3-5 posts/day at optimal times with variety (text, discussion, tips, links)
- **Auto-commenting** — detects new member posts and generates helpful replies
- **Content pipeline** — AI drafts from RSS feeds, topic pillars, and trending subreddit scraping
- **Web dashboard** — review queue, approve/reject/edit, analytics, settings
- **Kill switch** — instantly pause all automation from the dashboard
- **Rate limiting** — respects Reddit API limits with randomized delays
- **Human-in-the-loop** — nothing posts without your approval (configurable)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, SQLAlchemy |
| Frontend | Next.js 15, React, TypeScript, Tailwind CSS |
| Database | PostgreSQL 16 |
| Queue | Redis 7, Celery |
| AI | Claude API (Anthropic) |
| Reddit | PRAW (Python Reddit API Wrapper) |
| Infra | Docker Compose |

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/endpoints/       # REST API routes
│   │   │   ├── posts.py         # Posts CRUD + approve/reject/publish
│   │   │   ├── comments.py      # Comments CRUD + approve/reject/publish
│   │   │   ├── sources.py       # Content sources management
│   │   │   ├── settings.py      # Bot settings + kill switch
│   │   │   └── analytics.py     # Stats and subreddit metrics
│   │   ├── core/
│   │   │   ├── config.py        # Environment config (Pydantic)
│   │   │   └── database.py      # Async PostgreSQL connection
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── post.py          # Post model with status workflow
│   │   │   ├── comment.py       # Comment model
│   │   │   ├── content_source.py# RSS, topic, scrape sources
│   │   │   ├── setting.py       # Key-value settings
│   │   │   └── analytics.py     # Daily analytics snapshots
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── reddit_service.py# PRAW wrapper (post, comment, scrape)
│   │   │   ├── ai_service.py    # Claude API integration
│   │   │   └── content_service.py# Content generation pipeline
│   │   ├── workers/
│   │   │   ├── celery_app.py    # Celery config + beat schedule
│   │   │   └── tasks.py         # Background tasks (post, comment, generate)
│   │   └── main.py              # FastAPI app entry point
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx         # Dashboard home
│   │   │   ├── posts/page.tsx   # Post review queue
│   │   │   ├── comments/page.tsx# Comment review queue
│   │   │   ├── sources/page.tsx # Content sources management
│   │   │   ├── settings/page.tsx# Bot settings
│   │   │   └── analytics/page.tsx# Stats and metrics
│   │   ├── components/
│   │   │   ├── Sidebar.tsx      # Navigation + kill switch
│   │   │   └── StatusBadge.tsx  # Status pill component
│   │   └── lib/
│   │       ├── api.ts           # Axios API client
│   │       └── types.ts         # TypeScript interfaces
│   ├── Dockerfile
│   └── package.json
└── docker-compose.yml           # Full stack orchestration
```

## Prerequisites

- Docker and Docker Compose
- Reddit API credentials ([apply here](https://support.reddithelp.com/hc/en-us/requests/new?ticket_form_id=14868593862164))
- Anthropic API key ([get one here](https://console.anthropic.com/))

## Getting Reddit API Access

Reddit requires pre-approval for API access under their [Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy).

1. Go to the [Developer Support Form](https://support.reddithelp.com/hc/en-us/requests/new?ticket_form_id=14868593862164)
2. Describe your use case — emphasize that you own the subreddit, use human-in-the-loop review, and the bot will be labeled
3. Wait for approval (~7 days)
4. Once approved, create an app at https://www.reddit.com/prefs/apps (type: `script`)
5. Copy your `client_id` and `client_secret`

## Setup

### 1. Clone and configure

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` with your credentials:

```env
# Reddit API
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USERNAME=your_bot_account
REDDIT_PASSWORD=your_bot_password
REDDIT_USER_AGENT=SubredditBot/1.0 by your_username

# Your subreddit (without r/)
SUBREDDIT_NAME=your_subreddit

# Claude AI
ANTHROPIC_API_KEY=sk-ant-...

# Database (defaults work with docker-compose)
DATABASE_URL=postgresql+asyncpg://postgres:password@db:5432/reddit_bot
DATABASE_URL_SYNC=postgresql://postgres:password@db:5432/reddit_bot
REDIS_URL=redis://redis:6379/0
```

### 2. Start everything

```bash
docker-compose up -d
```

This starts:
- **PostgreSQL** on port 5432
- **Redis** on port 6379
- **Backend API** on port 8000
- **Celery Worker** (background tasks)
- **Celery Beat** (task scheduler)
- **Frontend** on port 3000

### 3. Open the dashboard

- Dashboard: http://localhost:3000
- API docs: http://localhost:8000/docs

## Usage

### Adding Content Sources

From the dashboard (`/sources`), add sources that feed the AI content generator:

| Source Type | What it does |
|-------------|-------------|
| **RSS Feed** | Pulls articles from blogs/newsletters, AI rewrites as Reddit discussions |
| **Topic Pillar** | You define a topic, AI generates original posts around it |
| **Subreddit Scrape** | Scrapes trending posts from another subreddit for inspiration |

### Reviewing Content

The AI generates drafts every 6 hours. Go to `/posts` or `/comments` to:
- **Approve** — moves to the publish queue
- **Edit** — modify title/body before approving
- **Reject** — discard the draft
- **Publish Now** — post immediately to Reddit

### Automation Schedule

| Task | Frequency |
|------|-----------|
| Generate post drafts | Every 6 hours |
| Publish approved posts | Every 30 minutes |
| Scan for new member posts | Every 15 minutes |
| Publish approved comments | Every 10 minutes |
| Update analytics | Daily at midnight |

### Settings

From `/settings`, configure:

| Setting | Default | Description |
|---------|---------|-------------|
| `posts_per_day` | 4 | Max posts published per day |
| `comment_style` | mixed | expert, engagement, welcome, or mixed |
| `auto_approve_posts` | false | Skip review queue for posts |
| `auto_approve_comments` | false | Skip review queue for comments |
| `posting_hours_start` | 8 | UTC hour to start posting |
| `posting_hours_end` | 22 | UTC hour to stop posting |
| `ai_tone` | helpful and conversational | Tone for AI content |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/posts` | List posts (filter by status) |
| POST | `/api/posts` | Create a manual post |
| POST | `/api/posts/:id/approve` | Approve a post |
| POST | `/api/posts/:id/reject` | Reject a post |
| POST | `/api/posts/:id/publish` | Publish immediately |
| GET | `/api/comments` | List comments |
| POST | `/api/comments/:id/approve` | Approve a comment |
| POST | `/api/comments/:id/publish` | Publish immediately |
| GET | `/api/sources` | List content sources |
| POST | `/api/sources` | Add a content source |
| GET | `/api/settings` | List all settings |
| PUT | `/api/settings/:key` | Update a setting |
| POST | `/api/settings/kill-switch` | Toggle bot on/off |
| GET | `/api/analytics/summary` | Analytics summary |
| GET | `/api/health` | Health check |

## Running Without Docker

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

In separate terminals:
```bash
celery -A app.workers.celery_app worker --loglevel=info
celery -A app.workers.celery_app beat --loglevel=info
```

Requires PostgreSQL and Redis running locally.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Reddit Compliance

This bot is designed to comply with Reddit's [Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy):

- **Human-in-the-loop** — all content is reviewed before posting (unless auto-approve is enabled)
- **Single subreddit** — operates only on your own subreddit
- **Bot labeling** — account should be clearly marked as automated
- **Rate limiting** — respects API limits with randomized delays between actions
- **No vote manipulation** — does not interact with voting or karma
- **No spam** — no cross-posting or duplicate content
- **Kill switch** — instant emergency stop from the dashboard

## License

MIT
