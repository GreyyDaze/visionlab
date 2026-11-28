import { Download, FolderOpen } from "lucide-react";
import type { Asset } from "../types";

export default function AssetsCard({
  assets,
  onDownload,
}: {
  assets: Asset[];
  onDownload: (id: number) => void;
}) {
  return (
    <section className="card p-5 lg:col-span-3">
      <div className="flex items-center gap-2">
        <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
          <FolderOpen size={17} />
        </div>
        <div>
          <h2 className="text-base font-semibold tracking-tight">Assets</h2>
          <p className="text-xs text-stone-500">Generated files from your jobs</p>
        </div>
      </div>

      <div className="mt-4 divide-y divide-stone-100">
        {assets.length === 0 && (
          <p className="py-10 text-center text-sm text-stone-400">
            No assets yet. Generate something first.
          </p>
        )}
        {assets.map((asset) => (
          <div
            key={asset.id}
            className="flex items-center justify-between py-3 text-sm"
          >
            <div>
              <span className="font-medium capitalize text-stone-800">
                {asset.kind}
              </span>
              <span className="ml-2 text-xs text-stone-400">
                {(asset.size / 1024).toFixed(0)} KB
              </span>
            </div>
            <button
              onClick={() => onDownload(asset.id)}
              className="btn-soft text-xs"
            >
              <Download size={14} />
              Download
            </button>
          </div>
        ))}
      </div>
    </section>
  );
}
