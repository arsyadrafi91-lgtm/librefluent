<p align="center">
  <img src="docs/assets/banner.svg" alt="LibreFluent — Make LibreOffice Feel Like Microsoft Office on Linux" width="100%"/>
</p>

<p align="center">
  <a href="https://github.com/arsyadrafi91-lgtm/librefluent/stargazers"><img src="https://img.shields.io/github/stars/arsyadrafi91-lgtm/librefluent?style=for-the-badge&color=F59E0B" alt="GitHub Stars"/></a>
  <a href="https://github.com/arsyadrafi91-lgtm/librefluent/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/arsyadrafi91-lgtm/librefluent/ci.yml?style=for-the-badge&label=CI" alt="CI Status"/></a>
  <a href="https://github.com/arsyadrafi91-lgtm/librefluent/releases"><img src="https://img.shields.io/github/v/release/arsyadrafi91-lgtm/librefluent?style=for-the-badge&color=0078D4" alt="Latest Release"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MPL--2.0-0078D4?style=for-the-badge" alt="License: MPL-2.0"/></a>
  <img src="https://img.shields.io/badge/Platform-Linux-107C41?style=for-the-badge&logo=linux&logoColor=white" alt="Platform: Linux"/>
  <img src="https://img.shields.io/badge/Telemetry-Zero-0F172A?style=for-the-badge" alt="Zero Telemetry"/>
  <img src="https://img.shields.io/badge/Rollback-100%25%20Safe-22C55E?style=for-the-badge" alt="100% Safe Rollback"/>
</p>

<p align="center">
  <strong>🇬🇧 English</strong> &nbsp;|&nbsp; <a href="README.id.md">🇮🇩 Bahasa Indonesia</a>
</p>

<p align="center">
  <a href="#-quick-install">Quick Install</a> •
  <a href="#-whats-included">What's Included</a> •
  <a href="#-measured-benchmarks">Benchmarks</a> •
  <a href="#-ms-office-shortcut-cheat-sheet">Shortcuts</a> •
  <a href="#-3-layer-architecture">Architecture</a> •
  <a href="#-windows--linux-ecosystem-hub">Ecosystem Hub</a> •
  <a href="#-faq">FAQ</a>
</p>

---

> **Why do millions of people hesitate to switch from Windows to Linux?**
> Not the operating system — the **Office ecosystem**. Familiar Ribbon menus, Excel keyboard muscle memory, and `.docx`/`.xlsx`/`.pptx` files that don't break layout when shared with Windows colleagues.
>
> **LibreFluent** patches LibreOffice cleanly so switching to Linux feels effortless — **100% open source, zero telemetry, ultra-light, and 100% reversible.**

<p align="center">
  <img src="docs/assets/comparison.svg" alt="Stock LibreOffice vs LibreFluent Comparison" width="100%"/>
</p>

---

## ⚡ Quick Install

### Option 1 — Instant User Install (Zero `sudo`, Any Linux Distro)

```bash
git clone https://github.com/arsyadrafi91-lgtm/librefluent.git
cd librefluent
./tools/install.sh
```

> **Recommended on Debian / Ubuntu / Linux Mint** (installs free 1:1 metric-compatible open-source fonts for Calibri & Cambria so `.docx`/`.pptx` pages never reflow):
> ```bash
> ./tools/install.sh --install-fonts
> ```

### Option 2 — Install via `.deb` Package (Linux Mint / Ubuntu / Debian)

```bash
./packaging/build_deb.sh 1.0.0
sudo apt install ./dist/librefluent_1.0.0_all.deb
librefluent install
```

### Launch the Control Center GUI

Open **LibreFluent Control Center** from your Linux desktop menu, or run:

```bash
./tools/control-center/librefluent_cc.py
```

### Flexible Install Flags

