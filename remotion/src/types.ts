export interface RenderPayload {
  videoId: number;
  width: number;
  height: number;
  fps: number;
  scenes: SceneData[];
  audio: AudioConfig;
  style: StyleConfig;
  outputPath: string;
}

export interface SceneData {
  sceneNumber: number;
  durationInFrames: number;
  visualStyle: string;
  transition: string;
  transitionDurationInFrames: number;
  textOverlay: string;
  textAnimation: string;
  imagePaths: string[];
  audioPath: string;
  audioDurationMs: number;
}

export interface AudioConfig {
  backgroundMusicPath: string | null;
  musicVolume: number;
}

export interface StyleConfig {
  fontFamily: string;
  primaryColor: string;
  backgroundColor: string;
  accentColor: string;
}
