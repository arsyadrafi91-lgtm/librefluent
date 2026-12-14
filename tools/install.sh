#!/usr/bin/env bash
set -euo pipefail

# LibreFluent Complete Installer (v1.0.0 — Phases 1-4)
# Safely backs up existing LibreOffice user config and installs:
#   - org.librefluent.core.oxt        (OOXML/Excel A1, 35+ MS shortcuts, Ribbon, Ultra-Light)
#   - org.librefluent.icons.oxt       (Fluent SVG Icon Theme)
#   - org.librefluent.powertools.oxt  (StarBasic UNO Calc/Writer/Impress Power Pack)
#   - Custom MS-Office Ribbon UI      (swriter, scalc + Formulas, simpress + Animations, sdraw)
#   - 6 Modern Office Templates + 3 Right-Click File Manager Starter Files (~/Templates)
#   - Subtle GTK3 Fluent CSS Polish + Fast-Start (--nologo) App Launchers & Control Center
#   - Fontconfig Metric-Compatible MS Font Rules

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

PROFILE_DIR="${HOME}/.config/libreoffice/4"
FONTCONFIG_DIR="${HOME}/.config/fontconfig/conf.d"
GTK3_CSS_DIR="${HOME}/.config/gtk-3.0"
FM_TEMPLATES_DIR="${HOME}/Templates"
APPS_DIR="${HOME}/.local/share/applications"
ICONS_DIR="${HOME}/.local/share/icons/hicolor/scalable/apps"

ODF_DEFAULT=0
CLASSIC_UI=0
SKIP_FONTS=0
INSTALL_FONT_PKGS=0
KEEP_JRE=0
MINIMAL=0

usage() {
  cat <<EOF
Usage: $(basename "$0") [options]

Options:
  --profile <dir>          Target LibreOffice profile dir (default: ~/.config/libreoffice/4)
  --fontconfig <dir>       Target Fontconfig conf.d dir (default: ~/.config/fontconfig/conf.d)
  --gtk3-dir <dir>         Target GTK3 config dir (default: ~/.config/gtk-3.0)
  --fm-templates <dir>     Target File Manager Templates dir (default: ~/Templates)
  --apps-dir <dir>         Target .desktop launchers dir (default: ~/.local/share/applications)
  --icons-dir <dir>        Target app icons dir (default: ~/.local/share/icons/hicolor/scalable/apps)
  --odf-default            Keep .odt/.ods/.odp as default save formats
  --classic-ui             Keep classic toolbar UI (apply compat/shortcuts/performance only)
  --keep-jre               Keep Java/JRE enabled (for LibreOffice Base users)
  --minimal                Install core patch only (skip Fluent icons, Power Tools, templates, launchers)
  --no-fonts               Skip Fontconfig rule installation
  --install-fonts          Install metric-compatible font packages via apt (requires sudo)
  -h, --help               Show this help message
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
    --odf-default)   ODF_DEFAULT=1; shift ;;
    --classic-ui)    CLASSIC_UI=1; shift ;;
    --keep-jre)      KEEP_JRE=1; shift ;;
    --minimal)       MINIMAL=1; shift ;;
    --no-fonts)      SKIP_FONTS=1; shift ;;
    --install-fonts) INSTALL_FONT_PKGS=1; shift ;;
    -h|--help)       usage; exit 0 ;;
    *)               echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

if pgrep -x soffice.bin >/dev/null 2>&1 && [[ "${PROFILE_DIR}" == "${HOME}/.config/libreoffice/4" ]]; then
  echo "[ERROR] LibreOffice sedang berjalan. Tutup semua jendela LibreOffice dulu sebelum menjalankan patch." >&2
  exit 1
fi

mkdir -p "${PROFILE_DIR}/user/config" "${PROFILE_DIR}/user/template"
BACKUP_DIR="${PROFILE_DIR}/.librefluent-backup"
MARKER_FILE="${PROFILE_DIR}/.librefluent-installed"

# Where to write built .oxt archives (falls back to /tmp when installed read-only under /usr/share)
if [[ -w "${ROOT_DIR}" ]]; then
  BUILD_OUT="${ROOT_DIR}/build"
else
  BUILD_OUT="$(mktemp -d -t librefluent-build-XXXXXX)"
  trap 'rm -rf "${BUILD_OUT}"' EXIT
fi
mkdir -p "${BUILD_OUT}"

# 1. One-time pristine backup before first patch
if [[ ! -d "${BACKUP_DIR}" ]]; then
  echo "[1/9] Creating pristine backup in ${BACKUP_DIR} ..."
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
else
  echo "[1/9] Pristine backup already exists at ${BACKUP_DIR} (preserved)."