| Flag | What It Does |
|---|---|
| `--odf-default` | Keep open standard `.odt` / `.ods` / `.odp` as default save formats instead of `.docx` / `.xlsx` / `.pptx` |
| `--classic-ui` | Keep LibreOffice's classic toolbars (apply fonts, shortcuts, compatibility, and performance tuning only) |
| `--keep-jre` | Keep Java/JRE enabled (for LibreOffice Base / Java extensions) |
| `--minimal` | Install only the core registry & performance patch (skip icons, Power Tools, templates, and launchers) |

### 100% Clean Rollback

LibreFluent creates a pristine backup before touching your profile and packages settings as modular `.oxt` layers. Revert everything in one command:

```bash
./tools/uninstall.sh
```

---

## ✨ What's Included

### 1. MS-Office-Style Fluent Ribbon UI
A surgical, version-resilient XML patcher ([build_ribbon_ui.py](patches/ui/build_ribbon_ui.py)) upgrades LibreOffice's native Tabbed Ribbon across every app without breaking upstream updates:

- **Writer (Word):** `File | Home | Insert | Layout | References | Review | View | Tools`
- **Calc (Excel):** Renames `Layout` → **`Page Layout`** and injects a brand-new **`Formulas`** tab (*AutoSum, Function Wizard, Define/Manage Names, Trace Precedents/Dependents, Show Formulas, Recalculate, Goal Seek, Solver*) right before `Data`!
- **Impress (PowerPoint):** Renames `Layout` → **`Design`** and injects a dedicated **`Animations`** tab (*Slide Transition, Custom Animation, Master Slide*) right before `Slide Show`!
- **Draw (Visio / PDF Editor):** Clean decluttered Ribbon hiding unused tabs and duplicate classic toolbars.

### 2. Zero-Broken-Document OOXML & Metric Font Fidelity
The #1 reason Word documents look "broken" on Linux is font metric mismatch (`Calibri` falling back to `Noto Sans`, which is ~12% wider!). LibreFluent fixes this at **both** OS (`fontconfig`) and LibreOffice levels:

| Windows Font | Open-Source 1:1 Metric Equivalent | Result |
|---|---|---|
| `Calibri`, `Aptos` | **Carlito** (`fonts-crosextra-carlito`) | Exact character width & line breaks |
| `Cambria`, `Georgia` | **Caladea** (`fonts-crosextra-caladea`) | Exact heading & body metrics |
| `Arial` | **Liberation Sans** | Exact metric match |
| `Times New Roman` | **Liberation Serif** | Exact metric match |
| `Courier New`, `Consolas` | **Liberation Mono** | Exact metric match |
| `Segoe UI` | **Selawik** / **Carlito** | Clean UI & document rendering |

Plus:
- **Default Save Formats:** `.docx` (`MS Word 2007 XML`), `.xlsx` (`Calc MS Excel 2007 XML`), `.pptx` (`Impress MS PowerPoint 2007 XML`) with `WarnAlienFormat=false` (no repetitive nag dialogs!).
- **Seamless Cross-Platform Default Font:** Writer defaults to `Calibri 11pt` / `Cambria 14pt`, rendering via metric-identical Carlito/Caladea on Linux and natively as Calibri/Cambria when opened in Microsoft Word on Windows.
- **Excel Calc Parity:** `Excel A1` formula syntax, universal English function names, Excel wildcards (instead of Calc regex), Excel-style cell hyperlinks, and Excel hidden-cell merge semantics.

### 3. Modern Fluent SVG Icons, GTK3 Polish & Fast-Start Launchers
- **`librefluent-icons.oxt`:** Crisp Fluent-inspired SVG icon theme (66 custom core Ribbon icons layered over complete 4,500+ SVG coverage — zero missing icons!).
- **Subtle GTK3 CSS Polish:** Clean Fluent tab underline accents & rounded pill buttons scoped safely between rollback markers in `~/.config/gtk-3.0/gtk.css`.
- **Instant Launchers (`--nologo`):** Friendly Start Menu shortcuts with modern color-coded Fluent tile icons (Blue Writer, Green Calc, Orange Impress, Teal Draw) that skip splash-screen delay.

