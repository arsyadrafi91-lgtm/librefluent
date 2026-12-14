import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { appleSpring, COLORS, FONT_STACK, MONO_STACK, SCENES, sceneFade } from "../theme";

const SHORTCUTS = [
  { keys: ["Alt", "="], label: "Excel AutoSum", accent: "#107C41", delay: 22 },
  { keys: ["Ctrl", "K"], label: "Insert Hyperlink", accent: "#0A84FF", delay: 32 },
  { keys: ["Ctrl", "Shift", "V"], label: "Paste Plain Text", accent: "#185ABD", delay: 42 },
  { keys: ["Ctrl", "D"], label: "Font Dialog / Duplicate", accent: "#C43E1C", delay: 52 },
  { keys: ["F4"], label: "Repeat Last Action", accent: "#038387", delay: 62 },
];

export const Scene4FontsShortcuts: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = SCENES.fidelity.duration; // 150 frames

  const opacity = sceneFade(frame, dur, 12, 14);
  const headerIn = appleSpring(frame, fps, 4);
  const leftIn = appleSpring(frame, fps, 10);
  const rightIn = appleSpring(frame, fps, 16);

  // Font lock animation: broken overflow (0) -> metric-locked perfection (1) between f44..72
  const locked = interpolate(frame, [44, 72], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  // Simulated text width shrinking from 113% (Noto Sans overflow) to 100% (Carlito metric-exact)
  const lineScale = interpolate(locked, [0, 1], [1.14, 1.0]);

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 0%, #FFFFFF 0%, #F5F5F7 70%, #E8ECF2 100%)",
        fontFamily: FONT_STACK,
        padding: "56px 96px",
        justifyContent: "space-between",
        opacity,
      }}
    >
      {/* Header */}
      <div
        style={{
          opacity: headerIn,
          transform: `translateY(${(1 - headerIn) * 24}px)`,
        }}
      >
        <div
          style={{
            fontSize: 21,
            fontWeight: 700,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
            color: COLORS.writerBlue,
          }}
        >
          Zero Broken Documents • Zero Relearning
        </div>
        <div
          style={{
            fontSize: 64,
            fontWeight: 800,
            letterSpacing: "-0.04em",
            color: COLORS.inkDark,
            lineHeight: 1.08,
            marginTop: 6,
          }}
        >
          Pixel-exact <span style={{ color: COLORS.writerBlue }}>.docx</span>. Every shortcut intact.
        </div>
      </div>

      {/* Two Architectural Apple Cards */}
      <div style={{ display: "flex", gap: 36, flex: 1, marginTop: 34, alignItems: "stretch" }}>
        {/* Left Card: 1:1 Metric Font Lock */}
        <div
          style={{
            flex: 1,
            backgroundColor: "#FFFFFF",
            borderRadius: 28,
            padding: "36px 40px",
            boxShadow: "0 24px 60px -15px rgba(15, 23, 42, 0.12)",
            border: `1.5px solid ${locked > 0.6 ? "rgba(16, 124, 65, 0.35)" : "rgba(239, 68, 68, 0.3)"}`,
            opacity: leftIn,
            transform: `translateY(${(1 - leftIn) * 40}px)`,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontSize: 28, fontWeight: 800, color: COLORS.inkDark, letterSpacing: "-0.03em" }}>
                1:1 Metric Font Lock
              </span>
              <span
                style={{
                  padding: "8px 18px",
                  borderRadius: 999,
                  fontSize: 16,
                  fontWeight: 700,
                  backgroundColor: locked > 0.6 ? "rgba(16, 124, 65, 0.12)" : "rgba(239, 68, 68, 0.12)",
                  color: locked > 0.6 ? COLORS.calcGreen : "#DC2626",
                }}
              >
                {locked > 0.6 ? "✓ Carlito / Caladea (8/8)" : "✕ Noto Sans Reflow"}
              </span>
            </div>
            <div style={{ fontSize: 20, color: COLORS.inkMutedLight, marginTop: 8 }}>
              Calibri, Cambria, Arial &amp; Times New Roman keep exact character widths.
            </div>
          </div>

          {/* Document Margin Guide Visual */}
          <div
            style={{
              position: "relative",
              flex: 1,
              backgroundColor: "#F8FAFC",
              borderRadius: 18,
              padding: "36px 34px",
              border: "1px solid #E2E8F0",
              marginTop: 26,
              marginBottom: 24,
              overflow: "hidden",
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
            }}
          >
            {/* Right Page Margin Line */}
            <div
              style={{
                position: "absolute",
                top: 20,
                bottom: 20,
                right: 76,
                width: 2,
                borderRight: `2.5px dashed ${locked > 0.6 ? "#107C41" : "#EF4444"}`,
              }}
            />
            <div style={{ fontSize: 30, fontWeight: 800, color: "#185ABD", marginBottom: 18 }}>
              Quarterly Proposal.docx
            </div>
            {[
              "Calibri 11pt paragraphs keep identical line breaks",
              "across Linux LibreOffice and Microsoft Word on Windows",
              "with zero table drift or unexpected page spillover.",
              "Tables, headers, and page numbers stay 100% intact.",
            ].map((line) => (
              <div
                key={line}
                style={{
                  fontSize: 22,
                  color: "#334155",
                  lineHeight: 1.75,
                  transformOrigin: "left center",
                  transform: `scaleX(${lineScale})`,
                  whiteSpace: "nowrap",
                }}
              >
                {line}
              </div>
            ))}
          </div>

          {/* Font Mapping Pills */}
          <div style={{ display: "flex", gap: 12, flexWrap: "wrap", fontFamily: MONO_STACK, fontSize: 16 }}>
            {["Calibri → Carlito", "Cambria → Caladea", "Arial → Liberation"].map((pair) => (
              <span
                key={pair}
                style={{
                  padding: "8px 14px",
                  borderRadius: 10,
                  backgroundColor: "#F1F5F9",
                  color: "#0F172A",
                  fontWeight: 700,
                }}
              >
                {pair}
              </span>
            ))}
          </div>
        </div>

        {/* Right Card: 35+ MS Office Shortcuts */}
        <div
          style={{
            flex: 1,
            backgroundColor: "#FFFFFF",
            borderRadius: 28,
            padding: "36px 40px",
            boxShadow: "0 24px 60px -15px rgba(15, 23, 42, 0.12)",
            border: "1px solid rgba(15, 23, 42, 0.08)",
            opacity: rightIn,
            transform: `translateY(${(1 - rightIn) * 40}px)`,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div>
            <div style={{ fontSize: 28, fontWeight: 800, color: COLORS.inkDark, letterSpacing: "-0.03em" }}>
              35+ MS Office Shortcuts
            </div>
            <div style={{ fontSize: 20, color: COLORS.inkMutedLight, marginTop: 8 }}>
              Your Windows muscle memory works from minute one.
            </div>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 18, marginTop: 26, flex: 1, justifyContent: "center" }}>
            {SHORTCUTS.map((sc) => {
              const p = appleSpring(frame, fps, sc.delay);
              return (
                <div
                  key={sc.label}
                  style={{
                    opacity: p,
                    transform: `translateX(${(1 - p) * 32}px)`,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    padding: "18px 24px",
                    borderRadius: 18,
                    backgroundColor: "#F8FAFC",
                    border: "1px solid #E2E8F0",
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    {sc.keys.map((k, idx) => (
                      <React.Fragment key={k}>
                        {idx > 0 && <span style={{ color: "#94A3B8", fontWeight: 700, fontSize: 18 }}>+</span>}
                        <span
                          style={{
                            padding: "6px 14px",
                            borderRadius: 9,
                            backgroundColor: idx === sc.keys.length - 1 ? sc.accent : "#1E293B",
                            color: "#FFFFFF",
                            fontSize: 18,
                            fontWeight: 800,
                            boxShadow: "0 3px 0 rgba(0,0,0,0.22)",
                          }}
                        >
                          {k}
                        </span>
                      </React.Fragment>
                    ))}
                  </div>
                  <span style={{ fontSize: 21, fontWeight: 700, color: COLORS.inkDark }}>{sc.label}</span>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Bottom Format Strip */}
      <div
        style={{
          marginTop: 26,
          display: "flex",
          justifyContent: "center",
          fontSize: 22,
          fontWeight: 700,
          color: COLORS.inkMutedLight,
        }}
      >
        Default Save:{" "}
        <span style={{ color: COLORS.writerBlue, marginLeft: 10 }}>.docx</span>
        <span style={{ margin: "0 12px" }}>•</span>
        <span style={{ color: COLORS.calcGreen }}>.xlsx</span>
        <span style={{ margin: "0 12px" }}>•</span>
        <span style={{ color: COLORS.impressCoral }}>.pptx</span>
        <span style={{ marginLeft: 16, color: COLORS.inkDark }}>— Zero Nag Popups.</span>
      </div>
    </AbsoluteFill>
  );
};
