import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { appleSpring, COLORS, FONT_STACK, SCENES } from "../theme";

export const Scene1Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = SCENES.hook.duration; // 135 frames

  // Phase 1 (0..48): "Why stay on Windows?"
  const q1In = appleSpring(frame, fps, 4);
  const q1Exit = interpolate(frame, [42, 56], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  // Phase 2 (48..96): "Only for Office."
  const q2In = appleSpring(frame, fps, 48);
  const q2Exit = interpolate(frame, [90, 102], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  // Shimmer sweep across "Office."
  const shimmerPos = interpolate(frame, [56, 88], [-40, 140], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Phase 3 (96..135): "Not anymore." + bright Apple light bloom transitioning to Scene 2
  const q3In = appleSpring(frame, fps, 96);
  const whiteBloom = interpolate(frame, [120, dur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });

  // Ambient dark glow breathing slowly
  const glowScale = interpolate(frame, [0, dur], [0.9, 1.25]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.obsidian,
        fontFamily: FONT_STACK,
        justifyContent: "center",
        alignItems: "center",
        overflow: "hidden",
      }}
    >
      {/* Subtle Apple Keynote volumetric ambient aura */}
      <div
        style={{
          position: "absolute",
          width: 1100,
          height: 1100,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(56,189,248,0.18) 0%, rgba(24,90,189,0.08) 40%, rgba(0,0,0,0) 70%)",
          transform: `scale(${glowScale})`,
          filter: "blur(30px)",
        }}
      />

      {/* Beat 1: "Why stay on Windows?" */}
      <div
        style={{
          position: "absolute",
          opacity: q1In * (1 - q1Exit),
          transform: `translateY(${(1 - q1In) * 44 - q1Exit * 55}px) scale(${0.96 + q1In * 0.04})`,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontSize: 96,
            fontWeight: 700,
            letterSpacing: "-0.045em",
            color: "#F8FAFC",
            lineHeight: 1.05,
          }}
        >
          Why stay on Windows?
        </div>
      </div>

      {/* Beat 2: "Only for Office." */}
      <div
        style={{
          position: "absolute",
          opacity: q2In * (1 - q2Exit),
          transform: `translateY(${(1 - q2In) * 48 - q2Exit * 48}px) scale(${0.95 + q2In * 0.05})`,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontSize: 108,
            fontWeight: 800,
            letterSpacing: "-0.045em",
            color: "#94A3B8",
            lineHeight: 1.05,
          }}
        >
          Only for{" "}
          <span
            style={{
              backgroundImage: `linear-gradient(110deg, #38BDF8 0%, #FFFFFF ${shimmerPos}%, #0A84FF 100%)`,
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}
          >
            Office.
          </span>
        </div>
      </div>

      {/* Beat 3: "Not anymore." */}
      <div
        style={{
          position: "absolute",
          opacity: q3In,
          transform: `scale(${0.92 + q3In * 0.08}) translateY(${(1 - q3In) * 32}px)`,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontSize: 118,
            fontWeight: 800,
            letterSpacing: "-0.05em",
            color: "#FFFFFF",
          }}
        >
          Not anymore.
        </div>
      </div>

      {/* Seamless Apple bright transition wash into Scene 2 Studio Light */}
      <AbsoluteFill
        style={{
          backgroundColor: COLORS.studioLight,
          opacity: whiteBloom,
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