### 4. LibreFluent Power Tools Extension (`.oxt` — Zero Dependencies)
Built on LibreOffice's native StarBasic UNO engine (zero Python runtime packages needed, < 5 ms load time) adding a dedicated **LibreFluent** productivity menu:

- **Calc Power Tools:**
  - *Paste Values Only (Instant)* — no dialog popup
  - *Format Header + AutoFilter + Freeze Top Row* — 1-click Excel table header styling
  - *Remove Duplicate Rows (Selection)* — fast duplicate cleanup with summary count
  - *Quick Format Currency + Auto-Fit Columns*
- **Writer Power Tools:**
  - *Apply Modern Word Typography* (`Calibri 11pt`, 1.15 spacing, `Cambria` Blue Headings)
  - *Insert Modern Document Title Header*
  - *Clean Direct Formatting* (strip messy web/PDF copy-paste artifacts)
- **Impress Power Tools:**
  - *Convert All Slides to Widescreen 16:9* in 1 click
  - *Duplicate Current Slide*

### 5. Desktop Productivity & Control Center
- **Right-Click "New Office File" in File Manager:** Installs clean OOXML starter files into `~/Templates/` so right-clicking inside **Nemo (Linux Mint)**, **Nautilus (Ubuntu)**, or **Thunar** immediately offers *Word Document.docx*, *Excel Spreadsheet.xlsx*, and *PowerPoint Presentation.pptx*.
- **6 Modern Ready-to-Use Templates:** ATS Resume/CV, Academic Paper, Executive Business Report, Automated Budget Tracker (with live Excel formulas), Team Project Tracker, and a 5-slide 16:9 Modern Pitch Deck.
- **Native GTK3 Control Center (`librefluent-cc`):** Lightweight desktop app (~15 MB RAM) to switch modes (`Ribbon ↔ Classic`, `OOXML ↔ ODF`, `Ultra-Light ↔ Standard`), inspect font fidelity, run live benchmarks, browse the shortcut cheat sheet, and explore the Windows → Linux **Ecosystem Hub**.

---

## 📊 Measured Benchmarks

Measured with our built-in interleaved A/B benchmark harness ([tools/benchmark.py](tools/benchmark.py)) on **Linux Mint 22.3** (LibreOffice `24.2.7.2`, 8-thread laptop, 7.5 GiB RAM):

| Metric | Stock LibreOffice | LibreFluent v1.0 | Delta |
|---|---|---|---|
| **Peak RAM (Writer / Calc / Impress)** | `224.0–224.1 MB` | `224.4–224.5 MB` | **`+0.4 MB`** (virtually zero overhead) |
| **Impress `.pptx` Launch + Export (Median)** | `1400.0 ms` | `1340.1 ms` | **`-4.3%` faster** |
| **Writer `.docx` Isolated `.oxt` Load** | `1225.2 ms` | `1191.6 ms` | **`-2.7%` faster** |
| **Graphic Memory Cache Ceiling** | `300 MB` | `128 MB` + auto-swap | **57% lower peak cache cap** |
| **JVM Preload / CrashReport / Tip-of-Day** | Enabled | Disabled | **Cleaner, leaner startup** |
| **Metric-Compatible MS Fonts** | `3 / 8` | **`8 / 8`** *(with Carlito/Caladea)* | **100% layout fidelity** |

Run the exact same benchmark on your own machine anytime:

```bash
python3 ./tools/benchmark.py --ab ~/.config/libreoffice/4 --runs 3
```

---

## ⌨️ MS Office Shortcut Cheat Sheet

<details>
<summary><strong>Click to expand all 35+ mapped Microsoft Office keyboard shortcuts</strong></summary>

### Global (All Apps)
| Shortcut | Action |
|---|---|
| `Ctrl + K` | Insert Hyperlink |
| `Ctrl + Shift + V` | Paste Unformatted Text |
| `Ctrl + Alt + V` | Paste Special Dialog |

