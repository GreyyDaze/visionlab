import { ChevronDown, Loader2, Sparkles, UploadCloud, WandSparkles } from "lucide-react";
import InfoTip from "./InfoTip";
import type { ChainSpec, ModelSpec } from "../types";

export default function GenerateCard({
  goal,
  setGoal,
  chain,
  onChainChange,
  model,
  setModel,
  models,
  chains,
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
  onChainChange: (value: string) => void;
  model: string;
  setModel: (value: string) => void;
  models: ModelSpec[];
  chains: ChainSpec[];
  reference: File | null;
  setReference: (value: File | null) => void;
  onGenerate: () => void;
  busy: boolean;
  error: string;
  tokenReady: boolean;
}) {
  const selectedModel = models.find((item) => item.name === model);
  const selectedChain = chains.find((item) => item.name === chain);
  const imageModels = models.filter((item) => item.kind === "image");
  const videoModels = models.filter((item) => item.kind === "video");
  const imageChains = chains.filter((item) => item.output === "image");
  const videoChains = chains.filter((item) => item.output === "video");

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
            <label className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-stone-600">
              Chain
              {selectedChain && <InfoTip text={selectedChain.best_for} />}
            </label>
            <div className="relative">
              <select
                value={chain}
                onChange={(event) => onChainChange(event.target.value)}
                className="field appearance-none pr-9"
              >
                {imageChains.length > 0 && (
                  <optgroup label="Image recipes">
                    {imageChains.map((item) => (
                      <option key={item.name} value={item.name}>
                        {item.label}
                      </option>
                    ))}
                  </optgroup>
                )}
                {videoChains.length > 0 && (
                  <optgroup label="Video recipes">
                    {videoChains.map((item) => (
                      <option key={item.name} value={item.name}>
                        {item.label}
                      </option>
                    ))}
                  </optgroup>
                )}
              </select>
              <ChevronDown
                size={16}
                className="pointer-events-none absolute right-3 top-2.5 text-stone-400"
              />
            </div>
            <p className="mt-1 text-[11px] leading-relaxed text-stone-400">
              {selectedChain?.description || "Select a chain"}
            </p>
          </div>

          <div>
            <label className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-stone-600">
              Model
              {selectedModel && <InfoTip text={selectedModel.best_for} />}
            </label>
            <div className="relative">
              <select
                value={model}
                onChange={(event) => setModel(event.target.value)}
                className="field appearance-none pr-9"
              >
                {imageModels.length > 0 && (
                  <optgroup label="Image models">
                    {imageModels.map((item) => (
                      <option key={item.name} value={item.name}>
                        {item.label}
                      </option>
                    ))}
                  </optgroup>
                )}
                {videoModels.length > 0 && (
                  <optgroup label="Video models">
                    {videoModels.map((item) => (
                      <option key={item.name} value={item.name}>
                        {item.label}
                      </option>
                    ))}
                  </optgroup>
                )}
              </select>
              <ChevronDown
                size={16}
                className="pointer-events-none absolute right-3 top-2.5 text-stone-400"
              />
            </div>
            <p className="mt-1 text-[11px] capitalize text-stone-400">
              {selectedModel
                ? `${selectedModel.label} · ${selectedModel.output} · ${selectedModel.quality} quality · ${selectedModel.speed} · ~${selectedModel.size_gb} GB · ${selectedModel.best_for}`
                : "Loading model info…"}
            </p>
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
            {busy ? <Loader2 size={16} className="animate-spin" /> : <Sparkles size={16} />}
            {busy ? "Working…" : "Generate"}
          </button>
          {error && <span className="text-xs text-rose-600">{error}</span>}
        </div>
      </div>
    </section>
  );
}
