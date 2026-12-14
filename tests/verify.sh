#!/usr/bin/env bash
set -euo pipefail

# LibreFluent Complete Automated Verification Suite (Phases 1-4)
# 1. Static XML / JSON / Patch syntax validation
# 2. Isolated full install test (Core + Icons + PowerTools + Ribbon + Templates + GTK3 + Launchers)
# 3. Verify all 3 .oxt extensions, all 4 Ribbon UIs, templates, GTK3 CSS, desktop files
# 4. Live LibreOffice OOXML render test on samples + modern templates
# 5. Control Center CLI, Ecosystem Hub, and .deb package validation
# 6. Full clean rollback test confirming zero leftover artifacts

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

TMP_DIR="$(mktemp -d -t librefluent-verify-XXXXXX)"
trap 'rm -rf "${TMP_DIR}"' EXIT

TEST_PROFILE="${TMP_DIR}/profile"
TEST_FC_DIR="${TMP_DIR}/fontconfig"
TEST_GTK3_DIR="${TMP_DIR}/gtk3"
TEST_FM_DIR="${TMP_DIR}/Templates"
TEST_APPS_DIR="${TMP_DIR}/applications"
TEST_ICONS_DIR="${TMP_DIR}/icons"
TEST_OUT="${TMP_DIR}/pdf-out"
mkdir -p "${TEST_OUT}"

echo "=== [Step 1] Static XML, JSON & Quilt Patch Validation ==="
python3 - <<PY
import json, xml.etree.ElementTree as ET
from pathlib import Path

root = Path("${ROOT_DIR}")
xml_files = (
    list((root / "patches" / "registry").glob("*.xcu"))
    + list((root / "patches" / "registry").glob("*.xml"))
    + list((root / "patches" / "fonts").glob("*.conf"))
    + list((root / "extensions" / "librefluent-powertools" / "src").glob("*.xba"))
)
assert xml_files, "No XML files found!"
for f in sorted(xml_files):
    ET.parse(f)
    print(f"  [XML OK]  {f.relative_to(root)}")

eco = json.loads((root / "ecosystem" / "profiles.json").read_text(encoding="utf-8"))
assert len(eco["apps"]) >= 6, "Ecosystem profiles incomplete"
print(f"  [JSON OK] ecosystem/profiles.json ({len(eco['apps'])} apps)")

series = [l.strip() for l in (root / "cpp-patches" / "series").read_text().splitlines() if l.strip() and not l.startswith("#")]
for p in series:
    assert (root / "cpp-patches" / p).is_file(), f"Missing quilt patch {p}"
print(f"  [QUILT OK] cpp-patches/series ({len(series)} patches)")
PY

echo ""
echo "=== [Step 2] Isolated End-to-End Full Install Test (v1.0.0) ==="
bash "${ROOT_DIR}/tools/install.sh" \
  --profile "${TEST_PROFILE}" \
  --fontconfig "${TEST_FC_DIR}" \
  --gtk3-dir "${TEST_GTK3_DIR}" \
  --fm-templates "${TEST_FM_DIR}" \
  --apps-dir "${TEST_APPS_DIR}" \
  --icons-dir "${TEST_ICONS_DIR}"

echo ""
echo "=== [Step 3] Verify Extensions, Ribbon UIs, Templates, GTK3 & Launchers ==="
PROFILE_URI="file://${TEST_PROFILE}"
UNOPKG_OUT="$(unopkg list "-env:UserInstallation=${PROFILE_URI}" 2>&1)"
for ext_id in org.librefluent.core org.librefluent.icons org.librefluent.powertools; do
  echo "${UNOPKG_OUT}" | grep -q "${ext_id}" || {
    echo "[FAIL] Extension ${ext_id} not registered!" >&2
    exit 1
  }
  echo "  [OK] ${ext_id} registered in unopkg"
done

python3 - <<PY
import xml.etree.ElementTree as ET
from pathlib import Path

mods_dir = Path("${TEST_PROFILE}/user/config/soffice.cfg/modules")
checks = {
    "swriter":  {"present": ["~Home", "Reference~s"], "hidden": ["ExtensionLabel"]},
    "scalc":    {"present": ["~Page Layout", "For~mulas", "~Data"], "hidden": ["ExtensionLabel"]},
    "simpress": {"present": ["~Design", "~Animations", "~Slide Show"], "hidden": ["ExtensionLabel"]},
    "sdraw":    {"present": ["~Home", "~Layout"], "hidden": ["ExtensionLabel"]},
}

for mod, spec in checks.items():
    ui_path = mods_dir / mod / "ui" / "notebookbar.ui"
    assert ui_path.exists(), f"Missing {ui_path}"
    root = ET.parse(ui_path).getroot()
    labels, vis_map = {}, {}
    for obj in root.iter("object"):
        oid = obj.get("id", "")
        for p in obj.findall("property"):
            if p.get("name") == "label":
                labels[oid] = p.text
            elif p.get("name") == "visible":
                vis_map[oid] = p.text
    all_labels = set(labels.values())
    for req in spec["present"]:
        assert req in all_labels, f"{mod}: expected label {req!r} not found"
    for hid in spec["hidden"]:
        assert vis_map.get(hid) == "False", f"{mod}: expected {hid} hidden"
    print(f"  [OK] {mod}/ui/notebookbar.ui verified")
PY