fi

# 2. Metric-compatible fonts check / optional apt install
if [[ "${INSTALL_FONT_PKGS}" -eq 1 ]]; then
  echo "[2/9] Installing metric-compatible open-source fonts via apt ..."
  mapfile -t FONT_PKGS < <(grep -v '^\s*#' "${ROOT_DIR}/patches/fonts/packages.txt" | awk 'NF')
  sudo apt-get update -qq
  sudo apt-get install -y "${FONT_PKGS[@]}"
else
  echo "[2/9] Checking metric-compatible fonts ..."
  MISSING_FONTS=()
  fc-list : family | grep -qi "Carlito" || MISSING_FONTS+=("fonts-crosextra-carlito")
  fc-list : family | grep -qi "Caladea" || MISSING_FONTS+=("fonts-crosextra-caladea")
  if [[ "${#MISSING_FONTS[@]}" -gt 0 ]]; then
    echo "      [INFO] Optional metric-compatible fonts missing: ${MISSING_FONTS[*]}"
    echo "             Install anytime with: sudo apt install ${MISSING_FONTS[*]}"
  else
    echo "      [OK] Carlito & Caladea metric-compatible fonts detected."
  fi
fi

# 3. Core Registry Patch (.oxt)
echo "[3/9] Installing LibreFluent Core Registry Patch (.oxt) ..."
BUILD_ARGS=(--output "${BUILD_OUT}/librefluent-core.oxt")
[[ "${ODF_DEFAULT}" -eq 1 ]] && BUILD_ARGS+=(--odf-default)
[[ "${CLASSIC_UI}" -eq 1 ]] && BUILD_ARGS+=(--classic-ui)
python3 "${ROOT_DIR}/tools/build_extension.py" "${BUILD_ARGS[@]}"

PROFILE_URI="file://$(realpath -m "${PROFILE_DIR}")"
unopkg remove "-env:UserInstallation=${PROFILE_URI}" org.librefluent.core >/dev/null 2>&1 || true
unopkg add --force "-env:UserInstallation=${PROFILE_URI}" "${BUILD_OUT}/librefluent-core.oxt"

# 4. Fluent SVG Icon Theme & StarBasic Power Tools (.oxt)
if [[ "${MINIMAL}" -eq 0 ]]; then
  echo "[4/9] Installing Fluent SVG Icon Theme & Power Tools Extensions (.oxt) ..."
  if [[ -f "${ROOT_DIR}/build/librefluent-icons.oxt" && ! -w "${ROOT_DIR}" ]]; then
    cp "${ROOT_DIR}/build/librefluent-icons.oxt" "${BUILD_OUT}/librefluent-icons.oxt"
  else
    python3 "${ROOT_DIR}/patches/icons/build_fluent_icons.py" --output "${BUILD_OUT}/librefluent-icons.oxt"
  fi
  if [[ -f "${ROOT_DIR}/build/librefluent-powertools.oxt" && ! -w "${ROOT_DIR}" ]]; then
    cp "${ROOT_DIR}/build/librefluent-powertools.oxt" "${BUILD_OUT}/librefluent-powertools.oxt"
  else
    python3 "${ROOT_DIR}/extensions/librefluent-powertools/build_powertools.py" --output "${BUILD_OUT}/librefluent-powertools.oxt"
  fi
  unopkg remove "-env:UserInstallation=${PROFILE_URI}" org.librefluent.icons >/dev/null 2>&1 || true
  unopkg add --force "-env:UserInstallation=${PROFILE_URI}" "${BUILD_OUT}/librefluent-icons.oxt"
  unopkg remove "-env:UserInstallation=${PROFILE_URI}" org.librefluent.powertools >/dev/null 2>&1 || true
  unopkg add --force "-env:UserInstallation=${PROFILE_URI}" "${BUILD_OUT}/librefluent-powertools.oxt"
else
  echo "[4/9] Skipping Fluent Icons & Power Tools (--minimal enabled)."
fi

# 5. Custom MS-Office Ribbon UI layouts
if [[ "${CLASSIC_UI}" -eq 0 ]]; then
  echo "[5/9] Installing custom MS-Office Ribbon UI layouts (swriter, scalc, simpress, sdraw) ..."
  python3 "${ROOT_DIR}/patches/ui/build_ribbon_ui.py" \
    --outdir "${PROFILE_DIR}/user/config/soffice.cfg/modules"
else
  echo "[5/9] Skipping Ribbon UI customization (--classic-ui enabled)."
fi

