import React from "react";
import {
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";
import { StyleConfig } from "../types";

type TextAnimationType = "fly_in" | "typewriter" | "word_by_word" | "bounce";

interface AnimatedTextProps {
  text: string;
  animation: TextAnimationType;
  style: StyleConfig;
  durationInFrames: number;
}

export const AnimatedText: React.FC<AnimatedTextProps> = ({
  text,
  animation,
  style,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const baseStyle: React.CSSProperties = {
    fontFamily: style.fontFamily,
    color: style.primaryColor,
    fontSize: 48,
    fontWeight: "bold",
    textAlign: "center" as const,
    lineHeight: 1.4,
    textShadow: "0 2px 8px rgba(0,0,0,0.5)",
    maxWidth: "80%",
  };

  switch (animation) {
    case "fly_in": {
      const springValue = spring({
        frame,
        fps,
        config: {
          mass: 0.8,
          damping: 12,
          stiffness: 200,
        },
      });

      const translateY = interpolate(springValue, [0, 1], [80, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });

      const opacity = interpolate(springValue, [0, 1], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });

      return (
        <div
          style={{
            ...baseStyle,
            transform: `translateY(${translateY}px)`,
            opacity,
          }}
        >
          {text}
        </div>
      );
    }

    case "typewriter": {
      const charsToShow = Math.floor(
        interpolate(frame, [0, Math.min(durationInFrames * 0.7, durationInFrames)], [0, text.length], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      );

      return (
        <div style={baseStyle}>
          {text.slice(0, charsToShow)}
          {charsToShow < text.length && (
            <span
              style={{
                opacity: frame % (fps / 2) < fps / 4 ? 1 : 0,
                marginLeft: 2,
              }}
            >
              |
            </span>
          )}
        </div>
      );
    }

    case "word_by_word": {
      const words = text.split(" ");
      const framesPerWord = Math.max(1, Math.floor((durationInFrames * 0.6) / words.length));

      return (
        <div style={{ ...baseStyle, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 12px" }}>
          {words.map((word, index) => {
            const wordStart = index * framesPerWord;
            const opacity = interpolate(
              frame,
              [wordStart, wordStart + 8],
              [0, 1],
              {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              }
            );

            const translateY = interpolate(
              frame,
              [wordStart, wordStart + 8],
              [10, 0],
              {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              }
            );

            return (
              <span
                key={index}
                style={{
                  opacity,
                  transform: `translateY(${translateY}px)`,
                  display: "inline-block",
                }}
              >
                {word}
              </span>
            );
          })}
        </div>
      );
    }

    case "bounce": {
      const springValue = spring({
        frame,
        fps,
        config: {
          mass: 0.5,
          damping: 8,
          stiffness: 200,
          overshootClamping: false,
        },
      });

      return (
        <div
          style={{
            ...baseStyle,
            transform: `scale(${springValue})`,
          }}
        >
          {text}
        </div>
      );
    }

    default:
      return <div style={baseStyle}>{text}</div>;
  }
};
