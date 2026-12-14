#!/usr/bin/env python3
"""Build LibreFluent Power Tools (.oxt) UNO Extension.

Uses LibreOffice's built-in StarBasic engine (zero external runtime packages,
instant load time, works across every Linux distro out of the box) and registers
context-aware "LibreFluent" menu commands in Writer, Calc, and Impress via Addons.xcu.
"""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

EXT_DIR = Path(__file__).resolve().parent
SRC_DIR = EXT_DIR / "src"
ROOT_DIR = EXT_DIR.parent.parent
DEFAULT_OUT = ROOT_DIR / "build" / "librefluent-powertools.oxt"

EXT_ID = "org.librefluent.powertools"
EXT_VERSION = "0.3.0"

DESCRIPTION_XML = f"""<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
             xmlns:d="http://openoffice.org/extensions/description/2006"
             xmlns:lo="http://libreoffice.org/extensions/description/2011"
             xmlns:xlink="http://www.w3.org/1999/xlink">
  <identifier value="{EXT_ID}"/>
  <version value="{EXT_VERSION}"/>
  <display-name>
    <name lang="en">LibreFluent Power Tools (Calc, Writer &amp; Impress Productivity Suite)</name>
  </display-name>
  <publisher>
    <name lang="en" xlink:href="https://www.libreoffice.org">LibreFluent Open-Source Project</name>
  </publisher>
  <dependencies>
    <lo:LibreOffice-minimal-version value="7.6" d:name="LibreOffice 7.6"/>
  </dependencies>
</description>
"""

SCRIPT_XLB = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE library:library PUBLIC "-//OpenOffice.org//DTD OfficeDocument 1.0//EN" "library.dtd">
<library:library xmlns:library="http://openoffice.org/2000/library" library:name="LibreFluentPower" library:readonly="true" library:passwordprotected="false">
  <library:element library:name="LibreFluentCalc"/>
  <library:element library:name="LibreFluentWriter"/>
  <library:element library:name="LibreFluentImpress"/>
</library:library>
"""

DIALOG_XLB = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE library:library PUBLIC "-//OpenOffice.org//DTD OfficeDocument 1.0//EN" "library.dtd">
<library:library xmlns:library="http://openoffice.org/2000/library" library:name="LibreFluentPower" library:readonly="true" library:passwordprotected="false"/>
"""

ADDONS_XCU = """<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data
    xmlns:oor="http://openoffice.org/2001/registry"
    xmlns:xs="http://www.w3.org/2001/XMLSchema"
    oor:name="Addons"
    oor:package="org.openoffice.Office">
  <node oor:name="AddonUI">
    <node oor:name="OfficeMenuBar">
      <!-- Calc Menu -->
      <node oor:name="org.librefluent.powertools.calc" oor:op="replace">
        <prop oor:name="Title" oor:type="xs:string">
          <value xml:lang="en-US">~LibreFluent</value>
        </prop>
        <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
        <prop oor:name="Context" oor:type="xs:string">
          <value>com.sun.star.sheet.SpreadsheetDocument</value>
        </prop>
        <node oor:name="Submenu">
          <node oor:name="m1" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentCalc.PasteValuesInstant?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Paste Values Only (Instant)</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
          <node oor:name="m2" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentCalc.FormatExcelTableHeader?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Format Header + AutoFilter + Freeze Top Row</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
          <node oor:name="m3" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentCalc.RemoveDuplicatesSelection?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Remove Duplicate Rows (Selection)</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
          <node oor:name="m4" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentCalc.QuickFormatCurrencyIDR?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Quick Format Rupiah (IDR) + Auto-Fit</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
        </node>
      </node>

      <!-- Writer Menu -->
      <node oor:name="org.librefluent.powertools.writer" oor:op="replace">
        <prop oor:name="Title" oor:type="xs:string">
          <value xml:lang="en-US">~LibreFluent</value>
        </prop>
        <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
        <prop oor:name="Context" oor:type="xs:string">
          <value>com.sun.star.text.TextDocument</value>
        </prop>
        <node oor:name="Submenu">
          <node oor:name="w1" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentWriter.ApplyModernWordStyles?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Apply Modern Word Typography (Calibri/Cambria)</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
          <node oor:name="w2" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentWriter.InsertModernCoverBlock?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Insert Modern Document Title Header</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
          <node oor:name="w3" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentWriter.CleanSelectionFormatting?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Clean Direct Formatting (Selection)</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
        </node>
      </node>

      <!-- Impress Menu -->
      <node oor:name="org.librefluent.powertools.impress" oor:op="replace">
        <prop oor:name="Title" oor:type="xs:string">
          <value xml:lang="en-US">~LibreFluent</value>
        </prop>
        <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
        <prop oor:name="Context" oor:type="xs:string">
          <value>com.sun.star.presentation.PresentationDocument</value>
        </prop>
        <node oor:name="Submenu">
          <node oor:name="p1" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentImpress.ApplyWidescreen16x9?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Convert All Slides to Widescreen 16:9</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
          <node oor:name="p2" oor:op="replace">
            <prop oor:name="URL" oor:type="xs:string"><value>vnd.sun.star.script:LibreFluentPower.LibreFluentImpress.DuplicateSlideQuick?language=Basic&amp;location=application</value></prop>
            <prop oor:name="Title" oor:type="xs:string"><value xml:lang="en-US">Duplicate Current Slide</value></prop>
            <prop oor:name="Target" oor:type="xs:string"><value>_self</value></prop>
          </node>
        </node>
      </node>
    </node>
  </node>
</oor:component-data>
"""

MANIFEST_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE manifest:manifest PUBLIC "-//OpenOffice.org//DTD Manifest 1.0//EN" "Manifest.dtd">
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
  <manifest:file-entry manifest:media-type="application/vnd.sun.star.basic-library" manifest:full-path="LibreFluentPower/"/>
  <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="Addons.xcu"/>
</manifest:manifest>
"""


def build_powertools_oxt(out_path: Path = DEFAULT_OUT) -> None:
    modules = ["LibreFluentCalc.xba", "LibreFluentWriter.xba", "LibreFluentImpress.xba"]
    for mod in modules:
        ET.parse(SRC_DIR / mod)
    ET.fromstring(ADDONS_XCU)
    ET.fromstring(DESCRIPTION_XML)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("description.xml", DESCRIPTION_XML.encode("utf-8"))
        zf.writestr("META-INF/manifest.xml", MANIFEST_XML.encode("utf-8"))
        zf.writestr("Addons.xcu", ADDONS_XCU.encode("utf-8"))
        zf.writestr("LibreFluentPower/script.xlb", SCRIPT_XLB.encode("utf-8"))
        zf.writestr("LibreFluentPower/dialog.xlb", DIALOG_XLB.encode("utf-8"))
        for mod in modules:
            zf.write(SRC_DIR / mod, arcname=f"LibreFluentPower/{mod}")

    print(f"[OK] Built {out_path} ({len(modules)} StarBasic Power Tools modules + Addons.xcu)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build LibreFluent Power Tools .oxt")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    build_powertools_oxt(args.output)


if __name__ == "__main__":
    main()
