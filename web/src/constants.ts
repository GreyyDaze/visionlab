import type { ChainSpec, ModelSpec } from "./types";

// Offline fallbacks only. The real lists come from the API when it is online.
export const FALLBACK_MODELS: ModelSpec[] = [
  { name: "pixart", label: "PixArt Sigma", kind: "image", output: "image", best_for: "Lightweight 1024px product stills.", loader: "pixart", steps: 25, size_gb: 3, quality: "good", speed: "medium" },
  { name: "sdxl-lcm", label: "SDXL + LCM", kind: "image", output: "image", best_for: "Best all-round quality, fast generation.", loader: "sdxl", steps: 6, size_gb: 7, quality: "high", speed: "fast" },
  { name: "sdxl-turbo", label: "SDXL Turbo", kind: "image", output: "image", best_for: "Quick drafts and previews.", loader: "sdxl-turbo", steps: 1, size_gb: 7, quality: "draft", speed: "very-fast" },
  { name: "sd35-medium", label: "SD 3.5 Medium", kind: "image", output: "image", best_for: "Tricky prompts and precise concepts.", loader: "sd35", steps: 25, size_gb: 8, quality: "high", speed: "medium" },
  { name: "flux-schnell", label: "FLUX.1 schnell", kind: "image", output: "image", best_for: "Strongest prompt fidelity and cinematic detail.", loader: "flux", steps: 4, size_gb: 24, quality: "high", speed: "medium" },
  { name: "animate-sd15", label: "AnimateDiff", kind: "video", output: "video", best_for: "Cheap subject motion, low resolution.", loader: "animate", steps: 20, size_gb: 4, quality: "draft", speed: "medium" },
  { name: "cogvideox-2b", label: "CogVideoX 2B", kind: "video", output: "video", best_for: "Smoother motion, slower to render.", loader: "cogvideo", steps: 50, size_gb: 5, quality: "good", speed: "slow" },
];

export const FALLBACK_CHAINS: ChainSpec[] = [
  { name: "image-only", label: "Image only", output: "image", best_for: "When you just need a still image.", description: "Generate several images and keep the best one. No video." },
  { name: "image-polish", label: "Image + polish", output: "image", best_for: "When the image needs detail cleanup.", description: "Generate an image, then enhance that exact image. No video." },
  { name: "simple-reel", label: "Simple Reel", output: "video", best_for: "One product image into a quick clip.", description: "Generate an image, then make a moving clip." },
  { name: "concept-copy", label: "Concept Copy", output: "video", best_for: "Mimic a reference video's look.", description: "Learn from a reference video and remix it." },
  { name: "quality-polish", label: "Quality Polish", output: "video", best_for: "Highest-quality still before video.", description: "Generate a still, enhance it, then make a Reel." },
  { name: "best-concept", label: "Best Concept", output: "video", best_for: "Online inspiration remixed into video.", description: "Find a reference online, learn, generate and polish." },
  { name: "motion-reel", label: "Motion Reel", output: "video", best_for: "When the product itself must move.", description: "Generate an image, then animate the subject." },
];
