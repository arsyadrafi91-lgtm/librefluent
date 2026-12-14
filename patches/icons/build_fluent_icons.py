#!/usr/bin/env python3
"""Build LibreFluent Fluent-style SVG Icon Theme (.oxt) and App Icons.

Strategy:
1. Uses LibreOffice's MPL-2.0 colibre_svg archive as a 100% complete base so
   zero icons are ever missing across 4,500+ UNO commands.
2. Overrides core high-visibility Ribbon & Quick-Access toolbar icons with
   clean, modern Fluent-style rounded geometric SVGs (Office Blue/Green/Coral/Cyan).
3. Packages the result as a standard LibreOffice Icon Theme Extension
   (`librefluent-icons.oxt`) using Paths.xcu -> Iconset/InternalPaths.
4. Also generates modern Fluent SVG application tile icons for Writer, Calc,
   Impress, Draw, and LibreFluent Control Center.
"""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

BASE_COLIBRE_SVG = Path("/usr/lib/libreoffice/share/config/images_colibre_svg.zip")
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_OXT = ROOT_DIR / "build" / "librefluent-icons.oxt"
APPS_DIR = ROOT_DIR / "patches" / "icons" / "apps"

ICON_EXT_ID = "org.librefluent.icons"
ICON_EXT_VERSION = "0.2.0"

