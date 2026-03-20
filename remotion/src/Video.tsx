import React from "react";
import { AbsoluteFill, Audio, Sequence } from "remotion";
import { RenderPayload } from "./types";
import { SceneRouter } from "./scenes/SceneRouter";
import { TransitionRouter } from "./transitions/TransitionRouter";

export const Video: React.FC<RenderPayload> = (props) => {
  const { scenes, audio, style } = props;

  if (!scenes || scenes.length === 0) {
    return (
      <AbsoluteFill
        style={{ backgroundColor: style.backgroundColor || "#000" }}
      />
    );
  }

  // Calculate start frames for each scene accounting for transition overlaps
  const sceneStartFrames: number[] = [];
  let currentStart = 0;
  for (let i = 0; i < scenes.length; i++) {
    sceneStartFrames.push(currentStart);
    if (i < scenes.length - 1) {
      currentStart +=
        scenes[i].durationInFrames - scenes[i].transitionDurationInFrames;
    } else {
      currentStart += scenes[i].durationInFrames;
    }
  }

  const totalDuration = currentStart;

  return (
    <AbsoluteFill style={{ backgroundColor: style.backgroundColor || "#000" }}>
      {/* Scene sequences */}
      {scenes.map((scene, index) => (
        <Sequence
          key={`scene-${scene.sceneNumber}`}
          from={sceneStartFrames[index]}
          durationInFrames={scene.durationInFrames}
        >
          <SceneRouter scene={scene} style={style} />

          {/* Transition overlay with next scene */}
          {index < scenes.length - 1 &&
            scene.transitionDurationInFrames > 0 && (
              <Sequence
                from={
                  scene.durationInFrames - scene.transitionDurationInFrames
                }
                durationInFrames={scene.transitionDurationInFrames}
              >
                <TransitionRouter
                  transition={scenes[index + 1].transition || "crossfade"}
                  durationInFrames={scene.transitionDurationInFrames}
                >
                  <SceneRouter scene={scenes[index + 1]} style={style} />
                </TransitionRouter>
              </Sequence>
            )}
        </Sequence>
      ))}

      {/* Scene audio tracks */}
      {scenes.map((scene, index) => {
        if (!scene.audioPath) return null;
        return (
          <Sequence
            key={`audio-${scene.sceneNumber}`}
            from={sceneStartFrames[index]}
            durationInFrames={scene.durationInFrames}
          >
            <Audio src={scene.audioPath} volume={1} />
          </Sequence>
        );
      })}

      {/* Background music */}
      {audio.backgroundMusicPath && (
        <Sequence from={0} durationInFrames={totalDuration}>
          <Audio
            src={audio.backgroundMusicPath}
            volume={audio.musicVolume}
            loop
          />
        </Sequence>
      )}
    </AbsoluteFill>
  );
};
