#!/usr/bin/env bash
set -euo pipefail

# LibreFluent Phase 1 Installer
# Safely backs up existing LibreOffice user config, builds and applies the
# .oxt registry patch, custom MS-Office Ribbon UI, JRE-off performance profile,
# and Fontconfig metric-compatible font rules.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

PROFILE_DIR="${HOME}/.config/libreoffice/4"
FONTCONFIG_DIR="${HOME}/.config/fontconfig/conf.d"
ODF_DEFAULT=0
CLASSIC_UI=0
SKIP_FONTS=0
INSTALL_FONT_PKGS=0
KEEP_JRE=0

usage() {
  cat <<EOF
Usage: $(basename "$0") [options]

Options:
  --profile <dir>     Target LibreOffice profile dir (default: ~/.config/libreoffice/4)
  --fontconfig <dir>  Target Fontconfig conf.d dir (default: ~/.config/fontconfig/conf.d)
  --odf-default       Keep .odt/.ods/.odp as default save formats instead of .docx/.xlsx/.pptx
  --classic-ui        Keep classic toolbar UI (apply fonts, compat, shortcuts, performance only)
  --keep-jre          Do not install JRE-disabled javasettings profile
  --no-fonts          Skip Fontconfig rule installation
  --install-fonts     Install open-source metric-compatible font packages via apt (requires sudo)
  -h, --help          Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile)       PROFILE_DIR="$2"; shift 2 ;;
    --fontconfig)    FONTCONFIG_DIR="$2"; shift 2 ;;
    --odf-default)   ODF_DEFAULT=1; shift ;;
    --classic-ui)    CLASSIC_UI=1; shift ;;
    --keep-jre)      KEEP_JRE=1; shift ;;
    --no-fonts)      SKIP_FONTS=1; shift ;;
    --install-fonts) INSTALL_FONT_PKGS=1; shift ;;
    -h|--help)       usage; exit 0 ;;
    *)               echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

# Ensure LibreOffice is not currently running on this profile
if pgrep -x soffice.bin >/dev/null 2>&1 && [[ "${PROFILE_DIR}" == "${HOME}/.config/libreoffice/4" ]]; then
  echo "[ERROR] LibreOffice sedang berjalan. Tutup semua jendela LibreOffice dulu sebelum menjalankan patch." >&2
  exit 1
fi

mkdir -p "${PROFILE_DIR}/user/config"
BACKUP_DIR="${PROFILE_DIR}/.librefluent-backup"
MARKER_FILE="${PROFILE_DIR}/.librefluent-installed"

# 1. One-time pristine backup before first patch
if [[ ! -d "${BACKUP_DIR}" ]]; then
  echo "[1/6] Creating pristine backup in ${BACKUP_DIR} ..."
  mkdir -p "${BACKUP_DIR}"
  for rel in "user/registrymodifications.xcu" "user/config/javasettings_Linux_X86_64.xml"; do
    if [[ -f "${PROFILE_DIR}/${rel}" ]]; then
      mkdir -p "${BACKUP_DIR}/$(dirname "${rel}")"
      cp -a "${PROFILE_DIR}/${rel}" "${BACKUP_DIR}/${rel}"
    fi
  done
  if [[ -d "${PROFILE_DIR}/user/config/soffice.cfg" ]]; then
    mkdir -p "${BACKUP_DIR}/user/config"
    cp -a "${PROFILE_DIR}/user/config/soffice.cfg" "${BACKUP_DIR}/user/config/soffice.cfg"
  fi
  if [[ -f "${FONTCONFIG_DIR}/60-librefluent-ms-fonts.conf" ]]; then
    cp -a "${FONTCONFIG_DIR}/60-librefluent-ms-fonts.conf" "${BACKUP_DIR}/60-librefluent-ms-fonts.conf"
  fi
else
  echo "[1/6] Pristine backup already exists at ${BACKUP_DIR} (preserved)."
fi

# 2. Optional apt install of metric-compatible open-source fonts
if [[ "${INSTALL_FONT_PKGS}" -eq 1 ]]; then
  echo "[2/6] Installing metric-compatible open-source fonts via apt ..."
  mapfile -t FONT_PKGS < <(grep -v '^\s*#' "${ROOT_DIR}/patches/fonts/packages.txt" | awk 'NF')
  sudo apt-get update -qq
  sudo apt-get install -y "${FONT_PKGS[@]}"