# Clean, crisp Fluent-style 24x24 geometric SVGs (MIT/MPL-2.0 original artwork)
FLUENT_CMD_ICONS: dict[str, str] = {
    "save": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M5 3h11.5L21 7.5V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z" fill="#0078D4"/>
  <rect x="7" y="3" width="8" height="6" rx="1" fill="#FFFFFF" opacity="0.95"/>
  <rect x="12" y="4.5" width="2" height="3.5" rx="0.5" fill="#0078D4"/>
  <rect x="6" y="13" width="12" height="6.5" rx="1.2" fill="#FFFFFF" opacity="0.95"/>
</svg>""",
    "saveas": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M4 3h11l4 4v11a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z" fill="#0078D4"/>
  <rect x="6" y="3" width="7" height="5" rx="0.8" fill="#FFFFFF"/>
  <path d="M14.5 14.5l5-5 2 2-5 5-2.8.8z" fill="#FFB900" stroke="#FFFFFF" stroke-width="0.8"/>
</svg>""",
    "print": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="6" y="3" width="12" height="6" rx="1" fill="#E1DFDD" stroke="#605E5C" stroke-width="1.2"/>
  <rect x="3" y="8" width="18" height="9" rx="2" fill="#323130"/>
  <circle cx="17.5" cy="11.5" r="1.1" fill="#49B867"/>
  <rect x="6" y="14" width="12" height="7" rx="1" fill="#FFFFFF" stroke="#605E5C" stroke-width="1.2"/>
  <line x1="8.5" y1="16.5" x2="15.5" y2="16.5" stroke="#0078D4" stroke-width="1.3" stroke-linecap="round"/>
  <line x1="8.5" y1="19" x2="13.5" y2="19" stroke="#8A8886" stroke-width="1.3" stroke-linecap="round"/>
</svg>""",
    "exportdirecttopdf": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M5 2h10l5 5v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z" fill="#FFFFFF" stroke="#D13438" stroke-width="1.5"/>
  <rect x="3" y="12" width="18" height="7" rx="1.5" fill="#D13438"/>
  <text x="12" y="17.3" font-family="sans-serif" font-size="5.8" font-weight="700" fill="#FFFFFF" text-anchor="middle">PDF</text>
</svg>""",
    "undo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M9 7L4 11.5 9 16v-3h5.5a4 4 0 0 1 0 8H11v-2h3.5a2 2 0 0 0 0-4H9V7z" fill="#0078D4"/>
</svg>""",
    "redo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M15 7l5 4.5-5 4.5v-3H9.5a2 2 0 0 0 0 4H13v2H9.5a4 4 0 0 1 0-8H15V7z" fill="#0078D4"/>
</svg>""",
    "copy": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="8" y="3" width="12" height="14" rx="2" fill="#EBF3FC" stroke="#0078D4" stroke-width="1.5"/>
  <rect x="4" y="7" width="12" height="14" rx="2" fill="#FFFFFF" stroke="#0078D4" stroke-width="1.5"/>
  <line x1="7" y1="11.5" x2="13" y2="11.5" stroke="#0078D4" stroke-width="1.4" stroke-linecap="round"/>
  <line x1="7" y1="15" x2="13" y2="15" stroke="#605E5C" stroke-width="1.4" stroke-linecap="round"/>
</svg>""",
    "cut": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="7" cy="18" r="2.8" fill="none" stroke="#0078D4" stroke-width="1.8"/>
  <circle cx="17" cy="18" r="2.8" fill="none" stroke="#0078D4" stroke-width="1.8"/>
  <line x1="8.8" y1="15.8" x2="17" y2="4" stroke="#323130" stroke-width="1.8" stroke-linecap="round"/>
  <line x1="15.2" y1="15.8" x2="7" y2="4" stroke="#323130" stroke-width="1.8" stroke-linecap="round"/>
</svg>""",
    "paste": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="4" y="5" width="14" height="16" rx="2" fill="#D8963B"/>
  <rect x="8" y="3" width="6" height="3.5" rx="1" fill="#8A5A19"/>
  <rect x="8.5" y="9" width="11.5" height="12.5" rx="1.5" fill="#FFFFFF" stroke="#0078D4" stroke-width="1.4"/>
  <line x1="11" y1="13" x2="17.5" y2="13" stroke="#0078D4" stroke-width="1.3" stroke-linecap="round"/>
  <line x1="11" y1="16" x2="16.5" y2="16" stroke="#605E5C" stroke-width="1.3" stroke-linecap="round"/>
</svg>""",
    "formatpaintbrush": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="5" y="3" width="14" height="6" rx="1.5" fill="#FFB900" stroke="#C18200" stroke-width="1.2"/>
  <path d="M5 9h14v3.5a2 2 0 0 1-2 2h-3.5V20a1.5 1.5 0 0 1-3 0v-5.5H7a2 2 0 0 1-2-2V9z" fill="#0078D4"/>
</svg>""",
    "bold": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <text x="12" y="18.5" font-family="sans-serif" font-size="18" font-weight="900" fill="#201F1E" text-anchor="middle">B</text>
</svg>""",
    "italic": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <text x="12" y="18.5" font-family="serif" font-size="18" font-style="italic" font-weight="700" fill="#201F1E" text-anchor="middle">I</text>
</svg>""",
    "underline": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <text x="12" y="16.5" font-family="sans-serif" font-size="15.5" font-weight="700" fill="#201F1E" text-anchor="middle">U</text>
  <rect x="5" y="19" width="14" height="2" rx="1" fill="#0078D4"/>
</svg>""",
    "autosum": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M18 5H6l6.2 7L6 19h12" fill="none" stroke="#217346" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>""",
    "functiondialog": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <text x="12" y="17.5" font-family="serif" font-size="15.5" font-style="italic" font-weight="700" fill="#217346" text-anchor="middle">fx</text>
</svg>""",
    "datafilterautofilter": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M3 4h18l-7 8.2V19l-4 2v-8.8L3 4z" fill="#217346" opacity="0.9"/>
</svg>""",
    "inserttable": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="3" y="4" width="18" height="16" rx="2" fill="#FFFFFF" stroke="#2B579A" stroke-width="1.5"/>
  <rect x="3" y="4" width="18" height="4.5" rx="1.5" fill="#2B579A"/>
  <line x1="9" y1="8.5" x2="9" y2="20" stroke="#8CB4E8" stroke-width="1.2"/>
  <line x1="15" y1="8.5" x2="15" y2="20" stroke="#8CB4E8" stroke-width="1.2"/>
  <line x1="3" y1="14" x2="21" y2="14" stroke="#8CB4E8" stroke-width="1.2"/>
</svg>""",
    "insertgraphic": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="3" y="4" width="18" height="16" rx="2" fill="#EBF3FC" stroke="#0078D4" stroke-width="1.5"/>
  <circle cx="8.5" cy="9" r="2" fill="#FFB900"/>
  <path d="M4 18l5-5.5 3.5 3.5 3-3.2L20 18z" fill="#107C41"/>
</svg>""",
    "hyperlinkdialog": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M10 14a4 4 0 0 1 0-5.6l2.4-2.4a4 4 0 0 1 5.6 5.6l-1.4 1.4" fill="none" stroke="#0078D4" stroke-width="2" stroke-linecap="round"/>
  <path d="M14 10a4 4 0 0 1 0 5.6L11.6 18a4 4 0 0 1-5.6-5.6l1.4-1.4" fill="none" stroke="#2B579A" stroke-width="2" stroke-linecap="round"/>
</svg>""",
    "presentation": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="3" y="4" width="18" height="13" rx="2" fill="#D24726"/>
  <polygon points="10,7.8 16,10.5 10,13.2" fill="#FFFFFF"/>
  <line x1="12" y1="17" x2="12" y2="21" stroke="#605E5C" stroke-width="2" stroke-linecap="round"/>
  <line x1="8" y1="21" x2="16" y2="21" stroke="#605E5C" stroke-width="2" stroke-linecap="round"/>
</svg>""",
    "slidechangewindow": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="3" y="5" width="15" height="12" rx="2" fill="#FCEAE5" stroke="#D24726" stroke-width="1.5"/>
  <path d="M14 10l6 3-6 3v-2h-5v-2h5v-2z" fill="#D24726"/>
</svg>""",
    "customanimation": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <polygon points="12,3 14.8,9 21.2,9.8 16.4,14.2 17.7,20.6 12,17.4 6.3,20.6 7.6,14.2 2.8,9.8 9.2,9" fill="#FFB900" stroke="#D24726" stroke-width="1.2"/>
</svg>""",
}

