import React from "react";
import { SceneData, StyleConfig } from "../types";
import { SingleImageScene } from "./SingleImageScene";
import { PanScene } from "./PanScene";
import { MultiImageScene } from "./MultiImageScene";
import { TextWithImageScene } from "./TextWithImageScene";
import { QuoteFrameScene } from "./QuoteFrameScene";

interface SceneRouterProps {
  scene: SceneData;
  style: StyleConfig;
}

export const SceneRouter: React.FC<SceneRouterProps> = ({ scene, style }) => {
  const { visualStyle, imagePaths, durationInFrames, textOverlay, textAnimation } = scene;

  switch (visualStyle) {
    case "single_image":
      return (
        <SingleImageScene
          imagePath={imagePaths[0] || ""}
          durationInFrames={durationInFrames}
          kenBurns={false}
          style={style}
        />
      );

    case "single_image_kenburns":
      return (
        <SingleImageScene
          imagePath={imagePaths[0] || ""}
          durationInFrames={durationInFrames}
          kenBurns={true}
          style={style}
        />
      );

    case "single_image_pan":
      return (
        <PanScene
          imagePath={imagePaths[0] || ""}
          durationInFrames={durationInFrames}
          style={style}
        />
      );

    case "multi_image":
      return (
        <MultiImageScene
          imagePaths={imagePaths}
          durationInFrames={durationInFrames}
          style={style}
        />
      );

    case "text_with_image":
      return (
        <TextWithImageScene
          imagePath={imagePaths[0] || ""}
          textOverlay={textOverlay}
          textAnimation={textAnimation}
          durationInFrames={durationInFrames}
          style={style}
        />
      );

    case "quote_frame":
      return (
        <QuoteFrameScene
          textOverlay={textOverlay}
          durationInFrames={durationInFrames}
          style={style}
        />
      );

    default:
      // Fallback to single image if style is unrecognized
      return (
        <SingleImageScene
          imagePath={imagePaths[0] || ""}
          durationInFrames={durationInFrames}
          kenBurns={false}
          style={style}
        />
      );
  }
};
