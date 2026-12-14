# Contributing to LibreFluent

Thank you for helping make migrating from Windows to Linux smoother for everyone! Every contribution — from adding one missing Excel shortcut to polishing a template or fixing a Ribbon layout — makes a real difference.

## Ways to Contribute

- **Shortcuts & UX Parity:** Spot a Microsoft Word, Excel, or PowerPoint shortcut that still behaves differently? Add it to `patches/registry/Accelerators-MSOffice.xcu` (verify exact key tokens & `.uno:` commands against LibreOffice's registry!).
- **Ribbon UI Polish:** Improve Writer, Calc, Impress, or Draw Ribbon layouts in `patches/ui/build_ribbon_ui.py`.
- **Fluent SVG Icons:** Contribute crisp 24×24 SVG icons in `patches/icons/build_fluent_icons.py` (original MPL-2.0 artwork only — never copy proprietary icons!).
- **Modern Templates:** Add clean `.docx`, `.xlsx`, or `.pptx` templates in `patches/templates/generate_templates.py`.
- **Power Tools (`.oxt`):** Add StarBasic UNO helpers in `extensions/librefluent-powertools/src/`.
- **Translations & Ecosystem Profiles:** Expand `ecosystem/profiles.json` or translate docs.
- **Core C++ Quilt Patches:** Add upstreamable patches in `cpp-patches/` targeting LibreOffice 25.x+.

## Development Setup

```bash
git clone https://github.com/arsyadrafi91-lgtm/librefluent.git
cd librefluent
```

Requirements on Debian / Ubuntu / Linux Mint:
- LibreOffice 7.6+ (`libreoffice-writer`, `libreoffice-calc`, `libreoffice-impress`, `libreoffice-draw`, `libreoffice-gtk3`, `libreoffice-style-colibre`)
- Python 3.10+ & `python3-gi` (`gir1.2-gtk-3.0`)
- `dpkg-dev` (for building `.deb` packages)

## Testing Your Changes (Required Before Opening a PR)

Always run the full 6-stage automated verification suite — it validates every XML/JSON/Quilt file, tests full isolated install, live LibreOffice OOXML rendering, `.deb` packaging, and 100% clean rollback:

```bash
./tests/verify.sh
```

For performance-impacting changes, also run the interleaved A/B benchmark:

```bash
python3 ./tools/benchmark.py --ab ~/.config/libreoffice/4 --runs 3
```

## Pull Request Guidelines

1. Keep changes focused, modular, and reversible (rollback must leave zero leftover files).
2. Respect licensing and trademarks: all code and artwork must be original or MPL-2.0 compatible. Never bundle proprietary Microsoft fonts, binaries, or icons.
3. Describe *what* changed, *why* it helps migrating users, and attach a screenshot if modifying UI/icons.
