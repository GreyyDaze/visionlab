import { Brain, Loader2, Search } from "lucide-react";

export default function MemoryCard({
  query,
  setQuery,
  onSearch,
  results,
  busy,
}: {
  query: string;
  setQuery: (value: string) => void;
  onSearch: () => void;
  results: unknown[];
  busy: boolean;
}) {
  return (
    <section className="card p-5 lg:col-span-3">
      <div className="flex items-center gap-2">
        <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
          <Brain size={17} />
        </div>
        <div>
          <h2 className="text-base font-semibold tracking-tight">Memory</h2>
          <p className="text-xs text-stone-500">Search what the system learned</p>
        </div>
      </div>

      <div className="mt-5 flex gap-2">
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          className="field"
          placeholder="Search learned cases"
        />
        <button onClick={onSearch} className="btn-soft shrink-0">
          {busy ? <Loader2 size={15} className="animate-spin" /> : <Search size={15} />}
          {busy ? "Searching" : "Search"}
        </button>
      </div>

      <div className="mt-3 max-h-56 overflow-auto rounded-lg bg-stone-50 p-3">
        {results.length === 0 ? (
          <p className="text-xs text-stone-400">No results yet.</p>
        ) : (
          <pre className="whitespace-pre-wrap text-[11px] leading-relaxed text-stone-600">
            {JSON.stringify(results, null, 2)}
          </pre>
        )}
      </div>
    </section>
  );
}
