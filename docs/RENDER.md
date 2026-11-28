# Designed Reels with Remotion

`render/` contains a Remotion project that turns a generated still into a
1080×1920, 4-second Reel with camera motion, title and subtitle animation.

## Setup

```bash
cd render
npm install
```

Remotion is free for individuals and teams of up to 3 people, including
commercial use. Larger organizations require a Company License. It is
source-available, not OSI open source.

## Usage

```bash
python -m visionlab.cli render \
  --image data/product.png \
  --title "Ceramic mug" \
  --subtitle "Soft morning light" \
  --out data/reel.mp4
```

The command copies the image into `render/public/`, writes props, and runs the
Remotion render. Output is a standard H.264 MP4 suitable for Instagram.

## Customize

Edit `render/src/ProductReel.tsx` for layout and animation, and
`render/src/Root.tsx` for duration, fps and default props. Use
`npm run studio` in `render/` to preview interactively.
