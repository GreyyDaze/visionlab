import { useState } from "react";
import { Info } from "lucide-react";

export default function InfoTip({ text }: { text: string }) {
  const [open, setOpen] = useState(false);
  return (
    <span className="relative inline-flex items-center">
      <button
        type="button"
        onClick={() => setOpen((value) => !value)}
        onBlur={() => setOpen(false)}
        aria-label="More information"
        aria-expanded={open}
        className="text-stone-400 hover:text-stone-700"
      >
        <Info size={13} />
      </button>
      {open && (
        <span className="absolute left-1/2 top-5 z-30 w-64 -translate-x-1/2 rounded-lg bg-stone-900 px-3 py-2 text-[11px] font-normal leading-relaxed text-white shadow-lg">
          {text}
        </span>
      )}
    </span>
  );
}
