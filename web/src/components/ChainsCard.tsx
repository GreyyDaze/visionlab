import { ArrowRight, Workflow } from "lucide-react";
import type { Page } from "./Sidebar";

const RECIPES: { name: string; description: string }[] = [
  { name: "simple-reel", description: "Generate an image, then make a moving clip." },
  { name: "concept-copy", description: "Learn from a reference video and remix it." },
  { name: "quality-polish", description: "Generate, enhance the exact image, then animate." },
  { name: "best-concept", description: "Find a reference online, learn, generate, polish." },
  { name: "motion-reel", description: "Generate an image, then animate the subject." },
];

export default function ChainsCard({
  onUse,
}: {
  onUse: (chain: string, page: Page) => void;
}) {
  return (
    <section className="card p-5 lg:col-span-2">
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
        {RECIPES.map((recipe) => (
          <div
            key={recipe.name}
            className="rounded-xl border border-stone-200 p-4 transition hover:border-teal-300"
          >
            <div className="font-mono text-xs font-medium text-stone-800">
              {recipe.name}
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
