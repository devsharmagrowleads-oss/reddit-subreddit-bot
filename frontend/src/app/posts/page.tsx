"use client";

import { useEffect, useState } from "react";
import { getPosts, approvePost, rejectPost, publishPost, deletePost, updatePost } from "@/lib/api";
import StatusBadge from "@/components/StatusBadge";
import { Post } from "@/lib/types";
import { Check, X, Send, Trash2, Edit3, ChevronDown } from "lucide-react";

const STATUS_TABS = [
  { value: "", label: "All" },
  { value: "pending_review", label: "Pending Review" },
  { value: "approved", label: "Approved" },
  { value: "posted", label: "Posted" },
  { value: "rejected", label: "Rejected" },
];

export default function PostsPage() {
  const [posts, setPosts] = useState<Post[]>([]);
  const [total, setTotal] = useState(0);
  const [statusFilter, setStatusFilter] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editBody, setEditBody] = useState("");

  const fetchPosts = async () => {
    setLoading(true);
    try {
      const res = await getPosts({ status: statusFilter || undefined, page, per_page: 20 });
      setPosts(res.data.posts);
      setTotal(res.data.total);
    } catch {
      // ignore
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchPosts();
  }, [statusFilter, page]);

  const handleAction = async (action: (id: number) => Promise<unknown>, id: number) => {
    try {
      await action(id);
      fetchPosts();
    } catch {
      // ignore
    }
  };

  const handleSaveEdit = async (id: number) => {
    await updatePost(id, { title: editTitle, body: editBody });
    setEditingId(null);
    fetchPosts();
  };

  const startEdit = (post: Post) => {
    setEditingId(post.id);
    setEditTitle(post.title);
    setEditBody(post.body || "");
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Posts Queue</h1>
        <span className="text-sm text-gray-500">{total} total posts</span>
      </div>

      {/* Status filter tabs */}
      <div className="flex gap-2 mb-6">
        {STATUS_TABS.map((tab) => (
          <button
            key={tab.value}
            onClick={() => { setStatusFilter(tab.value); setPage(1); }}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              statusFilter === tab.value
                ? "bg-gray-900 text-white"
                : "bg-white text-gray-600 hover:bg-gray-100"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="text-center py-12 text-gray-400">Loading...</div>
      ) : posts.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500">No posts found. Content will appear here once the AI generates drafts from your sources.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {posts.map((post) => (
            <div key={post.id} className="bg-white rounded-lg shadow p-6">
              {editingId === post.id ? (
                /* Edit mode */
                <div className="space-y-3">
                  <input
                    value={editTitle}
                    onChange={(e) => setEditTitle(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                  />
                  <textarea
                    value={editBody}
                    onChange={(e) => setEditBody(e.target.value)}
                    rows={6}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                  />
                  <div className="flex gap-2">
                    <button onClick={() => handleSaveEdit(post.id)} className="px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700">Save</button>
                    <button onClick={() => setEditingId(null)} className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg text-sm hover:bg-gray-300">Cancel</button>
                  </div>
                </div>
              ) : (
                /* View mode */
                <>
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-1">
                        <StatusBadge status={post.status} />
                        <span className="text-xs text-gray-400 capitalize">{post.source_type || "manual"}</span>
                        <span className="text-xs text-gray-400">{post.post_type}</span>
                      </div>
                      <h3 className="text-lg font-semibold text-gray-900">{post.title}</h3>
                    </div>
                  </div>

                  {post.body && (
                    <p className="text-sm text-gray-600 mt-2 whitespace-pre-wrap line-clamp-4">{post.body}</p>
                  )}

                  {post.reddit_url && (
                    <a href={post.reddit_url} target="_blank" rel="noopener noreferrer" className="text-sm text-orange-600 hover:underline mt-2 inline-block">
                      View on Reddit
                    </a>
                  )}

                  <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-100">
                    <span className="text-xs text-gray-400">
                      Created {new Date(post.created_at).toLocaleDateString()}
                      {post.posted_at && ` | Posted ${new Date(post.posted_at).toLocaleDateString()}`}
                      {post.upvotes > 0 && ` | ${post.upvotes} upvotes`}
                    </span>

                    <div className="flex gap-2">
                      {(post.status === "pending_review" || post.status === "draft") && (
                        <>
                          <button onClick={() => startEdit(post)} className="p-2 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded" title="Edit">
                            <Edit3 size={16} />
                          </button>
                          <button onClick={() => handleAction(approvePost, post.id)} className="p-2 text-gray-400 hover:text-green-600 hover:bg-green-50 rounded" title="Approve">
                            <Check size={16} />
                          </button>
                          <button onClick={() => handleAction(rejectPost, post.id)} className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded" title="Reject">
                            <X size={16} />
                          </button>
                        </>
                      )}
                      {post.status === "approved" && (
                        <button onClick={() => handleAction(publishPost, post.id)} className="p-2 text-gray-400 hover:text-orange-600 hover:bg-orange-50 rounded" title="Publish now">
                          <Send size={16} />
                        </button>
                      )}
                      <button onClick={() => handleAction(deletePost, post.id)} className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded" title="Delete">
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>
                </>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {total > 20 && (
        <div className="flex justify-center gap-2 mt-6">
          <button disabled={page <= 1} onClick={() => setPage(page - 1)} className="px-4 py-2 bg-white rounded-lg text-sm disabled:opacity-50">Previous</button>
          <span className="px-4 py-2 text-sm text-gray-500">Page {page}</span>
          <button disabled={page * 20 >= total} onClick={() => setPage(page + 1)} className="px-4 py-2 bg-white rounded-lg text-sm disabled:opacity-50">Next</button>
        </div>
      )}
    </div>
  );
}
