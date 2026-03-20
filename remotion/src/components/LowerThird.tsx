import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";
import { StyleConfig } from "../types";

interface LowerThirdProps {
  text: string;
  style: StyleConfig;
  durationInFrames: number;
}

export const LowerThird: React.FC<LowerThirdProps> = ({
  text,
  style,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Bar slides in from left
  const barSpring = spring({
    frame,
    fps,
    config: {
      mass: 0.8,
      damping: 15,
      stiffness: 200,
    },
  });

  const barWidth = interpolate(barSpring, [0, 1], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Text fades in after bar animation
  const textOpacity = interpolate(frame, [10, 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Slide out before scene ends (last 15 frames)
  const slideOut = interpolate(
    frame,
    [durationInFrames - 15, durationInFrames],
    [0, 100],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          bottom: 80,
          left: 0,
          width: `${barWidth}%`,
          maxWidth: "60%",
          backgroundColor: style.primaryColor,
          padding: "16px 32px",
          transform: `translateX(-${slideOut}%)`,
          borderRadius: "0 4px 4px 0",
        }}
      >
        <div
          style={{
            fontFamily: style.fontFamily,
            fontSize: 28,
            color: style.backgroundColor,
            fontWeight: "bold",
            opacity: textOpacity,
            whiteSpace: "nowrap",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          {text}
        </div>
      </div>
    </AbsoluteFill>
  );
};
