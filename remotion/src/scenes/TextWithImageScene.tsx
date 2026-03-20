import React from "react";
import { AbsoluteFill, Img } from "remotion";
import { StyleConfig } from "../types";
import { AnimatedText } from "../components/AnimatedText";

interface TextWithImageSceneProps {
  imagePath: string;
  textOverlay: string;
  textAnimation: string;
  durationInFrames: number;
  style: StyleConfig;
}

export const TextWithImageScene: React.FC<TextWithImageSceneProps> = ({
  imagePath,
  textOverlay,
  textAnimation,
  durationInFrames,
  style,
}) => {
  return (
    <AbsoluteFill>
      {/* Darkened background image */}
      {imagePath && (
        <Img
          src={imagePath}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            filter: "brightness(0.4)",
          }}
        />
      )}

      {/* Text overlay centered */}
      <AbsoluteFill
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          padding: "10%",
        }}
      >
        <AnimatedText
          text={textOverlay}
          animation={textAnimation as any}
          style={style}
          durationInFrames={durationInFrames}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