# 6. Ultra-Light JRE-disabled startup profile
if [[ "${KEEP_JRE}" -eq 0 ]]; then
  echo "[6/9] Applying JRE-disabled performance profile ..."
  cp "${ROOT_DIR}/patches/registry/javasettings_Linux_X86_64.xml" \
     "${PROFILE_DIR}/user/config/javasettings_Linux_X86_64.xml"
else
  echo "[6/9] Keeping existing JRE configuration (--keep-jre enabled)."
fi

# 7. Fontconfig MS Office font mapping
if [[ "${SKIP_FONTS}" -eq 0 ]]; then
  echo "[7/9] Installing Fontconfig MS Office font mapping to ${FONTCONFIG_DIR} ..."
  mkdir -p "${FONTCONFIG_DIR}"
  cp "${ROOT_DIR}/patches/fonts/60-librefluent-ms-fonts.conf" \
     "${FONTCONFIG_DIR}/60-librefluent-ms-fonts.conf"
  fc-cache -f >/dev/null 2>&1 || true
else
  echo "[7/9] Skipping Fontconfig rules (--no-fonts enabled)."
fi

# 8. Modern Office Templates & Right-Click File Manager Starters (~/Templates)
if [[ "${MINIMAL}" -eq 0 ]]; then
  echo "[8/9] Installing 6 modern Office templates & File Manager right-click starters ..."
  mkdir -p "${PROFILE_DIR}/user/template/LibreFluent" "${FM_TEMPLATES_DIR}"
  if [[ -d "${ROOT_DIR}/patches/templates/built" && "$(ls -A "${ROOT_DIR}/patches/templates/built" 2>/dev/null)" ]]; then
    cp -a "${ROOT_DIR}/patches/templates/built/"* "${PROFILE_DIR}/user/template/LibreFluent/"
    cp -a "${ROOT_DIR}/patches/desktop/filemanager-templates/"* "${FM_TEMPLATES_DIR}/"
  else
    python3 "${ROOT_DIR}/patches/templates/generate_templates.py" \
      --templates-dir "${PROFILE_DIR}/user/template/LibreFluent" \
      --fm-dir "${FM_TEMPLATES_DIR}"
  fi
else
  echo "[8/9] Skipping templates (--minimal enabled)."
fi

# 9. Subtle GTK3 Fluent CSS Polish + Fast-Start (--nologo) Launchers & Control Center
if [[ "${MINIMAL}" -eq 0 ]]; then
  echo "[9/9] Installing GTK3 Fluent CSS polish & fast-start desktop launchers ..."
  mkdir -p "${GTK3_CSS_DIR}"
  cp "${ROOT_DIR}/patches/theme/librefluent-gtk3.css" "${GTK3_CSS_DIR}/librefluent-gtk3.css"
  GTK_MAIN="${GTK3_CSS_DIR}/gtk.css"
  touch "${GTK_MAIN}"
  if ! grep -q "LibreFluent START" "${GTK_MAIN}" 2>/dev/null; then
    cat >> "${GTK_MAIN}" <<'EOF'
/* >>> LibreFluent START */
@import url("librefluent-gtk3.css");
/* <<< LibreFluent END */
EOF
  fi

  CC_EXEC="${ROOT_DIR}/tools/control-center/librefluent_cc.py"
  [[ -x "/usr/bin/librefluent-cc" ]] && CC_EXEC="/usr/bin/librefluent-cc"
  python3 "${ROOT_DIR}/patches/desktop/build_launchers.py" \
    --apps-dir "${APPS_DIR}" \
    --icons-dir "${ICONS_DIR}" \
    --cc-exec "${CC_EXEC}"
else
  echo "[9/9] Skipping GTK3 polish & launchers (--minimal enabled)."
fi

cat > "${MARKER_FILE}" <<EOF
version=1.0.0
installed_at=$(date -Iseconds)
odf_default=${ODF_DEFAULT}
classic_ui=${CLASSIC_UI}
minimal=${MINIMAL}
fontconfig_dir=${FONTCONFIG_DIR}
gtk3_dir=${GTK3_CSS_DIR}
fm_templates_dir=${FM_TEMPLATES_DIR}
apps_dir=${APPS_DIR}
icons_dir=${ICONS_DIR}
EOF

echo ""
echo "=== LibreFluent v1.0.0 Applied Successfully ==="
echo "  Profile:        ${PROFILE_DIR}"
echo "  Control Center: ${ROOT_DIR}/tools/control-center/librefluent_cc.py"
echo "  Backup:         ${BACKUP_DIR}"
echo "  Rollback:       ${ROOT_DIR}/tools/uninstall.sh --profile \"${PROFILE_DIR}\""
