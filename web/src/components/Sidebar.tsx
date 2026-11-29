import type { LucideIcon } from "lucide-react";
import {
  Brain,
  FolderOpen,
  Images,
  LayoutDashboard,
  Settings,
  Sparkles,
  Workflow,
} from "lucide-react";

export type Page =
  | "dashboard"
  | "generate"
  | "library"
  | "chains"
  | "memory"
  | "files"
  | "settings";

const NAV: { label: string; icon: LucideIcon; page: Page }[] = [
  { label: "Dashboard", icon: LayoutDashboard, page: "dashboard" },
  { label: "Generate", icon: Sparkles, page: "generate" },
  { label: "Library", icon: Images, page: "library" },
  { label: "Recipes", icon: Workflow, page: "chains" },
  { label: "Memory", icon: Brain, page: "memory" },
  { label: "Files", icon: FolderOpen, page: "files" },
  { label: "Settings", icon: Settings, page: "settings" },
];

export function MobileNav({
  active,
  onNavigate,
}: {
  active: Page;
  onNavigate: (page: Page) => void;
}) {
  return (
    <nav className="flex gap-1 overflow-x-auto border-b border-stone-200/80 bg-[#f6f5f2] px-3 py-2 md:hidden">
      {NAV.map(({ label, icon: Icon, page }) => (
        <button
          key={page}
          onClick={() => onNavigate(page)}
          className={`flex shrink-0 items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs transition ${
            active === page
              ? "bg-stone-200/70 font-medium text-stone-900"
              : "text-stone-600 hover:bg-stone-200/50"
          }`}
        >
          <Icon size={14} />
          {label}
        </button>
      ))}
    </nav>
  );
}

export default function Sidebar({
  active,
  onNavigate,
  online,
  tokenReady,
}: {
  active: Page;
  onNavigate: (page: Page) => void;
  online: boolean | null;
  tokenReady: boolean;
}) {
  const status =
    online === null ? "Checking API…" : online ? "API connected" : "Worker offline";
  const hint =
    online === null
      ? "Checking the worker"
      : online
        ? "Kaggle worker ready"
        : "Restart Kaggle, then Settings";

  return (
    <aside className="sticky top-0 hidden h-screen w-60 shrink-0 flex-col border-r border-stone-200/80 bg-[#f6f5f2] px-4 py-6 md:flex">
      <div className="flex items-center gap-3 px-2">
        <div className="grid h-9 w-9 place-items-center rounded-xl bg-teal-600 text-white">
          <Sparkles size={18} />
        </div>
        <div>
          <div className="text-sm font-semibold tracking-tight">visionlab</div>
          <div className="text-[11px] text-stone-500">creative studio</div>
        </div>
      </div>

      <nav className="mt-8 space-y-1">
        {NAV.map(({ label, icon: Icon, page }) => (
          <button
            key={page}
            onClick={() => onNavigate(page)}
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
              active === page
                ? "bg-stone-200/70 font-medium text-stone-900"
                : "text-stone-600 hover:bg-stone-200/50 hover:text-stone-900"
            }`}
          >
            <Icon size={17} />
            {label}
          </button>
        ))}
      </nav>

      <div className="mt-auto">
        <div className="rounded-xl border border-stone-200 bg-white/70 p-3">
          <div className="flex items-center gap-2 text-xs font-medium text-stone-800">
            <span
              className={`h-2 w-2 rounded-full ${
                online === true
                  ? "bg-teal-500"
                  : online === false
                    ? "bg-rose-500"
                    : "bg-amber-400"
              }`}
            />
            {status}
          </div>
          <div className="mt-1 text-[11px] text-stone-500">
            {!tokenReady ? "Add your token in Settings" : hint}
          </div>
        </div>
      </div>
    </aside>
  );
}
