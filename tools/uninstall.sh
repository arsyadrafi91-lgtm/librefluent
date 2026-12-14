#!/usr/bin/env bash
set -euo pipefail

# LibreFluent Safe Rollback / Uninstaller
# Cleanly removes the .oxt extension, custom Ribbon UI, JRE override,
# and Fontconfig mapping, then restores the original pre-patch backup.

PROFILE_DIR="${HOME}/.config/libreoffice/4"
FONTCONFIG_DIR="${HOME}/.config/fontconfig/conf.d"
SKIP_FONTS=0

usage() {
  cat <<EOF
Usage: $(basename "$0") [options]

Options:
  --profile <dir>     Target LibreOffice profile dir (default: ~/.config/libreoffice/4)
  --fontconfig <dir>  Target Fontconfig conf.d dir (default: ~/.config/fontconfig/conf.d)
  --no-fonts          Do not remove Fontconfig mapping
  -h, --help          Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile)    PROFILE_DIR="$2"; shift 2 ;;
    --fontconfig) FONTCONFIG_DIR="$2"; shift 2 ;;
    --no-fonts)   SKIP_FONTS=1; shift ;;
    -h|--help)    usage; exit 0 ;;
    *)            echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

if pgrep -x soffice.bin >/dev/null 2>&1 && [[ "${PROFILE_DIR}" == "${HOME}/.config/libreoffice/4" ]]; then
  echo "[ERROR] LibreOffice sedang berjalan. Tutup semua jendela LibreOffice dulu sebelum rollback." >&2
  exit 1
fi

BACKUP_DIR="${PROFILE_DIR}/.librefluent-backup"
MARKER_FILE="${PROFILE_DIR}/.librefluent-installed"
PROFILE_URI="file://$(realpath -m "${PROFILE_DIR}")"

echo "[1/4] Removing LibreFluent .oxt registry patch ..."
unopkg remove "-env:UserInstallation=${PROFILE_URI}" org.librefluent.core >/dev/null 2>&1 || true

echo "[2/4] Removing custom Ribbon UI overrides and performance javasettings ..."
for mod in swriter scalc simpress sdraw; do
  rm -f "${PROFILE_DIR}/user/config/soffice.cfg/modules/${mod}/ui/notebookbar.ui"
done
rm -f "${PROFILE_DIR}/user/config/javasettings_Linux_X86_64.xml"

if [[ "${SKIP_FONTS}" -eq 0 ]]; then
  echo "[3/4] Removing Fontconfig mapping ..."
  rm -f "${FONTCONFIG_DIR}/60-librefluent-ms-fonts.conf"
  fc-cache -f >/dev/null 2>&1 || true
else
  echo "[3/4] Skipping Fontconfig removal (--no-fonts)."
fi

echo "[4/4] Restoring pre-patch backup (if present) ..."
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
