"use client";

import { useEffect, useState } from "react";
import { getSettings, updateSetting, toggleKillSwitch } from "@/lib/api";
import { Setting } from "@/lib/types";
import { Save, Power } from "lucide-react";

export default function SettingsPage() {
  const [settings, setSettings] = useState<Setting[]>([]);
  const [loading, setLoading] = useState(true);
  const [editValues, setEditValues] = useState<Record<string, string>>({});
  const [saving, setSaving] = useState<string | null>(null);

  const fetchSettings = async () => {
    setLoading(true);
    try {
      const res = await getSettings();
      setSettings(res.data);
      const values: Record<string, string> = {};
      res.data.forEach((s: Setting) => {
        values[s.key] = s.value || "";
      });
      setEditValues(values);
    } catch {
      // ignore
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchSettings();
  }, []);

  const handleSave = async (key: string) => {
    setSaving(key);
    try {
      await updateSetting(key, editValues[key]);
    } catch {
      // ignore
    }
    setSaving(null);
  };

  const handleKillSwitch = async () => {
    await toggleKillSwitch();
    fetchSettings();
  };

  const botActive = editValues["bot_active"] === "true";

  if (loading) return <div className="text-center py-12 text-gray-400">Loading...</div>;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <button
          onClick={handleKillSwitch}
          className={`flex items-center gap-2 px-6 py-2.5 rounded-lg text-sm font-medium ${
            botActive
              ? "bg-red-600 text-white hover:bg-red-700"
              : "bg-green-600 text-white hover:bg-green-700"
          }`}
        >
          <Power size={16} />
          {botActive ? "Stop Bot" : "Start Bot"}
        </button>
      </div>

      <div className="bg-white rounded-lg shadow divide-y">
        {settings
          .filter((s) => s.key !== "bot_active")
          .map((setting) => (
            <div key={setting.key} className="p-5 flex items-center justify-between gap-4">
              <div className="flex-1">
                <p className="font-medium text-gray-900 text-sm">{setting.key.replace(/_/g, " ")}</p>
                {setting.description && (
                  <p className="text-xs text-gray-500 mt-0.5">{setting.description}</p>
                )}
              </div>
              <div className="flex items-center gap-2">
                {setting.key.includes("auto_approve") ? (
                  <select
                    value={editValues[setting.key] || "false"}
                    onChange={(e) => setEditValues({ ...editValues, [setting.key]: e.target.value })}
                    className="px-3 py-1.5 border border-gray-300 rounded-lg text-sm"
                  >
                    <option value="true">Enabled</option>
                    <option value="false">Disabled</option>
                  </select>
                ) : setting.key === "comment_style" ? (
                  <select
                    value={editValues[setting.key] || "mixed"}
                    onChange={(e) => setEditValues({ ...editValues, [setting.key]: e.target.value })}
                    className="px-3 py-1.5 border border-gray-300 rounded-lg text-sm"
                  >
                    <option value="expert">Expert</option>
                    <option value="engagement">Engagement</option>
                    <option value="welcome">Welcome</option>
                    <option value="mixed">Mixed</option>
                  </select>
                ) : (
                  <input
                    value={editValues[setting.key] || ""}
                    onChange={(e) => setEditValues({ ...editValues, [setting.key]: e.target.value })}
                    className="w-48 px-3 py-1.5 border border-gray-300 rounded-lg text-sm"
                  />
                )}
                <button
                  onClick={() => handleSave(setting.key)}
                  disabled={saving === setting.key}
                  className="p-2 text-gray-400 hover:text-green-600 hover:bg-green-50 rounded"
                  title="Save"
                >
                  <Save size={16} />
                </button>
              </div>
            </div>
          ))}
      </div>
    </div>
  );
}
