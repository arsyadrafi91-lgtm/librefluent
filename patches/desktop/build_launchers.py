#!/usr/bin/env python3
"""Install / generate LibreFluent fast-start desktop launchers (--nologo)
with custom Fluent SVG app icons and clean app descriptions."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
APPS_ICONS_DIR = ROOT_DIR / "patches" / "icons" / "apps"

LAUNCHERS = [
    (
        "librefluent-writer.desktop",
        "LibreFluent Writer",
        "Word-Compatible Document Editor (LibreOffice Writer — Ultra-Light)",
        "libreoffice --nologo --writer %U",
        "librefluent-writer",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document;application/msword;application/vnd.oasis.opendocument.text;",
        "Office;WordProcessor;",
    ),
    (
        "librefluent-calc.desktop",
        "LibreFluent Calc",
        "Excel-Compatible Spreadsheet Editor (LibreOffice Calc — Ultra-Light)",
        "libreoffice --nologo --calc %U",
        "librefluent-calc",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;application/vnd.ms-excel;application/vnd.oasis.opendocument.spreadsheet;",
        "Office;Spreadsheet;",
    ),
    (
        "librefluent-impress.desktop",
        "LibreFluent Impress",
        "PowerPoint-Compatible Presentations (LibreOffice Impress — Ultra-Light)",
        "libreoffice --nologo --impress %U",
        "librefluent-impress",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation;application/vnd.ms-powerpoint;application/vnd.oasis.opendocument.presentation;",
        "Office;Presentation;",
    ),
    (
        "librefluent-draw.desktop",
        "LibreFluent Draw",
        "Diagrams, Flowcharts & PDF Editor (LibreOffice Draw — Ultra-Light)",
        "libreoffice --nologo --draw %U",
        "librefluent-draw",
        "application/vnd.oasis.opendocument.graphics;application/pdf;",
        "Office;Graphics;",
    ),
]


def install_launchers(apps_dir: Path, icons_dir: Path, cc_exec: str | None = None) -> None:
    apps_dir.mkdir(parents=True, exist_ok=True)
    icons_dir.mkdir(parents=True, exist_ok=True)

    # Copy Fluent SVG app icons
    for svg in APPS_ICONS_DIR.glob("librefluent-*.svg"):
        shutil.copy2(svg, icons_dir / svg.name)

    for fname, name, comment, exec_cmd, icon, mime, cats in LAUNCHERS:
        content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name={name}
Comment={comment}
Exec={exec_cmd}
Icon={icon}
Terminal=false
Categories={cats}
MimeType={mime}
StartupNotify=true
"""
        dest = apps_dir / fname
        dest.write_text(content, encoding="utf-8")
        dest.chmod(0o755)

    if cc_exec:
        quoted_exec = f'"{cc_exec}"' if " " in cc_exec else cc_exec
        cc_content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=LibreFluent Control Center
Comment=Manage MS-Office Mode, Performance Profile, Benchmark & Linux Ecosystem Hub
Exec={quoted_exec}
Icon=librefluent-cc
Terminal=false
Categories=Office;Settings;
StartupNotify=true
"""
        cc_dest = apps_dir / "librefluent-control-center.desktop"
        cc_dest.write_text(cc_content, encoding="utf-8")
        cc_dest.chmod(0o755)

    print(f"[OK] Installed LibreFluent fast-start desktop launchers in {apps_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Install LibreFluent fast-start .desktop launchers & icons")
    parser.add_argument("--apps-dir", type=Path, default=Path.home() / ".local/share/applications")
    parser.add_argument("--icons-dir", type=Path, default=Path.home() / ".local/share/icons/hicolor/scalable/apps")
    parser.add_argument("--cc-exec", type=str, default=str(ROOT_DIR / "tools/control-center/librefluent_cc.py"))
    args = parser.parse_args()
    install_launchers(args.apps_dir, args.icons_dir, args.cc_exec)


if __name__ == "__main__":
    main()
