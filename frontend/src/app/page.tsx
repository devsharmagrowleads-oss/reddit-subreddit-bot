"use client";

import { useEffect, useState } from "react";
import { getBotStatus } from "@/lib/api";
import { FileText, MessageSquare, Users, TrendingUp } from "lucide-react";
import Link from "next/link";

interface BotStatus {
  posts_pending_review: number;
  comments_pending_review: number;
  total_posts_published: number;
}

export default function Dashboard() {
  const [status, setStatus] = useState<BotStatus | null>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    getBotStatus()
      .then((res) => setStatus(res.data))
      .catch(() => setError(true));
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Dashboard</h1>

      {error && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
          <p className="text-yellow-800 text-sm">
            Cannot connect to backend. Make sure the API server is running on{" "}
            <code className="bg-yellow-100 px-1 rounded">localhost:8000</code>
          </p>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          title="Posts Pending Review"
          value={status?.posts_pending_review ?? "-"}
          icon={<FileText className="text-yellow-500" size={24} />}
          href="/posts?status=pending_review"
        />
        <StatCard
          title="Comments Pending"
          value={status?.comments_pending_review ?? "-"}
          icon={<MessageSquare className="text-blue-500" size={24} />}
          href="/comments?status=pending_review"
        />
        <StatCard
          title="Total Posts Published"
          value={status?.total_posts_published ?? "-"}
          icon={<TrendingUp className="text-green-500" size={24} />}
          href="/posts?status=posted"
        />
        <StatCard
          title="Analytics"
          value="View"
          icon={<Users className="text-purple-500" size={24} />}
          href="/analytics"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
          <div className="space-y-3">
            <Link
              href="/posts"
              className="block w-full text-left px-4 py-3 bg-orange-50 hover:bg-orange-100 rounded-lg transition-colors"
            >
              <span className="font-medium text-orange-700">Review Posts</span>
              <p className="text-sm text-orange-600 mt-1">
                Approve or reject AI-generated post drafts
              </p>
            </Link>
            <Link
              href="/comments"
              className="block w-full text-left px-4 py-3 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors"
            >
              <span className="font-medium text-blue-700">Review Comments</span>
              <p className="text-sm text-blue-600 mt-1">
                Check and approve comment replies to member posts
              </p>
            </Link>
            <Link
              href="/sources"
              className="block w-full text-left px-4 py-3 bg-green-50 hover:bg-green-100 rounded-lg transition-colors"
            >
              <span className="font-medium text-green-700">Manage Sources</span>
              <p className="text-sm text-green-600 mt-1">
                Add RSS feeds, topics, or subreddits to scrape
              </p>
            </Link>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">How It Works</h2>
          <ol className="space-y-3 text-sm text-gray-600">
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-orange-100 text-orange-700 rounded-full flex items-center justify-center text-xs font-bold">1</span>
              <span><strong>Add sources</strong> - RSS feeds, topic pillars, or subreddits to scrape for ideas</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-orange-100 text-orange-700 rounded-full flex items-center justify-center text-xs font-bold">2</span>
              <span><strong>AI generates</strong> - Claude drafts posts and comments automatically</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-orange-100 text-orange-700 rounded-full flex items-center justify-center text-xs font-bold">3</span>
              <span><strong>You review</strong> - Approve, edit, or reject from this dashboard</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-orange-100 text-orange-700 rounded-full flex items-center justify-center text-xs font-bold">4</span>
              <span><strong>Bot publishes</strong> - Posts and comments go live on schedule</span>
            </li>
          </ol>
        </div>
      </div>
    </div>
  );
}

function StatCard({
  title,
  value,
  icon,
  href,
}: {
  title: string;
  value: number | string;
  icon: React.ReactNode;
  href: string;
}) {
  return (
    <Link href={href}>
      <div className="bg-white rounded-lg shadow p-6 hover:shadow-md transition-shadow cursor-pointer">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm text-gray-500">{title}</span>
          {icon}
        </div>
        <p className="text-3xl font-bold text-gray-900">{value}</p>
      </div>
    </Link>
  );
}
