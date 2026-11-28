"""Command-line entry points for the visionlab package."""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from ..core.config import LOCAL_MODEL_REPOS, MODEL_REGISTRY, SETTINGS, model_spec
from ..core.generator import generate_animation, generate_cogvideo, load_generator
from ..core.logging_config import logger
from ..core.media import concat_clips, encode_frames, make_clip
from ..core import gan
from ..pipelines.chains import CHAINS, run_chain
from ..pipelines.discover import discover
from ..pipelines.enhance import enhance
from ..pipelines.evolve import evolve, learn_concept
from ..pipelines.fetch import fetch_models
from ..pipelines.inspect import motion_report, watch


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="visionlab", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("version", help="print the version and git commit of this checkout")

    p = sub.add_parser("rag-reindex", help="re-embed stored memory cases")

    p = sub.add_parser("render", help="render a designed Reel with Remotion")
    p.add_argument("--image", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", default="Made with visionlab")
    p.add_argument("--accent", default="#0d9488")
    p.add_argument("--out", default="data/reel.mp4")

    p = sub.add_parser("monitor", help="follow job progress live from the database")
    p.add_argument("--interval", type=int, default=3)

    p = sub.add_parser("serve", help="start the dashboard API")
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=8000)

    p = sub.add_parser("fetch", help="clone model weights with git-lfs")
    p.add_argument("--model", action="append", choices=sorted(LOCAL_MODEL_REPOS),
                   help="model to fetch; repeat for several")
    p.add_argument("--all", action="store_true", help="fetch every known model")

    p = sub.add_parser("discover", help="find the best online video thumbnail")
    p.add_argument("--query", required=True)
    p.add_argument("--goal", default=None)
    p.add_argument("--out", default="online_reference.png")
    p.add_argument("--limit", type=int, default=8)

    p = sub.add_parser("learn", help="learn a concept brief from a video")
    p.add_argument("--video", required=True)
    p.add_argument("--out", default="concept.png")

    p = sub.add_parser("evolve", help="self-improving image generation")
    p.add_argument("--goal", required=True)
    p.add_argument("--reference", default=None)
    p.add_argument("--out", default="evolved.png")
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--candidates", type=int, default=4)
    p.add_argument("--size", type=int, default=SETTINGS.default_size)
    p.add_argument("--steps", type=int, default=SETTINGS.default_steps)
    p.add_argument("--generator", choices=["pixart", "sdxl"], default="pixart")
    p.add_argument("--model", choices=sorted(MODEL_REGISTRY), default=None,
                   help="named model; overrides --generator and default steps")
    p.add_argument("--seed", type=int, default=0)

    p = sub.add_parser("animate", help="generate a clip with real subject motion")
    p.add_argument("--prompt", required=True)
    p.add_argument("--negative-prompt",
                   default="blurry, low quality, distorted, watermark, text")
    p.add_argument("--out", default="animation.mp4")
    p.add_argument("--frames", type=int, default=16)
    p.add_argument("--steps", type=int, default=20)
    p.add_argument("--size", type=int, default=256)
    p.add_argument("--fps", type=int, default=8)
    p.add_argument("--seed", type=int)
    p.add_argument(
        "--model",
        choices=[name for name, spec in MODEL_REGISTRY.items() if spec["kind"] == "video"],
        default="animate-sd15",
    )

    p = sub.add_parser("remix", help="create a new video from a learned concept brief")
    p.add_argument("--concept", default="concept.json")
    p.add_argument("--goal", default=None)
    p.add_argument("--out", default="remix.png")
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--candidates", type=int, default=3)
    p.add_argument("--size", type=int, default=SETTINGS.default_size)
    p.add_argument("--steps", type=int, default=SETTINGS.default_steps)
    p.add_argument("--seed", type=int, default=0)

    p = sub.add_parser("watch", help="ask a VLM about frames of a video")
    p.add_argument("--video", required=True)
    p.add_argument("--question", default="Describe what is visible in this frame.")
    p.add_argument("--fps", type=float, default=1.0)
    p.add_argument("--max-frames", type=int, default=20)
    p.add_argument("--summary", action="store_true")
    p.add_argument("--out", default=None)

    p = sub.add_parser("motion", help="print a frame-to-frame motion timeline")
    p.add_argument("--video", required=True)
    p.add_argument("--fps", type=float, default=2.0)
    p.add_argument("--max-frames", type=int, default=12)

    p = sub.add_parser("gan-train", help="train the few-MB DCGAN")
    p.add_argument("--data", required=True)
    p.add_argument("--out", default="generator.pt")
    p.add_argument("--epochs", type=int, default=50)
    p.add_argument("--batch-size", type=int, default=32)

    p = sub.add_parser("gan-sample", help="sample images from a trained DCGAN")
    p.add_argument("--checkpoint", default="generator.pt")
    p.add_argument("--out", default="gan_samples.png")
    p.add_argument("--count", type=int, default=16)
    p.add_argument("--seed", type=int)

    p = sub.add_parser("enhance", help="polish an existing image with img2img")
    p.add_argument("--image", required=True)
    p.add_argument("--goal", required=True)
    p.add_argument("--out", default="data/enhanced.png")
    p.add_argument("--strength", type=float, default=0.3)
    p.add_argument("--steps", type=int, default=6)
    p.add_argument("--seed", type=int)

    p = sub.add_parser("run", help="run a named chain of steps")
    p.add_argument("--chain", required=True, choices=sorted(CHAINS))
    p.add_argument("--goal", required=True)
    p.add_argument("--reference", default=None)
    p.add_argument("--out-dir", default="data")
    p.add_argument("--model", choices=sorted(MODEL_REGISTRY), default="pixart")
    p.add_argument("--size", type=int, default=768)
    p.add_argument("--steps", type=int, default=None)
    p.add_argument("--candidates", type=int, default=2)
    p.add_argument("--rounds", type=int, default=1)
    p.add_argument("--strength", type=float, default=0.3)
    p.add_argument("--motion", default="zoom-in")

    p = sub.add_parser("video", help="turn stills into a moving clip")
    p.add_argument("--image", action="append", required=True)
    p.add_argument("--out", default="product_video.mp4")
    p.add_argument("--duration", type=float, default=3.0)
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--zoom", type=float, default=0.10)
    p.add_argument("--motion", default="zoom-in",
                   choices=["zoom-in", "zoom-out", "pan-left", "pan-right",
                            "tilt-up", "tilt-down"])
    p.add_argument("--smooth", action="store_true")
    return parser


