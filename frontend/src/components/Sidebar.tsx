"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  FileText,
  MessageSquare,
  Rss,
  Settings,
  BarChart3,
  Power,
} from "lucide-react";
import { useState } from "react";
import { toggleKillSwitch } from "@/lib/api";

const links = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/posts", label: "Posts Queue", icon: FileText },
  { href: "/comments", label: "Comments", icon: MessageSquare },
  { href: "/sources", label: "Content Sources", icon: Rss },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/settings", label: "Settings", icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();
  const [botActive, setBotActive] = useState(true);
  const [toggling, setToggling] = useState(false);

  const handleKillSwitch = async () => {
    setToggling(true);
    try {
      const res = await toggleKillSwitch();
      setBotActive(res.data.bot_active === "true");
    } catch {
      // ignore
    }
    setToggling(false);
  };

  return (
    <aside className="w-64 bg-gray-900 text-white min-h-screen flex flex-col">
      <div className="p-6 border-b border-gray-700">
        <h1 className="text-xl font-bold">Reddit Bot</h1>
        <p className="text-gray-400 text-sm mt-1">Subreddit Automation</p>
      </div>

      <nav className="flex-1 py-4">
        {links.map(({ href, label, icon: Icon }) => {
          const active = pathname === href;
          return (
            <Link
              key={href}
              href={href}
              className={`flex items-center gap-3 px-6 py-3 text-sm transition-colors ${
                active
                  ? "bg-gray-800 text-white border-r-2 border-orange-500"
                  : "text-gray-400 hover:text-white hover:bg-gray-800"
              }`}
            >
              <Icon size={18} />
              {label}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-gray-700">
        <button
          onClick={handleKillSwitch}
          disabled={toggling}
          className={`w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${
            botActive
              ? "bg-green-600 hover:bg-green-700 text-white"
              : "bg-red-600 hover:bg-red-700 text-white"
          }`}
        >
          <Power size={16} />
          {toggling ? "..." : botActive ? "Bot Active" : "Bot Stopped"}
        </button>
      </div>
    </aside>
  );
}
