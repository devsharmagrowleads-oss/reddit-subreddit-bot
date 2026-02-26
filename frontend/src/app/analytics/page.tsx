"use client";

import { useEffect, useState } from "react";
import { getAnalyticsSummary } from "@/lib/api";
import { DailyAnalytics } from "@/lib/types";
import { BarChart3, TrendingUp, MessageSquare, Users } from "lucide-react";

interface Summary {
  total_posts: number;
  total_comments: number;
  total_upvotes: number;
  subscriber_count: number;
  daily_stats: DailyAnalytics[];
}

export default function AnalyticsPage() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    getAnalyticsSummary(days)
      .then((res) => setSummary(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [days]);

  if (loading) return <div className="text-center py-12 text-gray-400">Loading...</div>;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
        <select
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value={7}>Last 7 days</option>
          <option value={30}>Last 30 days</option>
          <option value={90}>Last 90 days</option>
        </select>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center gap-3 mb-2">
            <BarChart3 className="text-orange-500" size={20} />
            <span className="text-sm text-gray-500">Total Posts</span>
          </div>
          <p className="text-3xl font-bold">{summary?.total_posts ?? 0}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center gap-3 mb-2">
            <MessageSquare className="text-blue-500" size={20} />
            <span className="text-sm text-gray-500">Total Comments</span>
          </div>
          <p className="text-3xl font-bold">{summary?.total_comments ?? 0}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center gap-3 mb-2">
            <TrendingUp className="text-green-500" size={20} />
            <span className="text-sm text-gray-500">Total Upvotes</span>
          </div>
          <p className="text-3xl font-bold">{summary?.total_upvotes ?? 0}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center gap-3 mb-2">
            <Users className="text-purple-500" size={20} />
            <span className="text-sm text-gray-500">Subscribers</span>
          </div>
          <p className="text-3xl font-bold">{summary?.subscriber_count ?? 0}</p>
        </div>
      </div>

      {/* Daily stats table */}
      {summary?.daily_stats && summary.daily_stats.length > 0 ? (
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Posts</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Comments</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Upvotes</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Subscribers</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Active Users</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {summary.daily_stats.map((day) => (
                <tr key={day.date} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-gray-900">{new Date(day.date).toLocaleDateString()}</td>
                  <td className="px-6 py-4">{day.posts_published}</td>
                  <td className="px-6 py-4">{day.comments_published}</td>
                  <td className="px-6 py-4">{day.total_post_upvotes + day.total_comment_upvotes}</td>
                  <td className="px-6 py-4">{day.subscriber_count}</td>
                  <td className="px-6 py-4">{day.active_users}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <BarChart3 className="mx-auto text-gray-300 mb-4" size={48} />
          <p className="text-gray-500">No analytics data yet. Stats will appear once the bot starts posting.</p>
        </div>
      )}
    </div>
  );
}
