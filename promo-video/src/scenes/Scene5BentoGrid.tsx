import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { appleSpring, COLORS, FONT_STACK, MONO_STACK, SCENES, sceneFade } from "../theme";

export const Scene5BentoGrid: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = SCENES.bento.duration; // 165 frames

  const opacity = sceneFade(frame, dur, 12, 14);
  const headIn = appleSpring(frame, fps, 4);

  const t1 = appleSpring(frame, fps, 12);
  const t2 = appleSpring(frame, fps, 20);
  const t3 = appleSpring(frame, fps, 28);
  const t4 = appleSpring(frame, fps, 36);
  const t5 = appleSpring(frame, fps, 44);
  const t6 = appleSpring(frame, fps, 52);

  // Smooth animated counters
  const ramVal = interpolate(t1, [0, 1], [0, 0.4]).toFixed(1);
  const speedVal = interpolate(t2, [0, 1], [0, 4.3]).toFixed(1);
  const scCount = Math.round(interpolate(t3, [0, 1], [0, 35]));

  const cardBase: React.CSSProperties = {
    backgroundColor: "#11141C",
    borderRadius: 28,
    padding: "32px 36px",
    border: "1px solid rgba(255, 255, 255, 0.12)",
    boxShadow: "inset 0 1px 0 rgba(255, 255, 255, 0.12), 0 24px 60px rgba(0, 0, 0, 0.55)",
    display: "flex",
    flexDirection: "column",
    justifyContent: "space-between",
    overflow: "hidden",
    position: "relative",
  };

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.obsidian,
        fontFamily: FONT_STACK,
        padding: "52px 86px",
        justifyContent: "space-between",
        opacity,
      }}
    >
      {/* Apple Event Section Title */}
      <div
        style={{
          textAlign: "center",
          opacity: headIn,
          transform: `translateY(${(1 - headIn) * 20}px)`,
        }}
      >
        <div
          style={{
            fontSize: 56,
            fontWeight: 800,
            letterSpacing: "-0.04em",
            color: "#FFFFFF",
          }}
        >
          Engineered to stay{" "}
          <span
            style={{
              backgroundImage: "linear-gradient(90deg, #38BDF8, #34D399)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
            }}
          >
            ultra-light.
          </span>
        </div>
      </div>

      {/* Signature Apple Keynote 3x2 Bento Grid */}
      <div
        style={{
          flex: 1,
          marginTop: 32,
          display: "grid",
          gridTemplateColumns: "1.35fr 1fr 1fr",
          gridTemplateRows: "1fr 1fr",
          gap: 24,
        }}
      >
        {/* Tile 1: +0.4 MB RAM Overhead */}
        <div
          style={{
            ...cardBase,
            background: "linear-gradient(145deg, #0D1B2E 0%, #11141C 100%)",
            borderColor: "rgba(56, 189, 248, 0.32)",
            opacity: t1,
            transform: `translateY(${(1 - t1) * 40}px) scale(${0.95 + t1 * 0.05})`,
          }}
        >
          <div style={{ fontSize: 20, fontWeight: 700, color: "#7DD3FC", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            Measured Peak RAM Delta
          </div>
          <div
            style={{
              fontSize: 96,
              fontWeight: 800,
              letterSpacing: "-0.05em",
              backgroundImage: "linear-gradient(135deg, #FFFFFF 0%, #38BDF8 100%)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              lineHeight: 1.0,
            }}
          >
            +{ramVal} MB
          </div>
          <div>
            <div style={{ fontSize: 21, color: "#CBD5E1", fontWeight: 500 }}>
              Full Ribbon, Fluent icons &amp; Power Tools — virtually zero memory footprint.
            </div>
            <div style={{ marginTop: 14, display: "flex", gap: 10, alignItems: "center", fontFamily: MONO_STACK, fontSize: 15, color: "#94A3B8" }}>
              <span>Stock: 224.1 MB</span>
              <span>•</span>
              <span style={{ color: "#38BDF8", fontWeight: 700 }}>LibreFluent: 224.5 MB</span>
            </div>
          </div>
        </div>

        {/* Tile 2: -4.3% Faster Impress */}
        <div
          style={{
            ...cardBase,
            opacity: t2,
            transform: `translateY(${(1 - t2) * 40}px) scale(${0.95 + t2 * 0.05})`,
          }}
        >
          <div style={{ fontSize: 19, fontWeight: 700, color: "#FB923C", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            Startup Optimization
          </div>
          <div style={{ fontSize: 88, fontWeight: 800, letterSpacing: "-0.05em", color: "#FFFFFF", lineHeight: 1 }}>
            -{speedVal}%
          </div>
          <div style={{ fontSize: 20, color: "#94A3B8", lineHeight: 1.35 }}>
            Faster Impress export. No JVM preload, no splash delay, 128 MB smart cache.
          </div>
        </div>

        {/* Tile 3: 35+ Shortcuts + 6 Templates */}
        <div
          style={{
            ...cardBase,
            opacity: t3,
            transform: `translateY(${(1 - t3) * 40}px) scale(${0.95 + t3 * 0.05})`,
          }}
        >
          <div style={{ fontSize: 19, fontWeight: 700, color: "#A78BFA", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            Muscle Memory
          </div>
          <div style={{ fontSize: 88, fontWeight: 800, letterSpacing: "-0.05em", color: "#FFFFFF", lineHeight: 1 }}>
            {scCount}+
          </div>
          <div style={{ fontSize: 20, color: "#94A3B8", lineHeight: 1.35 }}>
            MS Office shortcuts + 6 modern templates + Right-Click New File in Nemo.
          </div>
        </div>

        {/* Tile 4: Power Tools .oxt */}
        <div
          style={{
            ...cardBase,
            opacity: t4,
            transform: `translateY(${(1 - t4) * 40}px) scale(${0.95 + t4 * 0.05})`,
          }}
        >
          <div style={{ fontSize: 19, fontWeight: 700, color: "#34D399", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            Power Tools Extension (.oxt)
          </div>
          <div style={{ fontSize: 40, fontWeight: 800, color: "#FFFFFF", letterSpacing: "-0.03em", lineHeight: 1.12 }}>
            1-Click Daily Productivity.
          </div>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginTop: 8 }}>
            {["Paste Values", "AutoFilter + Freeze", "Remove Duplicates", "IDR Format", "16:9 Slides"].map((tag) => (
              <span
                key={tag}
                style={{
                  padding: "7px 14px",
                  borderRadius: 999,
                  backgroundColor: "rgba(52, 211, 153, 0.14)",
                  border: "1px solid rgba(52, 211, 153, 0.3)",
                  color: "#6EE7B7",
                  fontSize: 16,
                  fontWeight: 700,
                }}
              >
                {tag}
              </span>
            ))}
          </div>
        </div>

        {/* Tile 5: GTK3 Control Center + Ecosystem Hub */}
        <div
          style={{
            ...cardBase,
            opacity: t5,
            transform: `translateY(${(1 - t5) * 40}px) scale(${0.95 + t5 * 0.05})`,
          }}
        >
          <div style={{ fontSize: 19, fontWeight: 700, color: "#38BDF8", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            GTK3 Control Center
          </div>
          <div style={{ fontSize: 38, fontWeight: 800, color: "#FFFFFF", letterSpacing: "-0.03em", lineHeight: 1.12 }}>
            Switch Modes &amp; Ecosystem Hub.
          </div>
          <div style={{ fontSize: 19, color: "#94A3B8", lineHeight: 1.35 }}>
            Toggle Ribbon ↔ Classic, OOXML ↔ ODF, run benchmarks, and install Linux Mint/Ubuntu .deb.
          </div>
        </div>

        {/* Tile 6: 100% Open Source & Rollback Safe */}
        <div
          style={{
            ...cardBase,
            background: "linear-gradient(145deg, #092618 0%, #11141C 100%)",
            borderColor: "rgba(48, 209, 88, 0.42)",
            opacity: t6,
            transform: `translateY(${(1 - t6) * 40}px) scale(${0.95 + t6 * 0.05})`,
          }}
        >
          <div style={{ fontSize: 19, fontWeight: 700, color: "#4ADE80", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            Privacy &amp; Safety
          </div>
          <div style={{ fontSize: 78, fontWeight: 800, letterSpacing: "-0.05em", color: "#4ADE80", lineHeight: 1 }}>
            100%
          </div>
          <div style={{ fontSize: 20, color: "#E2E8F0", fontWeight: 600, lineHeight: 1.35 }}>
            Open Source (MPL-2.0). Zero telemetry. Clean atomic rollback anytime.
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
