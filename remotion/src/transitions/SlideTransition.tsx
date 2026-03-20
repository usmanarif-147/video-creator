import React from "react";
import { AbsoluteFill, interpolate } from "remotion";

type SlideDirection = "left" | "right" | "up" | "down";

interface SlideTransitionProps {
  progress: number;
  direction: SlideDirection;
  children: React.ReactNode;
}

export const SlideTransition: React.FC<SlideTransitionProps> = ({
  progress,
  direction,
  children,
}) => {
  let translateX = 0;
  let translateY = 0;

  switch (direction) {
    case "left":
      translateX = interpolate(progress, [0, 1], [100, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
      break;
    case "right":
      translateX = interpolate(progress, [0, 1], [-100, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
      break;
    case "up":
      translateY = interpolate(progress, [0, 1], [100, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
      break;
    case "down":
      translateY = interpolate(progress, [0, 1], [-100, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
      break;
  }

  return (
    <AbsoluteFill
      style={{
        transform: `translate(${translateX}%, ${translateY}%)`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