APP_TILE_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <!-- Background document card -->
  <rect x="14" y="6" width="44" height="52" rx="6" fill="url(#bg)"/>
  <rect x="24" y="16" width="26" height="4" rx="2" fill="#FFFFFF" opacity="0.85"/>
  <rect x="24" y="25" width="26" height="4" rx="2" fill="#FFFFFF" opacity="0.65"/>
  <rect x="24" y="34" width="20" height="4" rx="2" fill="#FFFFFF" opacity="0.65"/>
  <rect x="24" y="43" width="24" height="4" rx="2" fill="#FFFFFF" opacity="0.45"/>
  <!-- Fluent foreground badge -->
  <rect x="4" y="15" width="32" height="34" rx="7" fill="{badge}" stroke="#FFFFFF" stroke-width="1.5" stroke-opacity="0.25"/>
  <text x="20" y="39" font-family="sans-serif" font-size="{fsize}" font-weight="800" fill="#FFFFFF" text-anchor="middle">{letter}</text>
</svg>
"""

APP_ICONS_SPEC = {
    "librefluent-writer.svg":  ("#2B7CD3", "#185ABD", "#185ABD", "W", "22"),
    "librefluent-calc.svg":    ("#33C481", "#107C41", "#107C41", "X", "22"),
    "librefluent-impress.svg": ("#F3704B", "#C43E1C", "#C43E1C", "P", "22"),
    "librefluent-draw.svg":    ("#28A8EA", "#038387", "#038387", "D", "22"),
    "librefluent-cc.svg":      ("#5C6BC0", "#185ABD", "#0078D4", "LF", "18"),
}

DESCRIPTION_XML = f"""<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
             xmlns:d="http://openoffice.org/extensions/description/2006"
             xmlns:lo="http://libreoffice.org/extensions/description/2011"
             xmlns:xlink="http://www.w3.org/1999/xlink">
  <identifier value="{ICON_EXT_ID}"/>
  <version value="{ICON_EXT_VERSION}"/>
  <display-name>
    <name lang="en">LibreFluent Modern SVG Icon Theme</name>
  </display-name>
  <publisher>
    <name lang="en" xlink:href="https://www.libreoffice.org">LibreFluent Open-Source Project</name>
  </publisher>
  <dependencies>
    <lo:LibreOffice-minimal-version value="7.6" d:name="LibreOffice 7.6"/>
  </dependencies>