### Writer (MS Word Parity)
| Shortcut | Action |
|---|---|
| `Ctrl + D` | Font Formatting Dialog |
| `Ctrl + M` / `Ctrl + Shift + M` | Increase / Decrease Indent |
| `Ctrl + Space` | Clear Direct Formatting |
| `Ctrl + Shift + C` | Format Painter (Clone Formatting) |
| `Ctrl + Shift + L` | Toggle Bulleted List |
| `Ctrl + ]` / `Ctrl + [` | Grow / Shrink Font Size |
| `Ctrl + 1` / `Ctrl + 2` / `Ctrl + 5` | Line Spacing 1.0 / 2.0 / 1.5 |
| `Ctrl + Alt + 1` / `2` / `3` | Heading 1 / Heading 2 / Heading 3 |
| `Ctrl + =` / `Ctrl + Shift + =` | Subscript / Superscript |
| `Ctrl + Shift + E` | Toggle Track Changes |
| `Ctrl + Alt + M` | Insert Comment |
| `F4` | Repeat Last Action |
| `Ctrl + G` | Go To Page |

### Calc (MS Excel Parity)
| Shortcut | Action |
|---|---|
| `Alt + =` | AutoSum |
| `Ctrl + D` / `Ctrl + R` | Fill Down / Fill Right |
| `Ctrl + 5` | Strikethrough |
| `Ctrl + Shift + L` | Toggle AutoFilter |
| `Ctrl + 9` / `Ctrl + Shift + 9` | Hide / Unhide Rows |
| `Ctrl + 0` / `Ctrl + Shift + 0` | Hide / Unhide Columns |
| `Shift + F11` | Insert New Worksheet |
| `F4` | Toggle Absolute Cell Reference (`$A$1`) |
| `Ctrl + Shift + C` | Format Painter |

### Impress (MS PowerPoint Parity)
| Shortcut | Action |
|---|---|
| `Ctrl + D` | Duplicate Slide |
| `Ctrl + M` | Insert New Slide |
| `Ctrl + G` / `Ctrl + Shift + G` | Group / Ungroup Objects |
| `Ctrl + ]` / `Ctrl + [` | Grow / Shrink Font Size |
| `F5` / `Shift + F5` | Start Slideshow / From Current Slide |

</details>

---

## 🏗️ 3-Layer Architecture

LibreFluent avoids maintaining a heavy fork for everyday tweaks by cleanly separating concerns into 3 modular layers:

```mermaid
flowchart TD
    Core["Official LibreOffice (Open Source Core)"] --> L1["Layer 1: Zero-Compile UX, Compatibility & Performance"]
    L1 --> L2["Layer 2: Power Tools (.oxt), Control Center & .deb"]
    L2 --> L3["Layer 3: Core C++ Quilt Patches & Slim CI Build (25.x+)"]

    L1 --> L1A["Surgical Ribbon UI Patcher + Fluent SVG Icons + GTK3 CSS"]
    L1 --> L1B["35+ MS Office Shortcuts (.oxt configmgr layer)"]
    L1 --> L1C["Metric Fontconfig Rules + OOXML & Excel A1 Defaults"]
    L1 --> L1D["Ultra-Light Profile (No-JRE, 128MB Cache, --nologo)"]

    L2 --> L2A["StarBasic UNO Power Tools (Calc / Writer / Impress)"]
    L2 --> L2B["Native GTK3 Control Center + Windows->Linux Ecosystem Hub"]
    L2 --> L2C["Standards-Compliant Debian / Ubuntu / Mint .deb Package"]

    L3 --> L3A["Quilt Patch Series (cpp-patches/0001..0003)"]
    L3 --> L3B["Slim autogen-lite.input + GitHub Actions CI/Release"]
```

For developers who want to compile a custom ultra-slim **LibreOffice 25.x** binary with LTO and stripped Qt/KDE/Java modules on CI runners, see [cpp-patches/README.md](cpp-patches/README.md).

