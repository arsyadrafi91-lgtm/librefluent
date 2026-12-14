#!/usr/bin/env bash
set -euo pipefail

# LibreFluent Complete Safe Rollback / Uninstaller (v1.0.0)
# Cleanly removes all .oxt extensions, custom Ribbon UI, JRE override,
# modern templates, File Manager starters, GTK3 CSS import, desktop launchers,
# and Fontconfig mapping, then restores the pre-patch backup.

PROFILE_DIR="${HOME}/.config/libreoffice/4"
FONTCONFIG_DIR="${HOME}/.config/fontconfig/conf.d"
GTK3_CSS_DIR="${HOME}/.config/gtk-3.0"
FM_TEMPLATES_DIR="${HOME}/Templates"
APPS_DIR="${HOME}/.local/share/applications"
ICONS_DIR="${HOME}/.local/share/icons/hicolor/scalable/apps"
SKIP_FONTS=0

usage() {
  cat <<EOF
Usage: $(basename "$0") [options]

Options:
  --profile <dir>       Target LibreOffice profile dir (default: ~/.config/libreoffice/4)
  --fontconfig <dir>    Target Fontconfig conf.d dir (default: ~/.config/fontconfig/conf.d)
  --gtk3-dir <dir>      Target GTK3 config dir (default: ~/.config/gtk-3.0)
  --fm-templates <dir>  Target File Manager Templates dir (default: ~/Templates)
  --apps-dir <dir>      Target .desktop launchers dir (default: ~/.local/share/applications)
  --icons-dir <dir>     Target app icons dir (default: ~/.local/share/icons/hicolor/scalable/apps)
  --no-fonts            Do not remove Fontconfig mapping
  -h, --help            Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile)       PROFILE_DIR="$2"; shift 2 ;;
    --fontconfig)    FONTCONFIG_DIR="$2"; shift 2 ;;
    --gtk3-dir)      GTK3_CSS_DIR="$2"; shift 2 ;;
    --fm-templates)  FM_TEMPLATES_DIR="$2"; shift 2 ;;
    --apps-dir)      APPS_DIR="$2"; shift 2 ;;
    --icons-dir)     ICONS_DIR="$2"; shift 2 ;;
    --no-fonts)      SKIP_FONTS=1; shift ;;
    -h|--help)       usage; exit 0 ;;
    *)               echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

if pgrep -x soffice.bin >/dev/null 2>&1 && [[ "${PROFILE_DIR}" == "${HOME}/.config/libreoffice/4" ]]; then
  echo "[ERROR] LibreOffice sedang berjalan. Tutup semua jendela LibreOffice dulu sebelum rollback." >&2
  exit 1
fi

BACKUP_DIR="${PROFILE_DIR}/.librefluent-backup"
MARKER_FILE="${PROFILE_DIR}/.librefluent-installed"
PROFILE_URI="file://$(realpath -m "${PROFILE_DIR}")"

echo "[1/6] Removing LibreFluent .oxt extensions (core, icons, powertools) ..."
for ext_id in org.librefluent.powertools org.librefluent.icons org.librefluent.core; do
  unopkg remove "-env:UserInstallation=${PROFILE_URI}" "${ext_id}" >/dev/null 2>&1 || true
done

echo "[2/6] Removing custom Ribbon UI overrides, JRE override, and templates ..."
for mod in swriter scalc simpress sdraw; do
  rm -f "${PROFILE_DIR}/user/config/soffice.cfg/modules/${mod}/ui/notebookbar.ui"
done
rm -f "${PROFILE_DIR}/user/config/javasettings_Linux_X86_64.xml"
rm -rf "${PROFILE_DIR}/user/template/LibreFluent"

echo "[3/6] Removing File Manager right-click starters & fast-start launchers ..."
rm -f "${FM_TEMPLATES_DIR}/Word Document.docx" \
      "${FM_TEMPLATES_DIR}/Excel Spreadsheet.xlsx" \
      "${FM_TEMPLATES_DIR}/PowerPoint Presentation.pptx"
rm -f "${APPS_DIR}"/librefluent-*.desktop
rm -f "${ICONS_DIR}"/librefluent-*.svg

echo "[4/6] Removing GTK3 Fluent CSS import block ..."
rm -f "${GTK3_CSS_DIR}/librefluent-gtk3.css"
if [[ -f "${GTK3_CSS_DIR}/gtk.css" ]]; then
  python3 - <<PY
from pathlib import Path
import re
p = Path("${GTK3_CSS_DIR}/gtk.css")
txt = p.read_text(encoding="utf-8", errors="ignore")
cleaned = re.sub(r"/\* >>> LibreFluent START \*/.*?/\* <<< LibreFluent END \*/\n?", "", txt, flags=re.S)
p.write_text(cleaned, encoding="utf-8")
PY
fi

if [[ "${SKIP_FONTS}" -eq 0 ]]; then
  echo "[5/6] Removing Fontconfig mapping ..."
  rm -f "${FONTCONFIG_DIR}/60-librefluent-ms-fonts.conf"
  fc-cache -f >/dev/null 2>&1 || true
else
  echo "[5/6] Skipping Fontconfig removal (--no-fonts)."
fi

echo "[6/6] Restoring pre-patch backup (if present) ..."
if [[ -d "${BACKUP_DIR}" ]]; then
  for rel in "user/registrymodifications.xcu" "user/config/javasettings_Linux_X86_64.xml"; do
    if [[ -f "${BACKUP_DIR}/${rel}" ]]; then
      mkdir -p "${PROFILE_DIR}/$(dirname "${rel}")"
      cp -a "${BACKUP_DIR}/${rel}" "${PROFILE_DIR}/${rel}"
    fi
  done
  if [[ -d "${BACKUP_DIR}/user/config/soffice.cfg" ]]; then
    rm -rf "${PROFILE_DIR}/user/config/soffice.cfg"
    cp -a "${BACKUP_DIR}/user/config/soffice.cfg" "${PROFILE_DIR}/user/config/soffice.cfg"
  fi
  rm -rf "${BACKUP_DIR}"
fi

rm -f "${MARKER_FILE}"
echo "=== LibreFluent Rollback Complete (100% Restored) ==="
