import { Composition } from "remotion";
import { ProductReel, type ReelProps } from "./ProductReel";

const props: ReelProps = {
  image: "product.png",
  title: "Your product",
  subtitle: "Made with visionlab",
  accent: "#0d9488",
};

export const RemotionRoot = () => (
  <Composition
    id="ProductReel"
    component={ProductReel}
    durationInFrames={120}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={props}
  />
);
