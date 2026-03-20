import React from "react";
import {
  Img,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";

type RevealAnimation = "scale_up" | "blur_to_sharp" | "clip_reveal";

interface ImageRevealProps {
  src: string;
  animation: RevealAnimation;
  durationInFrames: number;
}

export const ImageReveal: React.FC<ImageRevealProps> = ({
  src,
  animation,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  switch (animation) {
    case "scale_up": {
      const springValue = spring({
        frame,
        fps,
        config: {
          mass: 0.8,
          damping: 12,
          stiffness: 200,
        },
      });

      const scale = interpolate(springValue, [0, 1], [1.1, 1.0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });

      const opacity = interpolate(springValue, [0, 1], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });

      return (
        <Img
          src={src}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${scale})`,
            opacity,
          }}
        />
      );
    }

    case "blur_to_sharp": {
      const blur = interpolate(frame, [0, Math.min(20, durationInFrames)], [10, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });

      return (
        <Img
          src={src}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            filter: `blur(${blur}px)`,
          }}
        />
      );
    }

    case "clip_reveal": {
      const progress = interpolate(frame, [0, Math.min(25, durationInFrames)], [0, 100], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });

      return (
        <Img
          src={src}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            clipPath: `circle(${progress}% at 50% 50%)`,
          }}
        />
      );
    }

    default:
      return (
        <Img
          src={src}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
          }}
        />
      );
  }
};
