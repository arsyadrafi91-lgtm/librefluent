import { Easing, interpolate, spring } from "remotion";

export const FPS = 30;
export const TOTAL_FRAMES = 900; // 30.0 seconds @ 30fps

// Exact scene timeline (frames) — matched 1:1 with generate_audio.py sound design
export const SCENES = {
  hook: { start: 0, duration: 135 },           // 0.0s – 4.5s
  hero: { start: 135, duration: 135 },         // 4.5s – 9.0s
  ribbon: { start: 270, duration: 195 },       // 9.0s – 15.5s
  fidelity: { start: 465, duration: 150 },     // 15.5s – 20.5s
  bento: { start: 615, duration: 165 },        // 20.5s – 26.0s
  outro: { start: 780, duration: 120 },        // 26.0s – 30.0s
} as const;

export const FONT_STACK =
  "'Inter', 'SF Pro Display', 'Liberation Sans', 'Noto Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif";

export const MONO_STACK =
  "'JetBrains Mono', 'Liberation Mono', 'DejaVu Sans Mono', ui-monospace, monospace";

export const COLORS = {
  obsidian: "#000000",
  midnight: "#070B14",
  surfaceDark: "#111622",
  borderDark: "rgba(255, 255, 255, 0.12)",
  studioLight: "#F5F5F7",
  pureWhite: "#FFFFFF",
  inkDark: "#1D1D1F",
  inkMutedLight: "#6E6E73",
  inkMutedDark: "#94A3B8",
  appleBlue: "#0A84FF",
  fluentCyan: "#38BDF8",
  writerBlue: "#185ABD",
  calcGreen: "#107C41",
  calcMint: "#34D399",
  impressCoral: "#EA580C",
  drawTeal: "#0284C7",
  successGreen: "#30D158",
};

/** Buttery Apple-style spring (zero cheap wobble) */
export function appleSpring(frame: number, fps: number, delay = 0): number {
  return spring({
    frame: Math.max(0, frame - delay),
    fps,
    config: {
      damping: 200,
      stiffness: 180,
      mass: 0.9,
    },
  });
}

/** Crisp entrance + subtle exit fade for a scene container */
export function sceneFade(frame: number, duration: number, fadeIn = 12, fadeOut = 12): number {
  const enter = fadeIn > 0
    ? interpolate(frame, [0, fadeIn], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) })
    : 1;
  const exit = fadeOut > 0
    ? interpolate(frame, [duration - fadeOut, duration], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) })
    : 1;
  return enter * exit;
}
