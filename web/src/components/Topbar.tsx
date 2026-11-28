import { Bell, Search, SlidersHorizontal } from "lucide-react";

export default function Topbar({
  token,
  onToken,
}: {
  token: string;
  onToken: (value: string) => void;
}) {
  return (
    <header className="mb-6 flex flex-wrap items-start justify-between gap-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Hello, creator</h1>
        <p className="mt-1 text-sm text-stone-500">
          Here's what's happening in your studio today.
        </p>
      </div>

      <div className="flex items-center gap-2">
        <div className="relative hidden lg:block">
          <Search
            size={16}
            className="pointer-events-none absolute left-3 top-2.5 text-stone-400"
          />
          <input
            className="field w-56 pl-9"
            placeholder="Search jobs"
            readOnly
          />
        </div>
        <button className="btn-soft px-2" aria-label="Notifications">
          <Bell size={17} />
        </button>
        <button className="btn-soft px-2" aria-label="Customize">
          <SlidersHorizontal size={17} />
        </button>
        <input
          type="password"
          value={token}
          onChange={(event) => onToken(event.target.value)}
          placeholder="API token"
          className="field w-44"
        />
        <button className="btn-soft">Customize</button>
      </div>
    </header>
  );
}
