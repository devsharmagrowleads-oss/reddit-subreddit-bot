"use client";

import { useEffect, useState } from "react";
import { getComments, approveComment, rejectComment, publishComment, deleteComment, updateComment } from "@/lib/api";
import StatusBadge from "@/components/StatusBadge";
import { Comment } from "@/lib/types";
import { Check, X, Send, Trash2, Edit3 } from "lucide-react";

const STATUS_TABS = [
  { value: "", label: "All" },
  { value: "pending_review", label: "Pending Review" },
  { value: "approved", label: "Approved" },
  { value: "posted", label: "Posted" },
];

export default function CommentsPage() {
  const [comments, setComments] = useState<Comment[]>([]);
  const [total, setTotal] = useState(0);
  const [statusFilter, setStatusFilter] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editBody, setEditBody] = useState("");

  const fetchComments = async () => {
    setLoading(true);
    try {
      const res = await getComments({ status: statusFilter || undefined, page });
      setComments(res.data.comments);
      setTotal(res.data.total);
    } catch {
      // ignore
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchComments();
  }, [statusFilter, page]);

  const handleAction = async (action: (id: number) => Promise<unknown>, id: number) => {
    try {
      await action(id);
      fetchComments();
    } catch {
      // ignore
    }
  };

  const handleSaveEdit = async (id: number) => {
    await updateComment(id, { body: editBody });
    setEditingId(null);
    fetchComments();
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Comments</h1>
        <span className="text-sm text-gray-500">{total} total</span>
      </div>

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
      ) : comments.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500">No comments yet. Comments will be generated when members post in your subreddit.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {comments.map((comment) => (
            <div key={comment.id} className="bg-white rounded-lg shadow p-6">
              {/* Target post info */}
              <div className="flex items-center gap-2 mb-3">
                <StatusBadge status={comment.status} />
                <span className="text-xs text-gray-400 capitalize">{comment.style}</span>
              </div>

              <div className="bg-gray-50 rounded-lg p-3 mb-3">
                <p className="text-xs text-gray-400 mb-1">Replying to post by u/{comment.target_post_author}</p>
                <p className="text-sm font-medium text-gray-700">{comment.target_post_title}</p>
              </div>

              {editingId === comment.id ? (
                <div className="space-y-3">
                  <textarea
                    value={editBody}
                    onChange={(e) => setEditBody(e.target.value)}
                    rows={4}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  <div className="flex gap-2">
                    <button onClick={() => handleSaveEdit(comment.id)} className="px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700">Save</button>
                    <button onClick={() => setEditingId(null)} className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg text-sm hover:bg-gray-300">Cancel</button>
                  </div>
                </div>
              ) : (
                <>
                  <p className="text-sm text-gray-600 whitespace-pre-wrap">{comment.body}</p>

                  <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-100">
                    <span className="text-xs text-gray-400">
                      Created {new Date(comment.created_at).toLocaleDateString()}
                      {comment.posted_at && ` | Posted ${new Date(comment.posted_at).toLocaleDateString()}`}
                    </span>
                    <div className="flex gap-2">
                      {(comment.status === "pending_review" || comment.status === "draft") && (
                        <>
                          <button onClick={() => { setEditingId(comment.id); setEditBody(comment.body); }} className="p-2 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded" title="Edit">
                            <Edit3 size={16} />
                          </button>
                          <button onClick={() => handleAction(approveComment, comment.id)} className="p-2 text-gray-400 hover:text-green-600 hover:bg-green-50 rounded" title="Approve">
                            <Check size={16} />
                          </button>
                          <button onClick={() => handleAction(rejectComment, comment.id)} className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded" title="Reject">
                            <X size={16} />
                          </button>
                        </>
                      )}
                      {comment.status === "approved" && (
                        <button onClick={() => handleAction(publishComment, comment.id)} className="p-2 text-gray-400 hover:text-orange-600 hover:bg-orange-50 rounded" title="Publish now">
                          <Send size={16} />
                        </button>
                      )}
                      <button onClick={() => handleAction(deleteComment, comment.id)} className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded" title="Delete">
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
    </div>
  );
}