else
  echo "[2/6] Checking metric-compatible fonts ..."
  MISSING_FONTS=()
  fc-list : family | grep -qi "Carlito" || MISSING_FONTS+=("fonts-crosextra-carlito")
  fc-list : family | grep -qi "Caladea" || MISSING_FONTS+=("fonts-crosextra-caladea")
  if [[ "${#MISSING_FONTS[@]}" -gt 0 ]]; then
    echo "      [INFO] Metric-compatible fonts not installed yet: ${MISSING_FONTS[*]}"
    echo "             Run with --install-fonts or: sudo apt install ${MISSING_FONTS[*]}"
  else
    echo "      [OK] Carlito & Caladea metric-compatible fonts detected."
  fi
fi

# 3. Build and install .oxt core configuration extension
echo "[3/6] Building and installing LibreFluent .oxt registry patch ..."
BUILD_ARGS=(--output "${ROOT_DIR}/build/librefluent-core.oxt")
[[ "${ODF_DEFAULT}" -eq 1 ]] && BUILD_ARGS+=(--odf-default)
[[ "${CLASSIC_UI}" -eq 1 ]] && BUILD_ARGS+=(--classic-ui)
python3 "${ROOT_DIR}/tools/build_extension.py" "${BUILD_ARGS[@]}"

PROFILE_URI="file://$(realpath -m "${PROFILE_DIR}")"
# Remove existing extension silently if upgrading
unopkg remove "-env:UserInstallation=${PROFILE_URI}" org.librefluent.core >/dev/null 2>&1 || true
unopkg add --force "-env:UserInstallation=${PROFILE_URI}" "${ROOT_DIR}/build/librefluent-core.oxt"

# 4. Build and install custom Ribbon UI (notebookbar.ui)
if [[ "${CLASSIC_UI}" -eq 0 ]]; then
  echo "[4/6] Installing custom MS-Office Ribbon UI layouts (swriter, scalc, simpress, sdraw) ..."
  python3 "${ROOT_DIR}/patches/ui/build_ribbon_ui.py" \
    --outdir "${PROFILE_DIR}/user/config/soffice.cfg/modules"
else
  echo "[4/6] Skipping Ribbon UI customization (--classic-ui enabled)."
fi

# 5. Disable JVM pre-init for faster cold-start & lower RAM
if [[ "${KEEP_JRE}" -eq 0 ]]; then
  echo "[5/6] Applying JRE-disabled performance profile ..."
  cp "${ROOT_DIR}/patches/registry/javasettings_Linux_X86_64.xml" \
     "${PROFILE_DIR}/user/config/javasettings_Linux_X86_64.xml"
else
  echo "[5/6] Keeping existing JRE configuration (--keep-jre enabled)."
fi

# 6. Install Fontconfig metric-compatible mapping
if [[ "${SKIP_FONTS}" -eq 0 ]]; then
  echo "[6/6] Installing Fontconfig MS Office font mapping to ${FONTCONFIG_DIR} ..."
  mkdir -p "${FONTCONFIG_DIR}"
  cp "${ROOT_DIR}/patches/fonts/60-librefluent-ms-fonts.conf" \
     "${FONTCONFIG_DIR}/60-librefluent-ms-fonts.conf"
  fc-cache -f >/dev/null 2>&1 || true
else
  echo "[6/6] Skipping Fontconfig rules (--no-fonts enabled)."
fi

cat > "${MARKER_FILE}" <<EOF
version=0.1.0
installed_at=$(date -Iseconds)
odf_default=${ODF_DEFAULT}
classic_ui=${CLASSIC_UI}
fontconfig_dir=${FONTCONFIG_DIR}
skip_fonts=${SKIP_FONTS}
EOF

echo ""
echo "=== LibreFluent Phase 1 Patch Applied Successfully ==="
echo "  Profile:    ${PROFILE_DIR}"
echo "  Backup:     ${BACKUP_DIR}"
echo "  Rollback:   ${ROOT_DIR}/tools/uninstall.sh --profile \"${PROFILE_DIR}\""
