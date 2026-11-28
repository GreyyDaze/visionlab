import type { ChainSpec, ModelSpec } from "./types";

// Offline fallbacks only. The real lists come from the API when it is online.
export const FALLBACK_MODELS: ModelSpec[] = [
  { name: "pixart", kind: "image", loader: "pixart", steps: 25, size_gb: 3, quality: "good", speed: "medium" },
  { name: "sdxl-lcm", kind: "image", loader: "sdxl", steps: 6, size_gb: 7, quality: "high", speed: "fast" },
  { name: "sdxl-turbo", kind: "image", loader: "sdxl-turbo", steps: 1, size_gb: 7, quality: "draft", speed: "very-fast" },
  { name: "animate-sd15", kind: "video", loader: "animate", steps: 20, size_gb: 4, quality: "draft", speed: "medium" },
];

export const FALLBACK_CHAINS: ChainSpec[] = [
  { name: "simple-reel", description: "Generate an image, then make a moving clip." },
  { name: "concept-copy", description: "Learn from a reference video and remix it." },
  { name: "quality-polish", description: "Generate a still, enhance it, then make a Reel." },
  { name: "best-concept", description: "Find a reference online, learn, generate and polish." },
  { name: "motion-reel", description: "Generate an image, then animate the subject." },
];
