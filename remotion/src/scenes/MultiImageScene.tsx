import React from "react";
import {
  AbsoluteFill,
  Img,
  useCurrentFrame,
  useVideoConfig,
  spring,
} from "remotion";
import { StyleConfig } from "../types";

interface MultiImageSceneProps {
  imagePaths: string[];
  durationInFrames: number;
  style: StyleConfig;
}

export const MultiImageScene: React.FC<MultiImageSceneProps> = ({
  imagePaths,
  durationInFrames,
  style,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const images = imagePaths.slice(0, 4);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: style.backgroundColor,
        display: "flex",
        flexWrap: "wrap",
        padding: 8,
        gap: 8,
      }}
    >
      {images.map((imgPath, index) => {
        const delay = index * 8;
        const scaleValue = spring({
          frame: Math.max(0, frame - delay),
          fps,
          config: {
            mass: 0.8,
            damping: 12,
            stiffness: 200,
          },
        });

        return (
          <div
            key={index}
            style={{
              width: "calc(50% - 4px)",
              height: "calc(50% - 4px)",
              overflow: "hidden",
              borderRadius: 8,
              transform: `scale(${scaleValue})`,
            }}
          >
            {imgPath && (
              <Img
                src={imgPath}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                }}
              />
            )}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
