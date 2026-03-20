import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  spring,
  interpolate,
} from "remotion";
import { StyleConfig } from "../types";

interface SubscribeCardProps {
  style: StyleConfig;
  durationInFrames: number;
}

export const SubscribeCard: React.FC<SubscribeCardProps> = ({
  style,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Scale in from center
  const scaleSpring = spring({
    frame,
    fps,
    config: {
      mass: 0.6,
      damping: 10,
      stiffness: 150,
    },
  });

  // Animated border rotation
  const borderRotation = interpolate(frame, [0, durationInFrames], [0, 360], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          transform: `scale(${scaleSpring})`,
          padding: 4,
          borderRadius: 20,
          background: `conic-gradient(from ${borderRotation}deg, ${style.accentColor}, ${style.primaryColor}, ${style.accentColor})`,
        }}
      >
        <div
          style={{
            backgroundColor: style.backgroundColor,
            borderRadius: 16,
            padding: "40px 80px",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 20,
          }}
        >
          {/* Channel icon placeholder */}
          <div
            style={{
              width: 80,
              height: 80,
              borderRadius: "50%",
              backgroundColor: style.accentColor,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 40,
              color: style.primaryColor,
            }}
          >
            &#9654;
          </div>

          <div
            style={{
              fontFamily: style.fontFamily,
              fontSize: 36,
              fontWeight: "bold",
              color: style.primaryColor,
            }}
          >
            Subscribe
          </div>

          <div
            style={{
              fontFamily: style.fontFamily,
              fontSize: 18,
              color: style.primaryColor,
              opacity: 0.7,
            }}
          >
            Like & Subscribe for more content
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
