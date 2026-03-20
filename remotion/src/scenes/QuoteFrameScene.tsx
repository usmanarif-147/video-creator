import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  spring,
} from "remotion";
import { StyleConfig } from "../types";
import { AnimatedText } from "../components/AnimatedText";

interface QuoteFrameSceneProps {
  textOverlay: string;
  durationInFrames: number;
  style: StyleConfig;
}

export const QuoteFrameScene: React.FC<QuoteFrameSceneProps> = ({
  textOverlay,
  durationInFrames,
  style,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const quoteScale = spring({
    frame,
    fps,
    config: {
      mass: 0.8,
      damping: 10,
      stiffness: 100,
    },
  });

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(135deg, ${style.backgroundColor} 0%, ${style.accentColor} 100%)`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "10%",
      }}
    >
      {/* Large animated quote marks */}
      <div
        style={{
          position: "absolute",
          top: "15%",
          left: "10%",
          fontSize: 200,
          fontFamily: "Georgia, serif",
          color: "rgba(255,255,255,0.15)",
          transform: `scale(${quoteScale})`,
          lineHeight: 1,
        }}
      >
        {"\u201C"}
      </div>
      <div
        style={{
          position: "absolute",
          bottom: "15%",
          right: "10%",
          fontSize: 200,
          fontFamily: "Georgia, serif",
          color: "rgba(255,255,255,0.15)",
          transform: `scale(${quoteScale})`,
          lineHeight: 1,
        }}
      >
        {"\u201D"}
      </div>

      {/* Quote text */}
      <AnimatedText
        text={textOverlay}
        animation="typewriter"
        style={style}
        durationInFrames={durationInFrames}
      />
    </AbsoluteFill>
  );
};
