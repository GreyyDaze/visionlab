import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export type ReelProps = {
  image: string;
  title: string;
  subtitle: string;
  accent: string;
};

export const ProductReel = ({ image, title, subtitle, accent }: ReelProps) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const scale = interpolate(frame, [0, durationInFrames], [1.05, 1.14], {
    extrapolateRight: "clamp",
  });
  const titleIn = spring({ frame, fps, config: { damping: 200 } });
  const fade = interpolate(frame, [0, 12], [0, 1], {
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#faf9f7" }}>
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <Img
          src={staticFile(image)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${scale})`,
          }}
        />
      </AbsoluteFill>

      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,0.28) 0%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.55) 100%)",
        }}
      />

      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          padding: 72,
          opacity: fade,
        }}
      >
        <div
          style={{
            transform: `translateY(${(1 - titleIn) * 40}px)`,
            color: "white",
            fontFamily: "Inter, sans-serif",
          }}
        >
          <div
            style={{
              width: 64,
              height: 6,
              borderRadius: 3,
              backgroundColor: accent,
              marginBottom: 28,
            }}
          />
          <div style={{ fontSize: 68, fontWeight: 700, lineHeight: 1.05 }}>
            {title}
          </div>
          <div
            style={{
              marginTop: 18,
              fontSize: 30,
              color: "rgba(255,255,255,0.82)",
            }}
          >
            {subtitle}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
