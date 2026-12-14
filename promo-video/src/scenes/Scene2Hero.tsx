import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { appleSpring, COLORS, FONT_STACK, SCENES } from "../theme";

const APP_TILES = [
  { letter: "W", name: "Writer", ext: ".docx", c1: "#3B82F6", c2: "#185ABD", delay: 30 },
  { letter: "X", name: "Calc", ext: ".xlsx", c1: "#34D399", c2: "#107C41", delay: 38 },
  { letter: "P", name: "Impress", ext: ".pptx", c1: "#FB7185", c2: "#C43E1C", delay: 46 },
  { letter: "D", name: "Draw", ext: "PDF / SVG", c1: "#38BDF8", c2: "#038387", delay: 54 },
];

export const Scene2Hero: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = SCENES.hero.duration; // 135 frames

  const badgeIn = appleSpring(frame, fps, 4);
  const titleIn = appleSpring(frame, fps, 10);
  const subIn = appleSpring(frame, fps, 22);

  // Smooth exit into Scene 3 midnight canvas
  const exitDark = interpolate(frame, [dur - 16, dur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 25%, #FFFFFF 0%, #F5F5F7 65%, #E8ECF2 100%)",
        fontFamily: FONT_STACK,
        justifyContent: "center",
        alignItems: "center",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `scale(${1 - exitDark * 0.05})`,
          opacity: 1 - exitDark,
        }}
      >
        {/* Top Apple-style pill */}
        <div
          style={{
            opacity: badgeIn,
            transform: `translateY(${(1 - badgeIn) * 20}px)`,
            padding: "10px 26px",
            borderRadius: 999,
            backgroundColor: "rgba(24, 90, 189, 0.08)",
            border: "1px solid rgba(24, 90, 189, 0.18)",
            color: COLORS.writerBlue,
            fontSize: 22,
            fontWeight: 700,
            letterSpacing: "0.06em",
            textTransform: "uppercase",
            marginBottom: 24,
          }}
        >
          Introducing v1.0
        </div>

        {/* Hero Wordmark */}
        <div
          style={{
            opacity: titleIn,
            transform: `translateY(${(1 - titleIn) * 40}px) scale(${0.94 + titleIn * 0.06})`,
            fontSize: 138,
            fontWeight: 800,
            letterSpacing: "-0.055em",
            lineHeight: 1.0,
            color: COLORS.inkDark,
          }}
        >
          Libre
          <span
            style={{
              backgroundImage: "linear-gradient(135deg, #0A84FF 0%, #185ABD 55%, #038387 100%)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}
          >
            Fluent
          </span>
          <span style={{ color: COLORS.inkDark }}>.</span>
        </div>

        {/* Subtitle */}
        <div
          style={{
            opacity: subIn,
            transform: `translateY(${(1 - subIn) * 26}px)`,
            fontSize: 38,
            fontWeight: 500,
            color: COLORS.inkMutedLight,
            letterSpacing: "-0.02em",
            marginTop: 22,
            marginBottom: 68,
          }}
        >
          Microsoft Office familiarity.{" "}
          <span style={{ color: COLORS.inkDark, fontWeight: 700 }}>100% Open Source</span> on Linux.
        </div>

        {/* 4 Floating Fluent App Tiles */}
        <div style={{ display: "flex", gap: 42 }}>
          {APP_TILES.map((tile) => {
            const p = appleSpring(frame, fps, tile.delay);
            const floatY = Math.sin((frame - tile.delay) * 0.08) * 5;
            const sheen = interpolate(frame, [tile.delay + 18, tile.delay + 44], [-140, 220], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            return (
              <div
                key={tile.name}
                style={{
                  opacity: p,
                  transform: `translateY(${(1 - p) * 60 + floatY}px) scale(${0.86 + p * 0.14})`,
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                }}
              >
                <div
                  style={{
                    position: "relative",
                    width: 158,
                    height: 158,
                    borderRadius: 36,
                    background: `linear-gradient(145deg, ${tile.c1}, ${tile.c2})`,
                    boxShadow: "0 24px 48px -12px rgba(15, 23, 42, 0.28), inset 0 1.5px 0 rgba(255,255,255,0.45)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    overflow: "hidden",
                  }}
                >
                  {/* Specular glass reflection sweep */}
                  <div
                    style={{
                      position: "absolute",
                      top: -40,
                      left: sheen,
                      width: 60,
                      height: 240,
                      background: "linear-gradient(90deg, transparent, rgba(255,255,255,0.38), transparent)",
                      transform: "rotate(22deg)",
                    }}
                  />
                  <span
                    style={{
                      fontSize: 78,
                      fontWeight: 800,
                      color: "#FFFFFF",
                      letterSpacing: "-0.04em",
                    }}
                  >
                    {tile.letter}
                  </span>
                </div>
                <div
                  style={{
                    marginTop: 18,
                    fontSize: 26,
                    fontWeight: 700,
                    color: COLORS.inkDark,
                    letterSpacing: "-0.02em",
                  }}
                >
                  {tile.name}
                </div>
                <div
                  style={{
                    fontSize: 18,
                    fontWeight: 600,
                    color: COLORS.inkMutedLight,
                    marginTop: 2,
                  }}
                >
                  {tile.ext}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Smooth dark cross-dissolve into Scene 3 */}
      <AbsoluteFill
        style={{
          backgroundColor: COLORS.midnight,
          opacity: exitDark,
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
