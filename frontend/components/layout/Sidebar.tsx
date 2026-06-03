"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "../../lib/utils";

const navItems = [
  { label: "Client Chat", href: "/" },
  { label: "Prompts", href: "/admin/prompts" },
  { label: "Examples", href: "/admin/examples" },
  { label: "Evaluation", href: "/admin/evaluation" },
  { label: "Security", href: "/admin/security" }
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden h-screen w-64 flex-col gap-6 border-r border-white/10 bg-ink/60 p-6 lg:flex">
      <div>
        <p className="text-xs uppercase tracking-[0.3em] text-gold">Aurelia Voyage</p>
        <h1 className="mt-2 text-2xl font-semibold text-pearl">Luxury AI Studio</h1>
      </div>
      <nav className="flex flex-col gap-2">
        {navItems.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "rounded-xl px-4 py-2 text-sm transition",
                active ? "bg-gold text-ink" : "text-slate hover:bg-white/10"
              )}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>
      <div className="mt-auto rounded-2xl border border-white/10 bg-white/5 p-4 text-xs text-slate">
        Local LLMs only. No external APIs.
      </div>
    </aside>
  );
}
