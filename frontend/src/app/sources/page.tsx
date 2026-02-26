"use client";

import { useEffect, useState } from "react";
import { getSources, createSource, deleteSource, updateSource } from "@/lib/api";
import { ContentSource } from "@/lib/types";
import { Plus, Trash2, Rss, Hash, Globe, ToggleLeft, ToggleRight } from "lucide-react";

const SOURCE_TYPES = [
  { value: "rss", label: "RSS Feed", icon: Rss, description: "Pull articles from blogs and newsletters" },
  { value: "topic", label: "Topic Pillar", icon: Hash, description: "AI generates posts around this topic" },
  { value: "subreddit_scrape", label: "Subreddit Scrape", icon: Globe, description: "Get ideas from trending posts in another subreddit" },
];

export default function SourcesPage() {
  const [sources, setSources] = useState<ContentSource[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formType, setFormType] = useState("rss");
  const [formName, setFormName] = useState("");
  const [formFeedUrl, setFormFeedUrl] = useState("");
  const [formTopic, setFormTopic] = useState("");
  const [formSubreddit, setFormSubreddit] = useState("");

  const fetchSources = async () => {
    setLoading(true);
    try {
      const res = await getSources();
      setSources(res.data);
    } catch {
      // ignore
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchSources();
  }, []);

  const handleCreate = async () => {
    const data: Record<string, unknown> = {
      name: formName,
      source_type: formType,
    };
    if (formType === "rss") data.feed_url = formFeedUrl;
    if (formType === "topic") data.topic = formTopic;
    if (formType === "subreddit_scrape") data.target_subreddit = formSubreddit;

    await createSource(data);
    setShowForm(false);
    setFormName("");
    setFormFeedUrl("");
    setFormTopic("");
    setFormSubreddit("");
    fetchSources();
  };

  const handleToggle = async (source: ContentSource) => {
    await updateSource(source.id, { is_active: !source.is_active });
    fetchSources();
  };

  const handleDelete = async (id: number) => {
    await deleteSource(id);
    fetchSources();
  };

  const getIcon = (type: string) => {
    const found = SOURCE_TYPES.find((s) => s.value === type);
    return found ? found.icon : Rss;
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Content Sources</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-4 py-2 bg-orange-600 text-white rounded-lg text-sm font-medium hover:bg-orange-700"
        >
          <Plus size={16} /> Add Source
        </button>
      </div>

      {/* Add Source Form */}
      {showForm && (
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h3 className="font-semibold mb-4">Add New Source</h3>

          <div className="grid grid-cols-3 gap-3 mb-4">
            {SOURCE_TYPES.map((type) => (
              <button
                key={type.value}
                onClick={() => setFormType(type.value)}
                className={`p-4 rounded-lg border-2 text-left transition-colors ${
                  formType === type.value
                    ? "border-orange-500 bg-orange-50"
                    : "border-gray-200 hover:border-gray-300"
                }`}
              >
                <type.icon size={20} className={formType === type.value ? "text-orange-600" : "text-gray-400"} />
                <p className="font-medium text-sm mt-2">{type.label}</p>
                <p className="text-xs text-gray-500 mt-1">{type.description}</p>
              </button>
            ))}
          </div>

          <div className="space-y-3">
            <input
              value={formName}
              onChange={(e) => setFormName(e.target.value)}
              placeholder="Source name (e.g., 'HubSpot Blog')"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
            />

            {formType === "rss" && (
              <input
                value={formFeedUrl}
                onChange={(e) => setFormFeedUrl(e.target.value)}
                placeholder="RSS Feed URL (e.g., https://blog.hubspot.com/rss.xml)"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
              />
            )}
            {formType === "topic" && (
              <input
                value={formTopic}
                onChange={(e) => setFormTopic(e.target.value)}
                placeholder="Topic (e.g., 'SEO strategies for startups')"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
              />
            )}
            {formType === "subreddit_scrape" && (
              <input
                value={formSubreddit}
                onChange={(e) => setFormSubreddit(e.target.value)}
                placeholder="Subreddit name (e.g., 'digital_marketing')"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
              />
            )}

            <div className="flex gap-2">
              <button onClick={handleCreate} disabled={!formName} className="px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700 disabled:opacity-50">
                Create Source
              </button>
              <button onClick={() => setShowForm(false)} className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg text-sm hover:bg-gray-300">
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Sources list */}
      {loading ? (
        <div className="text-center py-12 text-gray-400">Loading...</div>
      ) : sources.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <Rss className="mx-auto text-gray-300 mb-4" size={48} />
          <p className="text-gray-500 mb-2">No content sources yet</p>
          <p className="text-sm text-gray-400">Add RSS feeds, topics, or subreddits to start generating content</p>
        </div>
      ) : (
        <div className="space-y-3">
          {sources.map((source) => {
            const Icon = getIcon(source.source_type);
            return (
              <div key={source.id} className="bg-white rounded-lg shadow p-5 flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className={`p-2 rounded-lg ${source.is_active ? "bg-green-50" : "bg-gray-100"}`}>
                    <Icon size={20} className={source.is_active ? "text-green-600" : "text-gray-400"} />
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{source.name}</p>
                    <p className="text-sm text-gray-500">
                      {source.source_type === "rss" && source.feed_url}
                      {source.source_type === "topic" && `Topic: ${source.topic}`}
                      {source.source_type === "subreddit_scrape" && `r/${source.target_subreddit}`}
                    </p>
                    {source.last_fetched_at && (
                      <p className="text-xs text-gray-400 mt-1">Last fetched: {new Date(source.last_fetched_at).toLocaleString()}</p>
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <button onClick={() => handleToggle(source)} className="p-2 hover:bg-gray-50 rounded" title={source.is_active ? "Disable" : "Enable"}>
                    {source.is_active ? (
                      <ToggleRight size={24} className="text-green-600" />
                    ) : (
                      <ToggleLeft size={24} className="text-gray-400" />
                    )}
                  </button>
                  <button onClick={() => handleDelete(source.id)} className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded" title="Delete">
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
