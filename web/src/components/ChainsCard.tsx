import { ArrowRight, Workflow } from "lucide-react";
import type { ChainSpec } from "../types";
import InfoTip from "./InfoTip";
import type { Page } from "./Sidebar";

export default function ChainsCard({
  chains,
  onUse,
}: {
  chains: ChainSpec[];
  onUse: (chain: string, page: Page) => void;
}) {
  return (
    <section className="card p-5 lg:col-span-3">
      <div className="flex items-center gap-2">
        <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
          <Workflow size={17} />
        </div>
        <div>
          <h2 className="text-base font-semibold tracking-tight">Recipes</h2>
          <p className="text-xs text-stone-500">Pick a chain to run</p>
        </div>
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {chains.map((recipe) => (
          <div
            key={recipe.name}
            className="rounded-xl border border-stone-200 p-4 transition hover:border-teal-300"
          >
            <div className="flex items-center justify-between gap-2">
              <span className="flex items-center gap-1.5 text-sm font-semibold text-stone-800">
                {recipe.label}
                <InfoTip text={recipe.best_for} />
              </span>
              <span className="rounded-full bg-stone-100 px-2 py-0.5 text-[10px] font-medium capitalize text-stone-600">
                {recipe.output}
              </span>
            </div>
            <p className="mt-1 text-xs leading-relaxed text-stone-500">
              {recipe.description}
            </p>
            <button
              onClick={() => onUse(recipe.name, "generate")}
              className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-teal-700"
            >
              Use this recipe <ArrowRight size={13} />
            </button>
          </div>
        ))}
      </div>
    </section>
  );
}
