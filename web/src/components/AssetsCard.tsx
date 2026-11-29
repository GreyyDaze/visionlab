import { Download, FolderOpen, Trash2 } from "lucide-react";
import type { Asset } from "../types";
import AssetPreview from "./AssetPreview";

export default function AssetsCard({
  token,
  assets,
  onDownload,
  onDelete,
}: {
  token: string;
  assets: Asset[];
  onDownload: (id: number) => void;
  onDelete: (id: number) => void;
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
            className="flex items-center justify-between gap-3 py-3 text-sm"
          >
            <div className="flex min-w-0 items-center gap-3">
              {asset.kind === "image" && (
                <div className="w-24 shrink-0">
                  <AssetPreview token={token} id={asset.id} kind={asset.kind} compact />
                </div>
              )}
              <div>
                <span className="font-medium capitalize text-stone-800">
                  {asset.kind}
                </span>
                <span className="ml-2 text-xs text-stone-400">
                  {(asset.size / 1024).toFixed(0)} KB
                </span>
              </div>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => onDownload(asset.id)}
                className="btn-soft text-xs"
              >
                <Download size={14} />
                Download
              </button>
              <button
                onClick={() => onDelete(asset.id)}
                className="btn-soft text-xs text-rose-600"
              >
                <Trash2 size={14} />
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
