#!/usr/bin/env python3
"""Build the LibreFluent core configuration extension (.oxt).

Packaging registry patches as a standard LibreOffice .oxt extension lets
LibreOffice's configmgr manage them as a clean, atomic, reversible layer
above system defaults and below user preferences — without corrupting
registrymodifications.xcu.
"""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
REGISTRY_DIR = ROOT_DIR / "patches" / "registry"
DEFAULT_OUT = ROOT_DIR / "build" / "librefluent-core.oxt"

EXTENSION_ID = "org.librefluent.core"
EXTENSION_VERSION = "0.1.0"

DESCRIPTION_XML = f"""<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
             xmlns:d="http://openoffice.org/extensions/description/2006"
             xmlns:lo="http://libreoffice.org/extensions/description/2011"
             xmlns:xlink="http://www.w3.org/1999/xlink">
  <identifier value="{EXTENSION_ID}"/>
  <version value="{EXTENSION_VERSION}"/>
  <display-name>
    <name lang="en">LibreFluent Core — MS Office Experience &amp; Performance Patch</name>
  </display-name>
  <publisher>
    <name lang="en" xlink:href="https://www.libreoffice.org">LibreFluent Open-Source Project</name>
  </publisher>
  <dependencies>
    <lo:LibreOffice-minimal-version value="7.6" d:name="LibreOffice 7.6"/>
  </dependencies>
</description>
"""


def build_oxt(out_path: Path, odf_default: bool = False, classic_ui: bool = False) -> list[str]:
    xcu_files = [
        "Common-Fonts-Compat.xcu",
        "Common-Performance.xcu",
        "Calc-ExcelCompat.xcu",
        "Writer-WordCompat.xcu",
        "Accelerators-MSOffice.xcu",
    ]
    if not odf_default:
        xcu_files.insert(0, "Setup-OOXML.xcu")
    if not classic_ui:
        xcu_files.extend([
            "ToolbarMode-Ribbon.xcu",
            "WriterWindowState-Ribbon.xcu",
            "CalcWindowState-Ribbon.xcu",
            "ImpressWindowState-Ribbon.xcu",
            "DrawWindowState-Ribbon.xcu",
        ])

    # Validate every XCU XML before bundling
    for fname in xcu_files:
        fpath = REGISTRY_DIR / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing registry patch: {fpath}")
        ET.parse(fpath)

    manifest_entries = "\n".join(
        f'  <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" '
        f'manifest:full-path="registry/{fname}"/>'
        for fname in xcu_files
    )
    manifest_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE manifest:manifest PUBLIC "-//OpenOffice.org//DTD Manifest 1.0//EN" "Manifest.dtd">
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
{manifest_entries}
</manifest:manifest>
"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("description.xml", DESCRIPTION_XML.encode("utf-8"))
        zf.writestr("META-INF/manifest.xml", manifest_xml.encode("utf-8"))
        for fname in xcu_files:
            zf.write(REGISTRY_DIR / fname, arcname=f"registry/{fname}")

    return xcu_files


def main() -> None:
    parser = argparse.ArgumentParser(description="Build LibreFluent .oxt configuration extension")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT, help="Output .oxt path")
    parser.add_argument("--odf-default", action="store_true", help="Keep ODF (.odt/.ods/.odp) as default save format")
    parser.add_argument("--classic-ui", action="store_true", help="Do not switch to Tabbed Ribbon UI")
    args = parser.parse_args()

    included = build_oxt(args.output, odf_default=args.odf_default, classic_ui=args.classic_ui)
    print(f"[OK] Built {args.output} ({len(included)} registry layers: {', '.join(included)})")


if __name__ == "__main__":
    main()
