import React from "react";
import { AbsoluteFill } from "remotion";

interface CrossFadeProps {
  progress: number;
  children: React.ReactNode;
}

export const CrossFade: React.FC<CrossFadeProps> = ({
  progress,
  children,
}) => {
  return (
    <AbsoluteFill style={{ opacity: progress }}>
      {children}
    </AbsoluteFill>
  );
};
