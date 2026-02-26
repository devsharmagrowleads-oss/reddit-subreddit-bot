import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api",
});

// ---- Posts ----
export const getPosts = (params?: { status?: string; page?: number; per_page?: number }) =>
  api.get("/posts", { params });

export const getPost = (id: number) => api.get(`/posts/${id}`);

export const createPost = (data: {
  title: string;
  body?: string;
  url?: string;
  post_type?: string;
}) => api.post("/posts", data);

export const updatePost = (id: number, data: Record<string, unknown>) =>
  api.patch(`/posts/${id}`, data);

export const approvePost = (id: number) => api.post(`/posts/${id}/approve`);
export const rejectPost = (id: number) => api.post(`/posts/${id}/reject`);
export const publishPost = (id: number) => api.post(`/posts/${id}/publish`);
export const deletePost = (id: number) => api.delete(`/posts/${id}`);

// ---- Comments ----
export const getComments = (params?: { status?: string; page?: number }) =>
  api.get("/comments", { params });

export const approveComment = (id: number) => api.post(`/comments/${id}/approve`);
export const rejectComment = (id: number) => api.post(`/comments/${id}/reject`);
export const publishComment = (id: number) => api.post(`/comments/${id}/publish`);
export const updateComment = (id: number, data: Record<string, unknown>) =>
  api.patch(`/comments/${id}`, data);
export const deleteComment = (id: number) => api.delete(`/comments/${id}`);

// ---- Sources ----
export const getSources = () => api.get("/sources");
export const createSource = (data: Record<string, unknown>) => api.post("/sources", data);
export const updateSource = (id: number, data: Record<string, unknown>) =>
  api.patch(`/sources/${id}`, data);
export const deleteSource = (id: number) => api.delete(`/sources/${id}`);

// ---- Settings ----
export const getSettings = () => api.get("/settings");
export const updateSetting = (key: string, value: string) =>
  api.put(`/settings/${key}`, { value });
export const toggleKillSwitch = () => api.post("/settings/kill-switch");

// ---- Analytics ----
export const getAnalyticsSummary = (days?: number) =>
  api.get("/analytics/summary", { params: { days } });
export const getSubredditStats = () => api.get("/analytics/subreddit");

// ---- Status ----
export const getBotStatus = () => api.get("/bot-status");
export const getHealth = () => api.get("/health");

export default api;
