import type { LucideIcon } from "lucide-react";
import {
  Brain,
  FolderOpen,
  HelpCircle,
  Images,
  LayoutDashboard,
  Settings,
  Sparkles,
  Workflow,
} from "lucide-react";

const NAV: { label: string; icon: LucideIcon; active?: boolean }[] = [
  { label: "Dashboard", icon: LayoutDashboard, active: true },
  { label: "Generate", icon: Sparkles },
  { label: "Library", icon: Images },
  { label: "Chains", icon: Workflow },
  { label: "Memory", icon: Brain },
  { label: "Files", icon: FolderOpen },
];

export default function Sidebar({ tokenReady }: { tokenReady: boolean }) {
  return (
    <aside className="hidden w-60 shrink-0 flex-col border-r border-stone-200/80 bg-[#f6f5f2] px-4 py-6 md:flex">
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
        {NAV.map(({ label, icon: Icon, active }) => (
          <button
            key={label}
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
              active
                ? "bg-stone-200/70 font-medium text-stone-900"
                : "text-stone-600 hover:bg-stone-200/50 hover:text-stone-900"
            }`}
          >
            <Icon size={17} />
            {label}
          </button>
        ))}
      </nav>

      <div className="mt-auto space-y-3">
        <div className="rounded-xl border border-stone-200 bg-white/70 p-3">
          <div className="text-xs font-medium text-stone-800">
            {tokenReady ? "API connected" : "Token needed"}
          </div>
          <div className="mt-1 text-[11px] text-stone-500">
            {tokenReady
              ? "Kaggle worker ready"
              : "Add your token at the top"}
          </div>
        </div>
        <div className="flex items-center gap-3 px-2 text-sm text-stone-600">
          <HelpCircle size={17} />
          Help & support
        </div>
        <div className="flex items-center gap-3 px-2 text-sm text-stone-600">
          <Settings size={17} />
          Settings
        </div>
        <div className="flex items-center gap-3 rounded-lg px-2 py-2">
          <div className="grid h-8 w-8 place-items-center rounded-full bg-amber-200 text-xs font-semibold text-amber-900">
            S
          </div>
          <div className="text-sm font-medium text-stone-800">Creator</div>
        </div>
      </div>
    </aside>
  );
}
