import { useEffect, useState } from "react";
import { assetPreviewUrl } from "../api";

export default function AssetPreview({
  token,
  id,
  kind,
  compact = false,
}: {
  token: string;
  id: number;
  kind: string;
  compact?: boolean;
}) {
  const [url, setUrl] = useState("");

  useEffect(() => {
    if (kind !== "image") return;
    let active = true;
    let created = "";
    assetPreviewUrl(token, id)
      .then((value) => {
        created = value;
        if (active) setUrl(value);
        else URL.revokeObjectURL(value);
      })
      .catch(() => undefined);
    return () => {
      active = false;
      if (created) URL.revokeObjectURL(created);
    };
  }, [token, id, kind]);

  if (kind !== "image" || !url) return null;
  return (
    <img
      src={url}
      alt="Generated result"
      className={`w-full rounded-lg border border-stone-200 bg-stone-100 object-cover ${
        compact ? "h-16" : "mt-3 h-44"
      }`}
    />
  );
}
