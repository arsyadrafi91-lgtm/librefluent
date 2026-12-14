import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { appleSpring, COLORS, FONT_STACK, MONO_STACK, SCENES } from "../theme";

const MINI_TILES = [
  { letter: "W", c1: "#3B82F6", c2: "#185ABD" },
  { letter: "X", c1: "#34D399", c2: "#107C41" },
  { letter: "P", c1: "#FB7185", c2: "#C43E1C" },
  { letter: "D", c1: "#38BDF8", c2: "#038387" },
];

export const Scene6Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = SCENES.outro.duration; // 120 frames

  const iconsIn = appleSpring(frame, fps, 6);
  const titleIn = appleSpring(frame, fps, 16);
  const subIn = appleSpring(frame, fps, 28);
  const ctaIn = appleSpring(frame, fps, 42);
  const footerIn = appleSpring(frame, fps, 54);

  const glowPulse = interpolate(frame, [0, dur], [0.85, 1.15]);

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
      {/* Subtle Apple studio spotlight */}
      <div
        style={{
          position: "absolute",
          width: 1200,
          height: 1200,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(56,189,248,0.22) 0%, rgba(16,124,65,0.10) 35%, rgba(0,0,0,0) 68%)",
          transform: `scale(${glowPulse})`,
          filter: "blur(36px)",
        }}
      />

      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", zIndex: 2 }}>
        {/* 4 Compact Glowing App Tiles */}
        <div
          style={{
            display: "flex",
            gap: 20,
            marginBottom: 42,
            opacity: iconsIn,
            transform: `translateY(${(1 - iconsIn) * 24}px) scale(${0.9 + iconsIn * 0.1})`,
          }}
        >
          {MINI_TILES.map((t) => (
            <div
              key={t.letter}
              style={{
                width: 78,
                height: 78,
                borderRadius: 20,
                background: `linear-gradient(145deg, ${t.c1}, ${t.c2})`,
                boxShadow: "0 14px 36px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.4)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: 38,
                fontWeight: 800,
                color: "#FFFFFF",
              }}
            >
              {t.letter}
            </div>
          ))}
        </div>

        {/* Closing Apple Hero Wordmark */}
        <div
          style={{
            opacity: titleIn,
            transform: `translateY(${(1 - titleIn) * 30}px) scale(${0.95 + titleIn * 0.05})`,
            fontSize: 132,
            fontWeight: 800,
            letterSpacing: "-0.055em",
            color: "#FFFFFF",
            lineHeight: 1.0,
          }}
        >
          Libre
          <span
            style={{
              backgroundImage: "linear-gradient(135deg, #38BDF8 0%, #34D399 100%)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}
          >
            Fluent
          </span>
          .
        </div>

        {/* Tagline */}
        <div
          style={{
            opacity: subIn,
            transform: `translateY(${(1 - subIn) * 20}px)`,
            fontSize: 40,
            fontWeight: 500,
            color: "#CBD5E1",
            letterSpacing: "-0.02em",
            marginTop: 22,
          }}
        >
          Switch to Linux. Keep your workflow.
        </div>

        {/* GitHub CTA Pill */}
        <div
          style={{
            marginTop: 52,
            opacity: ctaIn,
            transform: `translateY(${(1 - ctaIn) * 20}px) scale(${0.95 + ctaIn * 0.05})`,
            padding: "20px 42px",
            borderRadius: 999,
            background: "linear-gradient(135deg, rgba(56,189,248,0.18), rgba(16,124,65,0.22))",
            border: "1.5px solid rgba(125, 211, 252, 0.55)",
            boxShadow: "0 0 50px rgba(56, 189, 248, 0.25)",
            display: "flex",
            alignItems: "center",
            gap: 16,
          }}
        >
          <span style={{ fontSize: 28 }}>⭐</span>
          <span
            style={{
              fontFamily: MONO_STACK,
              fontSize: 28,
              fontWeight: 700,
              color: "#FFFFFF",
              letterSpacing: "-0.01em",
            }}
          >
            github.com/arsyadrafi91-lgtm/librefluent
          </span>
        </div>

        {/* Footer Specs */}
        <div
          style={{
            marginTop: 34,
            opacity: footerIn,
            fontSize: 20,
            fontWeight: 600,
            color: "#64748B",
            letterSpacing: "0.04em",
          }}
        >
          v1.0.0 &nbsp;•&nbsp; .deb &amp; .oxt Ready &nbsp;•&nbsp; 100% Open Source (MPL-2.0)
        </div>
      </div>
    </AbsoluteFill>
  );
};
