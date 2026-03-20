import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { StyleConfig } from "../types";

interface ProgressBarProps {
  currentScene: number;
  totalScenes: number;
  style: StyleConfig;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({
  currentScene,
  totalScenes,
  style,
}) => {
  const progress = totalScenes > 0 ? ((currentScene + 1) / totalScenes) * 100 : 0;

  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          width: "100%",
          height: 4,
          backgroundColor: "rgba(255,255,255,0.2)",
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${progress}%`,
            backgroundColor: style.accentColor,
            transition: "width 0.3s ease",
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
