import { useEffect, useState } from "react";
import { assetPreviewUrl } from "../api";
import type { Asset } from "../types";

export default function AssetPreview({
  token,
  asset,
  compact = false,
}: {
  token: string;
  asset: Asset;
  compact?: boolean;
}) {
  const [url, setUrl] = useState("");
  const mime = asset.mime || "";
  const isVideo = asset.kind === "video" || mime.startsWith("video/");
  const isImage =
    !isVideo &&
    (asset.kind === "image" ||
      asset.kind === "reference" ||
      mime.startsWith("image/"));

  useEffect(() => {
    if (!isVideo && !isImage) return;
    let active = true;
    let created = "";
    assetPreviewUrl(token, asset.id, isVideo ? "video/mp4" : "image/png")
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
  }, [token, asset.id, isVideo, isImage]);

  if (!url) return null;
  const size = compact ? "h-16" : "h-44";
  const style = `w-full rounded-lg border border-stone-200 bg-stone-100 object-cover ${size}`;

  return isVideo ? (
    <video src={url} controls className={style} />
  ) : (
    <img src={url} alt="Generated result" className={style} />
  );
}
