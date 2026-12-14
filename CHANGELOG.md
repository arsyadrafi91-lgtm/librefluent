# Changelog

All notable changes to **LibreFluent** are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-14

### Added
- **Phase 1 — Core UX, Compatibility & Performance:**
  - Modular `.oxt` registry extension (`org.librefluent.core`) managing 11 clean configuration layers without corrupting `registrymodifications.xcu`.
  - Surgical Ribbon UI patcher (`patches/ui/build_ribbon_ui.py`) activating Tabbed Ribbon across Writer, Calc, Impress, and Draw, adding Excel-style **`Page Layout`** & **`Formulas`** tabs in Calc and PowerPoint-style **`Design`** & **`Animations`** tabs in Impress, while hiding unused clutter.
  - 35+ verified Microsoft Office keyboard shortcuts across Global, Writer, Calc, and Impress (`Alt+=`, `Ctrl+K`, `Ctrl+Shift+V`, `Ctrl+Alt+V`, `Ctrl+D`, `Ctrl+M`, `Ctrl+Space`, `Ctrl+Shift+C`, `Ctrl+1/2/5`, `Ctrl+Alt+1/2/3`, `F4`, `Ctrl+R`, `Ctrl+9/0`, `Shift+F11`, etc.).
  - Metric-compatible Fontconfig mapping (`60-librefluent-ms-fonts.conf`) + internal substitution rules for `Calibri` → `Carlito`, `Cambria` → `Caladea`, `Arial`/`Times New Roman`/`Courier New` → `Liberation`, `Aptos`, `Segoe UI`, `Georgia`.
  - OOXML default save filters (`.docx`, `.xlsx`, `.pptx`) with `WarnAlienFormat=false` (plus `--odf-default` toggle) and Calc Excel A1 formula/wildcard/merge interoperability.
  - Ultra-light performance profile (disabled JVM pre-init, Tip-of-the-Day, CrashReport, OpenCL probing, ODF thumbnails; 128 MB graphic cache ceiling; 50 Undo steps).
  - Interleaved A/B benchmark harness (`tools/benchmark.py`) measuring latency, Peak RSS, and font fidelity.
- **Phase 2 — Visual Polish, Templates & Desktop Integration:**
  - Fluent SVG Icon Theme extension (`librefluent-icons.oxt`) with 66 custom Fluent ribbon icons over complete 4,500+ SVG coverage, plus 5 Fluent SVG app tile icons.
  - Subtle rollback-safe GTK3 Fluent CSS polish (`patches/theme/librefluent-gtk3.css`).
  - Fast-start `--nologo` desktop launchers for Writer, Calc, Impress, Draw, and Control Center.
  - 6 modern ready-to-use OOXML templates (ATS Resume, Academic Paper, Business Report, Automated Budget Tracker, Project Tracker, 16:9 Pitch Deck).
  - File Manager right-click *"Create New Document"* integration (`~/Templates/`).
- **Phase 3 — Power Tools, Control Center GUI & `.deb` Packaging:**
  - Zero-dependency StarBasic UNO Power Tools extension (`librefluent-powertools.oxt`) for Calc, Writer, and Impress.
  - Native GTK3 GUI + CLI **LibreFluent Control Center** (`tools/control-center/librefluent_cc.py`).
  - Standards-compliant Debian/Ubuntu/Mint `.deb` package builder (`packaging/build_deb.sh`).
- **Phase 4 — Core C++ Quilt Patches, CI & Ecosystem Hub:**
  - Debian Quilt patch series (`cpp-patches/0001..0003` + `series`) and slim `autogen-lite.input` for LibreOffice 25.x CI builds.
  - GitHub Actions CI & Release workflows (`.github/workflows/ci.yml`, `release-deb.yml`).
  - Windows → Linux **Ecosystem Hub** (`ecosystem/ecosystem_manager.py`, `profiles.json`).
  - 6-stage automated verification suite (`tests/verify.sh`) covering XML/JSON/Quilt validation, live OOXML rendering, `.deb` packaging, and 100% clean rollback.
