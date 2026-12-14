import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { appleSpring, COLORS, FONT_STACK, MONO_STACK, SCENES, sceneFade } from "../theme";

const RIBBON_TABS = ["File", "Home", "Insert", "Page Layout", "Formulas", "Data", "Review", "View"];

const FORMULA_BUTTONS = [
  { icon: "Σ", label: "AutoSum", accent: true },
  { icon: "fx", label: "Function", accent: false },
  { icon: "Nm", label: "Define Name", accent: false },
  { icon: "↗", label: "Precedents", accent: false },
  { icon: "↘", label: "Dependents", accent: false },
  { icon: "⟳", label: "Recalculate", accent: false },
  { icon: "◎", label: "Goal Seek", accent: false },
  { icon: "⊞", label: "Solver", accent: false },
];

export const Scene3RibbonMorph: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = SCENES.ribbon.duration; // 195 frames

  const containerOpacity = sceneFade(frame, dur, 14, 14);
  const titleIn = appleSpring(frame, fps, 4);
  const windowIn = appleSpring(frame, fps, 10);

  // Morph progress: Stock classic UI (0) -> Fluent Ribbon UI (1) between frames 48..76
  const morph = interpolate(frame, [48, 76], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  // Keycap press: Alt + = at frame 108..126
  const keyIn = appleSpring(frame, fps, 94);
  const keyPressed = interpolate(frame, [112, 118, 126], [0, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Formula typed & calculated at frame 120..158
  const formulaStr = "=SUM(B2:B4)";
  const charsShown = Math.floor(
    interpolate(frame, [118, 142], [0, formulaStr.length], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }),
  );
  const resolved = frame >= 152;
  const resolveGlow = appleSpring(frame, fps, 152);

  // Subtle 3D tilt settling into crisp flat focus
  const tiltX = interpolate(windowIn, [0, 1], [14, 0]);

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 0%, #0F1C36 0%, #070B14 60%, #020408 100%)",
        fontFamily: FONT_STACK,
        padding: "56px 96px",
        justifyContent: "space-between",
        opacity: containerOpacity,
      }}
    >
      {/* Top Apple Headline */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "flex-end",
          opacity: titleIn,
          transform: `translateY(${(1 - titleIn) * 26}px)`,
        }}
      >
        <div>
          <div
            style={{
              fontSize: 22,
              fontWeight: 700,
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              color: morph > 0.5 ? COLORS.calcMint : COLORS.inkMutedDark,
            }}
          >
            {morph > 0.5 ? "After — LibreFluent Ribbon UI" : "Before — Stock Classic Toolbar"}
          </div>
          <div
            style={{
              fontSize: 64,
              fontWeight: 800,
              letterSpacing: "-0.04em",
              color: "#FFFFFF",
              lineHeight: 1.08,
              marginTop: 6,
            }}
          >
            {morph > 0.5 ? (
              <>
                A real <span style={{ color: COLORS.calcMint }}>Formulas</span> tab. Right where you expect it.
              </>
            ) : (
              "Leave 2003 toolbars behind."
            )}
          </div>
        </div>
      </div>

      {/* Center Floating Window Mockup */}
      <div
        style={{
          flex: 1,
          marginTop: 34,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          perspective: 1400,
        }}
      >
        <div
          style={{
            width: "100%",
            height: 670,
            borderRadius: 24,
            backgroundColor: "#0F172A",
            border: `1.5px solid ${morph > 0.5 ? "rgba(52, 211, 153, 0.45)" : "rgba(148, 163, 184, 0.25)"}`,
            boxShadow:
              morph > 0.5
                ? "0 40px 90px -20px rgba(0, 0, 0, 0.75), 0 0 60px -15px rgba(16, 124, 65, 0.35)"
                : "0 30px 70px -20px rgba(0, 0, 0, 0.65)",
            overflow: "hidden",
            transform: `rotateX(${tiltX}deg) scale(${0.94 + windowIn * 0.06})`,
            display: "flex",
            flexDirection: "column",
            position: "relative",
          }}
        >
          {/* Titlebar */}
          <div
            style={{
              height: 48,
              backgroundColor: morph > 0.5 ? "#107C41" : "#334155",
              display: "flex",
              alignItems: "center",
              padding: "0 22px",
              justifyContent: "space-between",
            }}
          >
            <div style={{ display: "flex", gap: 10 }}>
              <div style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#FF5F56" }} />
              <div style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#FFBD2E" }} />
              <div style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#27C93F" }} />
            </div>
            <div style={{ color: "#FFFFFF", fontSize: 18, fontWeight: 700 }}>
              {morph > 0.5 ? "Laporan_Keuangan_Otomatis.xlsx — LibreFluent Calc" : "Untitled 1.ods — Stock Calc"}
            </div>
            <div style={{ width: 64 }} />
          </div>

          {/* Toolbar / Ribbon Area (Morphing Container) */}
          <div style={{ position: "relative", height: 158, backgroundColor: "#162033", borderBottom: "1px solid rgba(255,255,255,0.1)" }}>
            {/* BEFORE: Classic cluttered gray icon bar */}
            <div
              style={{
                position: "absolute",
                inset: 0,
                padding: "14px 24px",
                opacity: 1 - morph,
                transform: `translateY(${-morph * 20}px)`,
                backgroundColor: "#252B37",
              }}
            >
              <div style={{ display: "flex", gap: 24, color: "#94A3B8", fontSize: 16, marginBottom: 18 }}>
                <span>File</span><span>Edit</span><span>View</span><span>Insert</span><span>Format</span><span>Styles</span><span>Sheet</span><span>Data</span><span>Tools</span><span>Window</span><span>Help</span>
              </div>
              <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
                {Array.from({ length: 22 }).map((_, i) => (
                  <div
                    key={i}
                    style={{
                      width: 34,
                      height: 34,
                      borderRadius: 4,
                      backgroundColor: "#3B4252",
                      border: "1px solid #4C566A",
                    }}
                  />
                ))}
              </div>
              <div style={{ marginTop: 14, fontSize: 16, color: "#F87171", fontWeight: 600 }}>
                ✕ No Ribbon • No Formulas Tab • Saves .ods by default
              </div>
            </div>

            {/* AFTER: Clean Fluent Ribbon with glowing Formulas tab */}
            <div
              style={{
                position: "absolute",
                inset: 0,
                opacity: morph,
                transform: `translateY(${(1 - morph) * 20}px)`,
                display: "flex",
                flexDirection: "column",
              }}
            >
              {/* Tab Strip */}
              <div style={{ display: "flex", gap: 10, padding: "12px 24px 0", borderBottom: "1px solid rgba(255,255,255,0.08)" }}>
                {RIBBON_TABS.map((tab) => {
                  const active = tab === "Formulas";
                  return (
                    <div
                      key={tab}
                      style={{
                        padding: "8px 18px 12px",
                        fontSize: 18,
                        fontWeight: active ? 800 : 500,
                        color: active ? "#FFFFFF" : "#94A3B8",
                        borderBottom: active ? "3px solid #34D399" : "3px solid transparent",
                        backgroundColor: active ? "rgba(52, 211, 153, 0.14)" : "transparent",
                        borderRadius: "8px 8px 0 0",
                      }}
                    >
                      {tab}
                    </div>
                  );
                })}
              </div>

              {/* Formulas Ribbon Buttons */}
              <div style={{ display: "flex", gap: 16, padding: "16px 24px", alignItems: "center" }}>
                {FORMULA_BUTTONS.map((btn) => {
                  const highlight = btn.accent && keyPressed > 0.1;
                  return (
                    <div
                      key={btn.label}
                      style={{
                        padding: "10px 18px",
                        borderRadius: 12,
                        backgroundColor: highlight
                          ? "rgba(52, 211, 153, 0.35)"
                          : btn.accent
                            ? "rgba(16, 124, 65, 0.28)"
                            : "rgba(255, 255, 255, 0.05)",
                        border: btn.accent
                          ? "1.5px solid rgba(52, 211, 153, 0.65)"
                          : "1px solid rgba(255, 255, 255, 0.08)",
                        display: "flex",
                        flexDirection: "column",
                        alignItems: "center",
                        minWidth: 112,
                        transform: highlight ? "scale(0.95)" : "scale(1)",
                      }}
                    >
                      <span style={{ fontSize: 26, fontWeight: 800, color: btn.accent ? "#34D399" : "#E2E8F0" }}>
                        {btn.icon}
                      </span>
                      <span style={{ fontSize: 14, fontWeight: 600, color: "#CBD5E1", marginTop: 4 }}>{btn.label}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Formula Bar */}
          <div
            style={{
              height: 46,
              backgroundColor: "#0B1120",
              borderBottom: "1px solid rgba(255,255,255,0.08)",
              display: "flex",
              alignItems: "center",
              padding: "0 24px",
              gap: 16,
              fontFamily: MONO_STACK,
              fontSize: 18,
            }}
          >
            <span style={{ color: "#94A3B8", padding: "4px 14px", backgroundColor: "#1E293B", borderRadius: 6 }}>B5</span>
            <span style={{ color: "#34D399", fontWeight: 700 }}>fx</span>
            <span style={{ color: "#FFFFFF" }}>
              {charsShown > 0 ? formulaStr.slice(0, charsShown) : "Excel A1 Formula Syntax Ready"}
            </span>
          </div>

          {/* Spreadsheet Grid */}
          <div style={{ flex: 1, padding: "22px 28px", backgroundColor: "#0B1120" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 22 }}>
              <thead>
                <tr style={{ backgroundColor: "#107C41", color: "#FFFFFF" }}>
                  <th style={{ padding: "11px 20px", textAlign: "left", borderRadius: "10px 0 0 0" }}>Kategori Pengeluaran</th>
                  <th style={{ padding: "11px 20px", textAlign: "right" }}>Realisasi (Rp)</th>
                  <th style={{ padding: "11px 20px", textAlign: "center", borderRadius: "0 10px 0 0" }}>Status</th>
                </tr>
              </thead>
              <tbody>
                {[
                  ["Operasional & Internet", "1.350.000", "Aman"],
                  ["Konsumsi & Transportasi", "2.200.000", "Aman"],
                  ["Perangkat & Cloud", "800.000", "Aman"],
                ].map(([cat, val, st], i) => (
                  <tr
                    key={cat}
                    style={{
                      borderBottom: "1px solid rgba(255,255,255,0.08)",
                      backgroundColor: charsShown > 0 && !resolved ? "rgba(56, 189, 248, 0.08)" : i % 2 === 0 ? "rgba(255,255,255,0.02)" : "transparent",
                    }}
                  >
                    <td style={{ padding: "12px 20px", color: "#E2E8F0" }}>{cat}</td>
                    <td style={{ padding: "12px 20px", textAlign: "right", color: "#F8FAFC", fontFamily: MONO_STACK }}>Rp {val}</td>
                    <td style={{ padding: "12px 20px", textAlign: "center", color: "#4ADE80", fontWeight: 600 }}>{st}</td>
                  </tr>
                ))}
                <tr
                  style={{
                    backgroundColor: resolved ? "rgba(16, 124, 65, 0.25)" : "rgba(255,255,255,0.04)",
                    border: resolved ? "2px solid #34D399" : "1px solid rgba(255,255,255,0.1)",
                  }}
                >
                  <td style={{ padding: "13px 20px", color: "#FFFFFF", fontWeight: 800 }}>TOTAL</td>
                  <td
                    style={{
                      padding: "13px 20px",
                      textAlign: "right",
                      fontFamily: MONO_STACK,
                      fontWeight: 800,
                      color: resolved ? "#34D399" : "#38BDF8",
                      transform: resolved ? `scale(${1 + (1 - resolveGlow) * 0.08})` : "none",
                    }}
                  >
                    {resolved ? "Rp 4.350.000" : charsShown > 0 ? formulaStr.slice(0, charsShown) : "—"}
                  </td>
                  <td style={{ padding: "13px 20px", textAlign: "center", color: resolved ? "#34D399" : "#64748B", fontWeight: 800 }}>
                    {resolved ? "✓ SURPLUS" : "..."}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Floating Tactile Apple Keycaps Overlay: Alt + = */}
          <div
            style={{
              position: "absolute",
              bottom: 18,
              right: 28,
              opacity: keyIn,
              transform: `translateY(${(1 - keyIn) * 30 + keyPressed * 6}px) scale(${1 - keyPressed * 0.04})`,
              display: "flex",
              alignItems: "center",
              gap: 12,
              padding: "12px 22px",
              borderRadius: 16,
              backgroundColor: "rgba(15, 23, 42, 0.94)",
              border: "1.5px solid rgba(52, 211, 153, 0.55)",
              boxShadow: "0 18px 42px rgba(0,0,0,0.65)",
            }}
          >
            <span
              style={{
                padding: "10px 20px",
                borderRadius: 12,
                backgroundColor: "#1E293B",
                border: "1px solid rgba(255,255,255,0.22)",
                boxShadow: "0 4px 0 #020617",
                color: "#FFFFFF",
                fontSize: 24,
                fontWeight: 800,
              }}
            >
              Alt
            </span>
            <span style={{ color: "#94A3B8", fontSize: 26, fontWeight: 700 }}>+</span>
            <span
              style={{
                padding: "10px 22px",
                borderRadius: 12,
                backgroundColor: "#107C41",
                border: "1px solid rgba(255,255,255,0.3)",
                boxShadow: "0 4px 0 #064E3B",
                color: "#FFFFFF",
                fontSize: 26,
                fontWeight: 800,
              }}
            >
              =
            </span>
            <span style={{ color: "#E2E8F0", fontSize: 22, fontWeight: 700, marginLeft: 8 }}>
              Instant AutoSum
            </span>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
