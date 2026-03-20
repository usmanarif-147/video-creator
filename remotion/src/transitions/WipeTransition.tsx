import React from "react";
import { AbsoluteFill, interpolate } from "remotion";

interface WipeTransitionProps {
  progress: number;
  children: React.ReactNode;
}

export const WipeTransition: React.FC<WipeTransitionProps> = ({
  progress,
  children,
}) => {
  const clipPercent = interpolate(progress, [0, 1], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        clipPath: `inset(0 ${100 - clipPercent}% 0 0)`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
