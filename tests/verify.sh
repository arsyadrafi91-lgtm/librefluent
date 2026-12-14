#!/usr/bin/env bash
set -euo pipefail

# LibreFluent Automated Verification Suite
# 1. Validates XML syntax of all .xcu, .xml, .conf files
# 2. Installs patch into an isolated temporary LibreOffice profile
# 3. Verifies unopkg registration & custom Ribbon UI enhancements
# 4. Opens & exports sample .docx, .xlsx, .pptx via patched LibreOffice
# 5. Tests 100% clean rollback via uninstall.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

TMP_DIR="$(mktemp -d -t librefluent-verify-XXXXXX)"
trap 'rm -rf "${TMP_DIR}"' EXIT

TEST_PROFILE="${TMP_DIR}/profile"
TEST_FC_DIR="${TMP_DIR}/fontconfig"
TEST_OUT="${TMP_DIR}/pdf-out"
mkdir -p "${TEST_OUT}"

echo "=== [Step 1] Static XML Validation ==="
python3 - <<PY
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path("${ROOT_DIR}")
files = list((root / "patches" / "registry").glob("*.xcu")) + \
        list((root / "patches" / "registry").glob("*.xml")) + \
        list((root / "patches" / "fonts").glob("*.conf"))
assert files, "No patch files found!"
for f in sorted(files):
    ET.parse(f)
    print(f"  [XML OK] {f.relative_to(root)}")
PY

echo ""
echo "=== [Step 2] Isolated End-to-End Install Test ==="
bash "${ROOT_DIR}/tools/install.sh" \
  --profile "${TEST_PROFILE}" \
  --fontconfig "${TEST_FC_DIR}"

echo ""
echo "=== [Step 3] Verify Extension Registration & Ribbon UI Patches ==="
PROFILE_URI="file://${TEST_PROFILE}"
UNOPKG_OUT="$(unopkg list "-env:UserInstallation=${PROFILE_URI}" 2>&1)"
echo "${UNOPKG_OUT}" | grep -q "org.librefluent.core" || {
  echo "[FAIL] Extension org.librefluent.core not registered!" >&2
  exit 1
}
echo "  [OK] org.librefluent.core registered in unopkg"

python3 - <<PY
import xml.etree.ElementTree as ET
from pathlib import Path

mods_dir = Path("${TEST_PROFILE}/user/config/soffice.cfg/modules")
checks = {
    "swriter": {"present": ["~Home", "Reference~s"], "hidden": ["ExtensionLabel"]},
    "scalc":   {"present": ["~Page Layout", "For~mulas", "~Data"], "hidden": ["ExtensionLabel"]},
    "simpress":{"present": ["~Design", "~Animations", "~Slide Show"], "hidden": ["ExtensionLabel"]},
    "sdraw":   {"present": ["~Home", "~Layout"], "hidden": ["ExtensionLabel"]},
}

for mod, spec in checks.items():
    ui_path = mods_dir / mod / "ui" / "notebookbar.ui"
    assert ui_path.exists(), f"Missing {ui_path}"
    tree = ET.parse(ui_path)
    root = tree.getroot()
    labels = {}
    vis_map = {}
    for obj in root.iter("object"):
        oid = obj.get("id", "")
        for p in obj.findall("property"):
            if p.get("name") == "label":
                labels[oid] = p.text
            elif p.get("name") == "visible":
                vis_map[oid] = p.text
    all_labels = set(labels.values())
    for req in spec["present"]:
        assert req in all_labels, f"{mod}: expected label {req!r} not found in {sorted(all_labels)}"
    for hid in spec["hidden"]:
        assert vis_map.get(hid) == "False", f"{mod}: expected {hid} hidden, got {vis_map.get(hid)!r}"
    print(f"  [OK] {mod}/ui/notebookbar.ui verified")
PY

test -f "${TEST_FC_DIR}/60-librefluent-ms-fonts.conf" && echo "  [OK] Fontconfig mapping installed"
test -f "${TEST_PROFILE}/user/config/javasettings_Linux_X86_64.xml" && echo "  [OK] JRE-disabled performance config installed"

echo ""
echo "=== [Step 4] Live LibreOffice OOXML Render Test (Patched Profile) ==="
python3 "${ROOT_DIR}/tests/generate_samples.py" >/dev/null
for doc in sample_word.docx sample_excel.xlsx sample_powerpoint.pptx; do
  STDERR_LOG="${TMP_DIR}/${doc}.err"
  soffice --headless --norestore "-env:UserInstallation=${PROFILE_URI}" \
    --convert-to pdf --outdir "${TEST_OUT}" \
    "${ROOT_DIR}/tests/sample-docs/${doc}" 2>"${STDERR_LOG}"
  PDF_FILE="${TEST_OUT}/${doc%.*}.pdf"
  test -s "${PDF_FILE}" || { echo "[FAIL] Failed to render ${doc}" >&2; exit 1; }
  if grep -Eqi "error|exception|corrupt|invalid" "${STDERR_LOG}"; then
    echo "[FAIL] LibreOffice reported errors on ${doc}:" >&2
    cat "${STDERR_LOG}" >&2
    exit 1
  fi
  echo "  [OK] ${doc} -> $(basename "${PDF_FILE}") ($(stat -c%s "${PDF_FILE}") bytes, 0 errors)"
done

echo ""
echo "=== [Step 5] Clean Rollback Test ==="
bash "${ROOT_DIR}/tools/uninstall.sh" \
  --profile "${TEST_PROFILE}" \
  --fontconfig "${TEST_FC_DIR}"

if unopkg list "-env:UserInstallation=${PROFILE_URI}" 2>&1 | grep -q "org.librefluent.core"; then
  echo "[FAIL] Extension still present after rollback!" >&2
  exit 1
fi
for mod in swriter scalc simpress sdraw; do
  if [[ -f "${TEST_PROFILE}/user/config/soffice.cfg/modules/${mod}/ui/notebookbar.ui" ]]; then
    echo "[FAIL] Leftover ${mod} notebookbar.ui after rollback!" >&2
    exit 1
  fi
done
if [[ -f "${TEST_FC_DIR}/60-librefluent-ms-fonts.conf" ]]; then
  echo "[FAIL] Leftover Fontconfig file after rollback!" >&2
  exit 1
fi
echo "  [OK] 100% clean rollback verified!"

echo ""
echo "=== ALL VERIFICATION CHECKS PASSED ==="
