#!/usr/bin/env bash
set -euo pipefail

# Build a standards-compliant Debian/Ubuntu/Linux Mint .deb package for LibreFluent.
# Output: dist/librefluent_<version>_all.deb

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
VERSION="${1:-1.0.0}"

PKG_NAME="librefluent"
DIST_DIR="${ROOT_DIR}/dist"
STAGE_DIR="$(mktemp -d -t librefluent-deb-XXXXXX)"
trap 'rm -rf "${STAGE_DIR}"' EXIT

# Ensure all build assets (.oxt, icons, templates) are freshly generated
python3 "${ROOT_DIR}/tools/build_extension.py" --output "${ROOT_DIR}/build/librefluent-core.oxt"
python3 "${ROOT_DIR}/patches/icons/build_fluent_icons.py" --output "${ROOT_DIR}/build/librefluent-icons.oxt"
python3 "${ROOT_DIR}/extensions/librefluent-powertools/build_powertools.py" --output "${ROOT_DIR}/build/librefluent-powertools.oxt"
python3 "${ROOT_DIR}/patches/templates/generate_templates.py"

PKG_ROOT="${STAGE_DIR}/${PKG_NAME}_${VERSION}_all"
mkdir -p \
  "${PKG_ROOT}/DEBIAN" \
  "${PKG_ROOT}/usr/bin" \
  "${PKG_ROOT}/usr/share/librefluent" \
  "${PKG_ROOT}/usr/share/applications" \
  "${PKG_ROOT}/usr/share/icons/hicolor/scalable/apps" \
  "${PKG_ROOT}/etc/fonts/conf.d"

# Copy LibreFluent runtime payload to /usr/share/librefluent
cp -a "${ROOT_DIR}/patches"    "${PKG_ROOT}/usr/share/librefluent/"
cp -a "${ROOT_DIR}/extensions" "${PKG_ROOT}/usr/share/librefluent/"
cp -a "${ROOT_DIR}/ecosystem"  "${PKG_ROOT}/usr/share/librefluent/"
cp -a "${ROOT_DIR}/tools"      "${PKG_ROOT}/usr/share/librefluent/"
mkdir -p "${PKG_ROOT}/usr/share/librefluent/build" "${PKG_ROOT}/usr/share/librefluent/tests"
cp -a "${ROOT_DIR}/build/"*.oxt "${PKG_ROOT}/usr/share/librefluent/build/"
cp -a "${ROOT_DIR}/tests/generate_samples.py" "${PKG_ROOT}/usr/share/librefluent/tests/"
cp -a "${ROOT_DIR}/tests/sample-docs" "${PKG_ROOT}/usr/share/librefluent/tests/"
cp -a "${ROOT_DIR}/LICENSE" "${ROOT_DIR}/README.md" "${PKG_ROOT}/usr/share/librefluent/"

# System-wide Fontconfig MS Office metric-compatible font rules
cp "${ROOT_DIR}/patches/fonts/60-librefluent-ms-fonts.conf" \
   "${PKG_ROOT}/etc/fonts/conf.d/60-librefluent-ms-fonts.conf"

# System-wide Fluent app icons and fast-start .desktop entries
python3 "${ROOT_DIR}/patches/desktop/build_launchers.py" \
  --apps-dir "${PKG_ROOT}/usr/share/applications" \
  --icons-dir "${PKG_ROOT}/usr/share/icons/hicolor/scalable/apps" \
  --cc-exec "/usr/bin/librefluent-cc"

# CLI wrapper /usr/bin/librefluent
cat > "${PKG_ROOT}/usr/bin/librefluent" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
BASE="/usr/share/librefluent"
case "${1:-help}" in
  install)    shift; exec bash "${BASE}/tools/install.sh" "$@" ;;
  uninstall)  shift; exec bash "${BASE}/tools/uninstall.sh" "$@" ;;
  status)     shift; exec python3 "${BASE}/tools/control-center/librefluent_cc.py" --status "$@" ;;
  benchmark)  shift; exec python3 "${BASE}/tools/benchmark.py" "$@" ;;
  ecosystem)  shift; exec python3 "${BASE}/ecosystem/ecosystem_manager.py" "$@" ;;
  gui|cc)     shift; exec python3 "${BASE}/tools/control-center/librefluent_cc.py" "$@" ;;
  *)
    echo "LibreFluent CLI — MS-Office Experience & Ultra-Light Patch for LibreOffice"
    echo "Usage: librefluent <install|uninstall|status|benchmark|ecosystem|gui> [options]"
    ;;
