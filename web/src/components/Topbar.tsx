export default function Topbar({
  title,
  subtitle,
  token,
  onToken,
}: {
  title: string;
  subtitle: string;
  token: string;
  onToken: (value: string) => void;
}) {
  return (
    <header className="mb-6 flex flex-wrap items-start justify-between gap-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        <p className="mt-1 text-sm text-stone-500">{subtitle}</p>
      </div>
      <input
        type="password"
        value={token}
        onChange={(event) => onToken(event.target.value)}
        placeholder="API token"
        className="field w-48"
      />
    </header>
  );
}