def _run_animate(args) -> None:
    loader = model_spec(args.model)["loader"]
    pipe, device = load_generator(loader)
    if loader == "cogvideo":
        frames = generate_cogvideo(
            pipe, device, args.prompt,
            frames=args.frames, steps=args.steps, seed=args.seed,
        )
    else:
        frames = generate_animation(
            pipe, device, args.prompt, args.negative_prompt,
            frames=args.frames, steps=args.steps, seed=args.seed, size=args.size,
        )
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for index, frame in enumerate(frames):
            path = Path(tmp) / f"frame_{index:04d}.png"
            frame.save(path)
            paths.append(path)
        encode_frames(paths, args.out, args.fps)
    logger.info("Saved %s", args.out)


def _run_video(args) -> None:
    width, height = (int(part) for part in args.size.lower().split("x"))
    with tempfile.TemporaryDirectory() as tmp:
        clips = []
        for index, image in enumerate(args.image):
            clip = Path(tmp) / f"clip_{index:03d}.mp4"
            make_clip(image, clip, duration=args.duration, fps=args.fps,
                      size=(width, height), zoom=args.zoom, motion=args.motion,
                      smooth=args.smooth)
            clips.append(clip)
        concat_clips(clips, args.out)
    logger.info("Saved %s", args.out)


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    if args.command == "version":
        from ..version import version_info
        info = version_info()
        print(f"visionlab {info['version']} ({info['commit']})")
    elif args.command == "render":
        from ..core.render import render_reel
        path = render_reel(
            args.image, args.out, title=args.title,
            subtitle=args.subtitle, accent=args.accent,
        )
        logger.info("Saved %s", path)
    elif args.command == "rag-reindex":
        from ..server.db import SESSION_FACTORY
        from ..server.rag import reindex
        with SESSION_FACTORY() as session:
            logger.info("Reindexed %d memory cases", reindex(session))
    elif args.command == "monitor":
        from ..server.monitor import follow
        follow(args.interval)
    elif args.command == "serve":
        import uvicorn
        uvicorn.run("visionlab.server.api:app", host=args.host, port=args.port)
    elif args.command == "fetch":
        names = list(LOCAL_MODEL_REPOS) if args.all else (args.model or [])
        if not names:
            raise SystemExit("Specify --model or --all")
        for path in fetch_models(names):
            logger.info("Fetched %s", path)
    elif args.command == "discover":
        best = discover(args.query, args.out, args.goal, args.limit)
        logger.info("Best reference: %s", best["title"])
    elif args.command == "learn":
        learn_concept(args.video, args.out)
    elif args.command == "evolve":
        generator = args.generator
        steps = args.steps
        if args.model:
            spec = model_spec(args.model)
            if spec["kind"] != "image":
                raise SystemExit(f"Model {args.model} is not an image model")
            generator = spec["loader"]
            steps = steps or spec["steps"]
        report = evolve(args.goal, args.reference, args.out, rounds=args.rounds,
                        candidates=args.candidates, size=args.size, steps=steps,
                        generator_kind=generator, seed=args.seed)
        logger.info("Best score: %s", report["scores"]["total"])
    elif args.command == "enhance":
        path = enhance(args.image, args.goal, args.out, strength=args.strength,
                       steps=args.steps, seed=args.seed)
        logger.info("Saved %s", path)
    elif args.command == "run":
        context = run_chain(
            args.chain, args.goal, reference=args.reference,
            out_dir=args.out_dir, model=args.model, size=args.size,
            steps=args.steps, candidates=args.candidates, rounds=args.rounds,
            strength=args.strength, motion=args.motion,
        )
        logger.info("Chain finished: %s", list(context))
    elif args.command == "remix":
        import json
        from pathlib import Path
        data = json.loads(Path(args.concept).read_text(encoding="utf-8"))
        goal = args.goal or data.get("PROMPT") or data.get("prompt")
        if not goal:
            raise SystemExit("Concept brief has no PROMPT field")
        reference = data.get("keyframe")
        report = evolve(goal, reference, args.out, rounds=args.rounds,
                        candidates=args.candidates, size=args.size,
                        steps=args.steps, seed=args.seed)
        logger.info("Best score: %s", report["scores"]["total"])
    elif args.command == "watch":
        results = watch(args.video, args.question, fps=args.fps,
                        max_frames=args.max_frames, summary=args.summary,
                        out=args.out)
        for item in results:
            logger.info("%s: %s", item["timestamp_s"], item["answer"])
    elif args.command == "motion":
        for line in motion_report(args.video, fps=args.fps,
                                  max_frames=args.max_frames):
            logger.info("%s", line)
    elif args.command == "gan-train":
        gan.train(args.data, args.out, epochs=args.epochs,
                  batch_size=args.batch_size)
    elif args.command == "gan-sample":
        gan.sample(args.checkpoint, args.out, count=args.count, seed=args.seed)
    elif args.command == "animate":
        _run_animate(args)
    elif args.command == "video":
        _run_video(args)


if __name__ == "__main__":
    main()