esac
EOF
chmod 0755 "${PKG_ROOT}/usr/bin/librefluent"

# GUI Control Center wrapper /usr/bin/librefluent-cc
cat > "${PKG_ROOT}/usr/bin/librefluent-cc" <<'EOF'
#!/usr/bin/env bash
exec python3 /usr/share/librefluent/tools/control-center/librefluent_cc.py "$@"
EOF
chmod 0755 "${PKG_ROOT}/usr/bin/librefluent-cc"

# DEBIAN/control
INSTALLED_KB="$(du -sk "${PKG_ROOT}/usr" "${PKG_ROOT}/etc" | awk '{s+=$1} END {print s}')"
cat > "${PKG_ROOT}/DEBIAN/control" <<EOF
Package: ${PKG_NAME}
Version: ${VERSION}
Section: editors
Priority: optional
Architecture: all
Installed-Size: ${INSTALLED_KB}
Depends: libreoffice-core (>= 4:7.6), python3 (>= 3.10), python3-gi, gir1.2-gtk-3.0, fontconfig
Recommends: fonts-crosextra-carlito, fonts-crosextra-caladea, fonts-liberation, fonts-opensymbol
Maintainer: LibreFluent Contributors <dev@librefluent.local>
Description: MS-Office experience, compatibility, and ultra-light patch suite for LibreOffice
 LibreFluent transforms LibreOffice on Linux into a familiar, lightweight,
 100% open-source office ecosystem with:
  - Customized MS-Office-style Tabbed Ribbon UI (including Excel Formulas
    and PowerPoint Animations tabs)
  - Fluent SVG icon theme and subtle GTK3 styling
  - 35+ Microsoft Office keyboard shortcuts across Writer, Calc, and Impress
  - Metric-compatible Fontconfig rules and OOXML/Excel A1 defaults
  - StarBasic UNO Power Tools extension and modern templates
  - Native GTK3 Control Center and Windows-to-Linux Ecosystem Hub
EOF

cat > "${PKG_ROOT}/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
command -v fc-cache >/dev/null 2>&1 && fc-cache -f >/dev/null 2>&1 || true
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database /usr/share/applications >/dev/null 2>&1 || true
echo ""
echo "LibreFluent terpasang! Untuk mengaktifkan patch pada profil pengguna Anda, jalankan:"
echo "  librefluent install"
echo "Atau buka 'LibreFluent Control Center' dari menu aplikasi."
echo ""
exit 0
EOF
chmod 0755 "${PKG_ROOT}/DEBIAN/postinst"

cat > "${PKG_ROOT}/DEBIAN/postrm" <<'EOF'
#!/bin/sh
set -e
command -v fc-cache >/dev/null 2>&1 && fc-cache -f >/dev/null 2>&1 || true
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database /usr/share/applications >/dev/null 2>&1 || true
exit 0
EOF
chmod 0755 "${PKG_ROOT}/DEBIAN"
chmod 0644 "${PKG_ROOT}/DEBIAN/control"
chmod 0755 "${PKG_ROOT}/DEBIAN/postinst"
chmod 0755 "${PKG_ROOT}/DEBIAN/postrm"

mkdir -p "${DIST_DIR}"
OUT_DEB="${DIST_DIR}/${PKG_NAME}_${VERSION}_all.deb"
dpkg-deb --build --root-owner-group "${PKG_ROOT}" "${OUT_DEB}"

echo "[OK] Built Debian package: ${OUT_DEB}"
dpkg-deb --info "${OUT_DEB}" | head -n 22