---

## 🌐 Windows → Linux Ecosystem Hub

LibreFluent includes a built-in CLI & GUI **Ecosystem Hub** (`./ecosystem/ecosystem_manager.py`) that detects installed apps and guides Windows migrants to the best lightweight open-source equivalents:

| Windows / Microsoft Tool | Recommended Open-Source Linux Equivalent | Tier |
|---|---|---|
| **Word, Excel, PowerPoint, Visio** | **LibreFluent (Patched LibreOffice)** | Core |
| **Calibri, Cambria, Arial, Times New Roman** | **Crosextra Carlito / Caladea + Liberation** | Core |
| **OneNote (Stylus & PDF)** | **Xournal++** | Ecosystem |
| **OneNote (Notebooks & Sync)** | **Joplin** | Ecosystem |
| **Outlook** | **Thunderbird / Betterbird** | Ecosystem |
| **OneDrive** | **Syncthing / Nextcloud Desktop / rclone** | Ecosystem |
| **Snipping Tool** | **Flameshot** | Ecosystem |
| **Microsoft Paint** | **Drawing / Pinta** | Ecosystem |

---

## ❓ FAQ

<details>
<summary><strong>Does LibreFluent break LibreOffice system updates (apt / dnf / pacman)?</strong></summary>
<br/>
<strong>No.</strong> By default, LibreFluent installs purely in user space via official LibreOffice <code>.oxt</code> extension layers and profile overrides. Your system packages stay 100% untouched and update normally.
</details>

<details>
<summary><strong>What if I prefer open standard .odt / .ods / .odp instead of .docx / .xlsx / .pptx?</strong></summary>
<br/>
Pass <code>--odf-default</code> when running <code>./tools/install.sh --odf-default</code>, or toggle it with one click inside <strong>LibreFluent Control Center</strong>.
</details>

<details>
<summary><strong>Does it work on Ubuntu, Fedora, Arch, Pop!_OS, or Zorin OS — not just Linux Mint?</strong></summary>
<br/>
<strong>Yes!</strong> The <code>./tools/install.sh</code> script works on any Linux distribution running LibreOffice 7.6, 24.x, or 25.x. The <code>.deb</code> packager specifically targets Debian, Ubuntu, Pop!_OS, Zorin OS, and Linux Mint.
</details>

<details>
<summary><strong>Is it completely safe to try and remove?</strong></summary>
<br/>
<strong>Yes.</strong> On first install, LibreFluent creates a pristine snapshot in <code>~/.config/libreoffice/4/.librefluent-backup</code>. Running <code>./tools/uninstall.sh</code> removes every extension, UI override, font rule, template, launcher, and CSS import cleanly — verified automatically on every commit by <code>./tests/verify.sh</code>.
</details>

---

## 🤝 Contributing & Verification

Contributions are welcome — whether it's an MS Office shortcut we missed, a Ribbon polish tweak, a new document template, a translation, or a C++ Quilt patch!

1. Read [CONTRIBUTING.md](CONTRIBUTING.md).
2. Run the full 6-stage automated verification suite before opening a PR:
   ```bash
   ./tests/verify.sh
   ```

If LibreFluent helped make your switch to Linux smoother, consider giving the repo a **⭐ Star** so more Windows-to-Linux migrants can find it!

---

## 📄 License & Trademarks

- Licensed under the **Mozilla Public License Version 2.0 ([MPL-2.0](LICENSE))**, aligned with LibreOffice's upstream license.
- **Disclaimer:** LibreFluent is an independent community open-source project and is not affiliated with, endorsed by, or sponsored by The Document Foundation or Microsoft Corporation. *LibreOffice* is a registered trademark of The Document Foundation; *Microsoft*, *Windows*, *Word*, *Excel*, *PowerPoint*, and *Office* are trademarks of Microsoft Corporation, referenced solely for interoperability.
