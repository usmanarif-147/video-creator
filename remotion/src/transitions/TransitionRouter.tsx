import React from "react";
import { useCurrentFrame, interpolate } from "remotion";
import { CrossFade } from "./CrossFade";
import { SlideTransition } from "./SlideTransition";
import { WipeTransition } from "./WipeTransition";

interface TransitionRouterProps {
  transition: string;
  durationInFrames: number;
  children: React.ReactNode;
}

export const TransitionRouter: React.FC<TransitionRouterProps> = ({
  transition,
  durationInFrames,
  children,
}) => {
  const frame = useCurrentFrame();

  const progress = interpolate(frame, [0, durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  switch (transition) {
    case "crossfade":
      return <CrossFade progress={progress}>{children}</CrossFade>;

    case "slide_left":
      return (
        <SlideTransition progress={progress} direction="left">
          {children}
        </SlideTransition>
      );

    case "slide_right":
      return (
        <SlideTransition progress={progress} direction="right">
          {children}
        </SlideTransition>
      );

    case "slide_up":
      return (
        <SlideTransition progress={progress} direction="up">
          {children}
        </SlideTransition>
      );

    case "slide_down":
      return (
        <SlideTransition progress={progress} direction="down">
          {children}
        </SlideTransition>
      );

    case "wipe":
      return <WipeTransition progress={progress}>{children}</WipeTransition>;

    default:
      return <CrossFade progress={progress}>{children}</CrossFade>;
  }
};
