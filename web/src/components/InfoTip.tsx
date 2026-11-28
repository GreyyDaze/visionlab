import { Info } from "lucide-react";

export default function InfoTip({ text }: { text: string }) {
  return (
    <span className="group relative inline-flex items-center">
      <Info size={13} className="cursor-help text-stone-400" />
      <span className="pointer-events-none absolute left-1/2 top-5 z-30 hidden w-64 -translate-x-1/2 rounded-lg bg-stone-900 px-3 py-2 text-[11px] font-normal leading-relaxed text-white shadow-lg group-hover:block">
        {text}
      </span>
    </span>
  );
}