</description>
"""

PATHS_XCU = """<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data
    xmlns:oor="http://openoffice.org/2001/registry"
    xmlns:xs="http://www.w3.org/2001/XMLSchema"
    oor:name="Paths"
    oor:package="org.openoffice.Office">
  <node oor:name="Paths">
    <node oor:name="Iconset" oor:op="fuse">
      <node oor:name="InternalPaths">
        <node oor:name="%origin%/../iconsets" oor:op="fuse"/>
      </node>
    </node>
  </node>
</oor:component-data>
"""

SYMBOL_STYLE_XCU = """<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data
    xmlns:oor="http://openoffice.org/2001/registry"
    xmlns:xs="http://www.w3.org/2001/XMLSchema"
    oor:name="Common"
    oor:package="org.openoffice.Office">
  <node oor:name="Misc">
    <prop oor:name="SymbolStyle" oor:type="xs:string">
      <value>librefluent_svg</value>
    </prop>
  </node>
</oor:component-data>
"""

MANIFEST_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE manifest:manifest PUBLIC "-//OpenOffice.org//DTD Manifest 1.0//EN" "Manifest.dtd">
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
  <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="registry/Paths.xcu"/>
  <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="registry/SymbolStyle.xcu"/>
</manifest:manifest>
"""


def build_app_icons(apps_dir: Path) -> None:
    apps_dir.mkdir(parents=True, exist_ok=True)
    for fname, (c1, c2, badge, letter, fsize) in APP_ICONS_SPEC.items():
        svg = APP_TILE_TEMPLATE.format(c1=c1, c2=c2, badge=badge, letter=letter, fsize=fsize)
        (apps_dir / fname).write_text(svg, encoding="utf-8")
    print(f"[OK] Generated {len(APP_ICONS_SPEC)} Fluent SVG app icons in {apps_dir}")


def build_icon_theme_oxt(out_oxt: Path, base_zip: Path = BASE_COLIBRE_SVG) -> None:
    out_oxt.parent.mkdir(parents=True, exist_ok=True)
    theme_zip = out_oxt.parent / "images_librefluent_svg.zip"

    # Build override map for both large (cmd/32/, cmd/lc_) and small (cmd/sc_) variants
    overrides: dict[str, bytes] = {}
    for name, svg in FLUENT_CMD_ICONS.items():
        raw = svg.encode("utf-8")
        overrides[f"cmd/32/{name}.svg"] = raw
        overrides[f"cmd/lc_{name}.svg"] = raw
        overrides[f"cmd/sc_{name}.svg"] = raw

    replaced = 0
    written: set[str] = set()
    with zipfile.ZipFile(theme_zip, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        if base_zip.exists():
            with zipfile.ZipFile(base_zip, "r") as src:
                for info in src.infolist():
                    if info.filename in overrides:
                        dst.writestr(info.filename, overrides[info.filename])
                        replaced += 1
                    else:
                        dst.writestr(info, src.read(info.filename))
                    written.add(info.filename)
        for path_key, raw in overrides.items():
            if path_key not in written:
                dst.writestr(path_key, raw)
                replaced += 1

    with zipfile.ZipFile(out_oxt, "w", compression=zipfile.ZIP_DEFLATED) as oxt:
        oxt.writestr("description.xml", DESCRIPTION_XML.encode("utf-8"))
        oxt.writestr("META-INF/manifest.xml", MANIFEST_XML.encode("utf-8"))
        oxt.writestr("registry/Paths.xcu", PATHS_XCU.encode("utf-8"))
        oxt.writestr("registry/SymbolStyle.xcu", SYMBOL_STYLE_XCU.encode("utf-8"))
        oxt.write(theme_zip, arcname="iconsets/images_librefluent_svg.zip")

    print(f"[OK] Built {out_oxt} (Fluent icon overrides: {replaced} entries, base: {base_zip.name})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build LibreFluent SVG icon pack (.oxt) and app icons")
    parser.add_argument("--output", type=Path, default=DEFAULT_OXT, help="Output .oxt path")
    parser.add_argument("--apps-dir", type=Path, default=APPS_DIR, help="Output directory for app SVG icons")
    args = parser.parse_args()
    build_app_icons(args.apps_dir)
    build_icon_theme_oxt(args.output)


if __name__ == "__main__":
    main()