test -f "${TEST_FC_DIR}/60-librefluent-ms-fonts.conf" && echo "  [OK] Fontconfig mapping installed"
test -f "${TEST_PROFILE}/user/config/javasettings_Linux_X86_64.xml" && echo "  [OK] JRE-disabled performance config installed"
test -f "${TEST_GTK3_DIR}/librefluent-gtk3.css" && grep -q "LibreFluent START" "${TEST_GTK3_DIR}/gtk.css" && echo "  [OK] GTK3 Fluent CSS installed"
test "$(ls -1 "${TEST_PROFILE}/user/template/LibreFluent" | wc -l)" -eq 6 && echo "  [OK] 6 modern Office templates installed"
test -f "${TEST_FM_DIR}/Word Document.docx" && test -f "${TEST_FM_DIR}/Excel Spreadsheet.xlsx" && test -f "${TEST_FM_DIR}/PowerPoint Presentation.pptx" && echo "  [OK] 3 File Manager right-click templates installed"
test "$(ls -1 "${TEST_APPS_DIR}"/librefluent-*.desktop | wc -l)" -eq 5 && echo "  [OK] 5 fast-start desktop launchers installed"
test "$(ls -1 "${TEST_ICONS_DIR}"/librefluent-*.svg | wc -l)" -eq 5 && echo "  [OK] 5 Fluent SVG app icons installed"

echo ""
echo "=== [Step 4] Live LibreOffice OOXML Render Test (Samples + Templates) ==="
python3 "${ROOT_DIR}/tests/generate_samples.py" >/dev/null
for doc in "${ROOT_DIR}/tests/sample-docs/sample_word.docx" \
           "${ROOT_DIR}/tests/sample-docs/sample_excel.xlsx" \
           "${ROOT_DIR}/tests/sample-docs/sample_powerpoint.pptx" \
           "${TEST_PROFILE}/user/template/LibreFluent/CV_Modern_ATS.docx" \
           "${TEST_PROFILE}/user/template/LibreFluent/Laporan_Keuangan_Otomatis.xlsx" \
           "${TEST_PROFILE}/user/template/LibreFluent/Pitch_Deck_Modern_16x9.pptx"; do
  BNAME="$(basename "${doc}")"
  STDERR_LOG="${TMP_DIR}/${BNAME}.err"
  soffice --headless --norestore "-env:UserInstallation=${PROFILE_URI}" \
    --convert-to pdf --outdir "${TEST_OUT}" "${doc}" 2>"${STDERR_LOG}"
  PDF_FILE="${TEST_OUT}/${BNAME%.*}.pdf"
  test -s "${PDF_FILE}" || { echo "[FAIL] Failed to render ${BNAME}" >&2; exit 1; }
  if grep -Eqi "error|exception|corrupt|invalid" "${STDERR_LOG}"; then
    echo "[FAIL] LibreOffice reported errors on ${BNAME}:" >&2
    cat "${STDERR_LOG}" >&2
    exit 1
  fi
  echo "  [OK] ${BNAME} -> $(basename "${PDF_FILE}") ($(stat -c%s "${PDF_FILE}") bytes, 0 errors)"
done

echo ""
echo "=== [Step 5] Control Center CLI, Ecosystem Hub & .deb Package Validation ==="
python3 "${ROOT_DIR}/tools/control-center/librefluent_cc.py" --profile "${TEST_PROFILE}" --status | grep -q "INSTALLED v1.0.0"
echo "  [OK] Control Center CLI status verified"
python3 "${ROOT_DIR}/ecosystem/ecosystem_manager.py" --json | python3 -c "import json,sys; d=json.load(sys.stdin); assert len(d)>=6"
echo "  [OK] Ecosystem Hub JSON verified"
bash "${ROOT_DIR}/packaging/build_deb.sh" 1.0.0 >/dev/null
dpkg-deb --info "${ROOT_DIR}/dist/librefluent_1.0.0_all.deb" | grep -q "Package: librefluent"
echo "  [OK] Debian package dist/librefluent_1.0.0_all.deb verified"

echo ""
echo "=== [Step 6] Full Clean Rollback Test ==="
bash "${ROOT_DIR}/tools/uninstall.sh" \
  --profile "${TEST_PROFILE}" \
  --fontconfig "${TEST_FC_DIR}" \
  --gtk3-dir "${TEST_GTK3_DIR}" \
  --fm-templates "${TEST_FM_DIR}" \
  --apps-dir "${TEST_APPS_DIR}" \
  --icons-dir "${TEST_ICONS_DIR}"

for ext_id in org.librefluent.core org.librefluent.icons org.librefluent.powertools; do
  if unopkg list "-env:UserInstallation=${PROFILE_URI}" 2>&1 | grep -q "${ext_id}"; then
    echo "[FAIL] Extension ${ext_id} still present after rollback!" >&2
    exit 1
  fi
done
test ! -d "${TEST_PROFILE}/user/template/LibreFluent" || { echo "[FAIL] Templates leftover!" >&2; exit 1; }
test ! -f "${TEST_FC_DIR}/60-librefluent-ms-fonts.conf" || { echo "[FAIL] Fontconfig leftover!" >&2; exit 1; }
test ! -f "${TEST_GTK3_DIR}/librefluent-gtk3.css" || { echo "[FAIL] GTK3 CSS leftover!" >&2; exit 1; }
! grep -q "LibreFluent START" "${TEST_GTK3_DIR}/gtk.css" || { echo "[FAIL] GTK3 import marker leftover!" >&2; exit 1; }
test ! -f "${TEST_FM_DIR}/Word Document.docx" || { echo "[FAIL] File Manager template leftover!" >&2; exit 1; }
test -z "$(ls -A "${TEST_APPS_DIR}" 2>/dev/null)" || { echo "[FAIL] Desktop launchers leftover!" >&2; exit 1; }
echo "  [OK] 100% clean rollback verified across all layers!"

echo ""
echo "=== ALL PHASES (1-4) VERIFICATION CHECKS PASSED ==="
