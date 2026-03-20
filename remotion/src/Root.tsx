import React from "react";
import { Composition } from "remotion";
import { Video } from "./Video";
import { RenderPayload } from "./types";
import { DEFAULT_WIDTH, DEFAULT_HEIGHT, DEFAULT_FPS } from "./constants";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="VideoCreator"
        component={Video}
        durationInFrames={1}
        fps={DEFAULT_FPS}
        width={DEFAULT_WIDTH}
        height={DEFAULT_HEIGHT}
        defaultProps={{
          videoId: 0,
          width: DEFAULT_WIDTH,
          height: DEFAULT_HEIGHT,
          fps: DEFAULT_FPS,
          scenes: [],
          audio: {
            backgroundMusicPath: null,
            musicVolume: 0.3,
          },
          style: {
            fontFamily: "Arial, sans-serif",
            primaryColor: "#ffffff",
            backgroundColor: "#000000",
            accentColor: "#ff6600",
          },
          outputPath: "",
        } satisfies RenderPayload}
        calculateMetadata={({ props }) => {
          const payload = props as RenderPayload;
          const fps = payload.fps || DEFAULT_FPS;
          const width = payload.width || DEFAULT_WIDTH;
          const height = payload.height || DEFAULT_HEIGHT;

          let totalDuration = 0;
          if (payload.scenes.length > 0) {
            for (let i = 0; i < payload.scenes.length; i++) {
              totalDuration += payload.scenes[i].durationInFrames;
              // Subtract transition overlap with next scene (except last scene)
              if (i < payload.scenes.length - 1) {
                totalDuration -= payload.scenes[i].transitionDurationInFrames;
              }
            }
          }

          // Ensure at least 1 frame
          totalDuration = Math.max(totalDuration, 1);

          return {
            durationInFrames: totalDuration,
            fps,
            width,
            height,
          };
        }}
      />
    </>
  );
};
