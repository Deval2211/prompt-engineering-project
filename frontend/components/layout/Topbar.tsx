"use client";

import { MoonStar, Sun } from "lucide-react";
import { useTheme } from "next-themes";

import { Button } from "../ui/button";

export function Topbar({ title }: { title: string }) {
  const { theme, setTheme } = useTheme();

  const isDark = theme !== "light";

  return (
    <header className="flex items-center justify-between border-b border-white/10 px-6 py-4 dark:border-white/10 light:border-black/10">
      <div>
        <h2 className="text-xl font-semibold text-pearl">{title}</h2>
        <p className="text-xs text-slate">Luxury Travel Consultant AI</p>
      </div>
      <Button
        variant="secondary"
        onClick={() => setTheme(isDark ? "light" : "dark")}
        aria-label="Toggle theme"
      >
        {isDark ? <Sun size={16} /> : <MoonStar size={16} />}
      </Button>
    </header>
  );
}
