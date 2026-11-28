import { Sparkles, UploadCloud, WandSparkles } from "lucide-react";

const CHAINS = [
  "simple-reel",
  "concept-copy",
  "quality-polish",
  "best-concept",
  "motion-reel",
];
const MODELS = ["pixart", "sdxl-lcm", "sdxl-turbo", "animate-sd15"];

export default function GenerateCard({
  goal,
  setGoal,
  chain,
  setChain,
  model,
  setModel,
  reference,
  setReference,
  onGenerate,
  busy,
  error,
  tokenReady,
}: {
  goal: string;
  setGoal: (value: string) => void;
  chain: string;
  setChain: (value: string) => void;
  model: string;
  setModel: (value: string) => void;
  reference: File | null;
  setReference: (value: File | null) => void;
  onGenerate: () => void;
  busy: boolean;
  error: string;
  tokenReady: boolean;
}) {
  return (
    <section className="card p-5 lg:col-span-2">
      <div className="flex items-center gap-2">
        <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
          <WandSparkles size={17} />
        </div>
        <div>
          <h2 className="text-base font-semibold tracking-tight">Create</h2>
          <p className="text-xs text-stone-500">
            Generate an image or a full video chain
          </p>
        </div>
      </div>

      <div className="mt-5 space-y-4">
        <div>
          <label className="mb-1.5 block text-xs font-medium text-stone-600">
            Your goal
          </label>
          <textarea
            value={goal}
            onChange={(event) => setGoal(event.target.value)}
            rows={3}
            className="field resize-none"
            placeholder="Describe the product or scene you want"
          />
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-stone-600">
              Chain
            </label>
            <select
              value={chain}
              onChange={(event) => setChain(event.target.value)}
              className="field"
            >
              {CHAINS.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-stone-600">
              Model
            </label>
            <select
              value={model}
              onChange={(event) => setModel(event.target.value)}
              className="field"
            >
              {MODELS.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>
          </div>
        </div>

        <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-dashed border-stone-300 bg-stone-50/60 px-3 py-3 text-sm text-stone-600 transition hover:border-teal-400 hover:bg-teal-50/40">
          <UploadCloud size={17} className="text-teal-700" />
          {reference ? reference.name : "Upload a reference image or video (optional)"}
          <input
            type="file"
            accept="image/*,video/*"
            className="hidden"
            onChange={(event) => setReference(event.target.files?.[0] || null)}
          />
        </label>

        <div className="flex items-center gap-3">
          <button
            className="btn-primary"
            onClick={onGenerate}
            disabled={busy || !tokenReady}
          >
            <Sparkles size={16} />
            {busy ? "Generating…" : "Generate"}
          </button>
          {error && <span className="text-xs text-rose-600">{error}</span>}
        </div>
      </div>
    </section>
  );
}
