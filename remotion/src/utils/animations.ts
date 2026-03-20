import { spring } from "remotion";

/**
 * Standard spring config for smooth animations.
 */
export function smoothSpring(frame: number, fps: number): number {
  return spring({
    frame,
    fps,
    config: {
      mass: 0.8,
      damping: 15,
      stiffness: 200,
    },
  });
}

/**
 * Slower, gentler spring for subtle animations.
 */
export function gentleSpring(frame: number, fps: number): number {
  return spring({
    frame,
    fps,
    config: {
      mass: 1.2,
      damping: 20,
      stiffness: 100,
    },
  });
}

/**
 * Spring with overshoot for bounce effects.
 */
export function bounceSpring(frame: number, fps: number): number {
  return spring({
    frame,
    fps,
    config: {
      mass: 0.5,
      damping: 8,
      stiffness: 200,
      overshootClamping: false,
    },
  });
}
