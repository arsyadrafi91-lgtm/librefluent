#!/usr/bin/env python3
"""LibreFluent Windows-to-Linux Open-Source Ecosystem Advisor & Status Checker."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

ECO_DIR = Path(__file__).resolve().parent
PROFILES_FILE = ECO_DIR / "profiles.json"


def check_installed(item: dict) -> tuple[bool, str]:
    if item.get("check_font"):
        proc = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, check=False)
        found = item["check_font"].lower() in proc.stdout.lower()
        return found, "Installed (Font)" if found else "Not installed"

    if item.get("binary") and shutil.which(item["binary"]):
        return True, f"Installed ({item['binary']})"

    if item.get("flatpak_id") and shutil.which("flatpak"):
        proc = subprocess.run(
            ["flatpak", "info", item["flatpak_id"]],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            return True, "Installed (Flatpak)"

    return False, "Available"


def install_hint(item: dict) -> str:
    if item.get("apt_package"):
        return f"sudo apt install {item['apt_package']}"
    if item.get("flatpak_id"):
        return f"flatpak install flathub {item['flatpak_id']}"
    return "Built-in"


def collect_status() -> list[dict]:
    data = json.loads(PROFILES_FILE.read_text(encoding="utf-8"))
    rows = []
    for item in data["apps"]:
        installed, detail = check_installed(item)
        rows.append({
            **item,
            "installed": installed,
            "status_detail": detail,
            "install_cmd": install_hint(item),
        })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="LibreFluent Linux Ecosystem Hub CLI")
    parser.add_argument("--json", action="store_true", help="Output status as JSON")
    args = parser.parse_args()

    rows = collect_status()
    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return

    print("\n=== LibreFluent Windows -> Linux Open-Source Ecosystem Hub ===")
    print(f"  {'Windows / MS Tool':<36} {'Open-Source Linux':<34} {'Status':<18}")
    print("  " + "-" * 92)
    for r in rows:
        tag = "[OK]" if r["installed"] else "[--]"
        print(f"  {r['ms_equivalent']:<36} {r['linux_app']:<34} {tag} {r['status_detail']}")
    print("\nTip: Jalankan perintah install yang diinginkan atau buka LibreFluent Control Center -> Tab Ecosystem Hub.")


if __name__ == "__main__":
    main()
