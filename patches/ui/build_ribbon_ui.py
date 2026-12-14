#!/usr/bin/env python3
"""LibreFluent Surgical Ribbon UI Patcher (v1).

Reads the installed LibreOffice base notebookbar.ui files for Writer, Calc,
Impress, and Draw, and applies clean, version-resilient MS-Office-style Ribbon
enhancements:
- Writer:  Clean top strip (hides Extension clutter tab; preserves Word flow)
- Calc:    Renames Layout -> Page Layout, injects a dedicated Formulas tab
           (AutoSum, Function Wizard, Defined Names, Formula Auditing,
           Recalculate, Goal Seek, Solver) right between Page Layout and Data,
           hides Extension clutter tab
- Impress: Renames Layout -> Design, injects a dedicated Animations tab
           (Slide Transitions, Custom Animation, Master Slide) before Slide Show,
           hides Extension clutter tab
- Draw:    Clean top strip (hides Extension clutter tab)
"""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_SOFFICE_CFG = Path("/usr/lib/libreoffice/share/config/soffice.cfg/modules")


def find_notebook(root: ET.Element) -> ET.Element:
    for obj in root.iter("object"):
        if obj.get("class") == "sfxlo-NotebookbarTabControl":
            return obj
    raise RuntimeError("Could not find sfxlo-NotebookbarTabControl in notebookbar.ui")


def set_property(obj: ET.Element, name: str, value: str) -> None:
    for prop in obj.findall("property"):
        if prop.get("name") == name:
            prop.text = value
            return
    prop = ET.SubElement(obj, "property", {"name": name})
    prop.text = value


def rename_tab_label(root: ET.Element, label_id: str, new_label: str) -> bool:
    for obj in root.iter("object"):
        if obj.get("id") == label_id:
            set_property(obj, "label", new_label)
            return True
    return False


def hide_tab(notebook: ET.Element, tab_page_id: str, label_id: str) -> bool:
    changed = False
    for child in notebook.findall("child"):
        obj = child.find("object")
        if obj is None:
            continue
        oid = obj.get("id", "")
        if oid in (tab_page_id, label_id):
            set_property(obj, "visible", "False")
            changed = True
    return changed


def build_toolbox_section(section_id: str, buttons: list[tuple[str, str]]) -> ET.Element:
    """Build a VclOptionalBox -> sfxlo-NotebookbarToolBox containing GtkToolButtons."""
    child_wrap = ET.Element("child")
    opt_box = ET.SubElement(child_wrap, "object", {"class": "VclOptionalBox", "id": section_id})
    set_property(opt_box, "visible", "True")
    set_property(opt_box, "can_focus", "False")
    set_property(opt_box, "valign", "center")
    set_property(opt_box, "vexpand", "True")

    tb_child = ET.SubElement(opt_box, "child")
    tb = ET.SubElement(tb_child, "object", {"class": "sfxlo-NotebookbarToolBox", "id": f"{section_id}-ToolBox"})
    set_property(tb, "visible", "True")
    set_property(tb, "can_focus", "True")
    set_property(tb, "valign", "center")
    set_property(tb, "vexpand", "True")
    set_property(tb, "toolbar_style", "both")
    set_property(tb, "show_arrow", "False")
    set_property(tb, "icon_size", "3")

    for btn_id, uno_cmd in buttons:
        b_child = ET.SubElement(tb, "child")
        btn = ET.SubElement(b_child, "object", {"class": "GtkToolButton", "id": btn_id})
        set_property(btn, "visible", "True")
        set_property(btn, "action_name", uno_cmd)
        packing = ET.SubElement(b_child, "packing")
        set_property(packing, "expand", "False")
        set_property(packing, "homogeneous", "True")

    tb_pack = ET.SubElement(tb_child, "packing")
    set_property(tb_pack, "expand", "False")
    set_property(tb_pack, "fill", "True")
    set_property(tb_pack, "position", "0")

    pack = ET.SubElement(child_wrap, "packing")
    set_property(pack, "expand", "False")
    set_property(pack, "fill", "True")
    return child_wrap


def build_separator(sep_id: str) -> ET.Element:
    child_wrap = ET.Element("child")
    sep = ET.SubElement(child_wrap, "object", {"class": "GtkSeparator", "id": sep_id})
    set_property(sep, "visible", "True")
    set_property(sep, "can_focus", "False")
    set_property(sep, "orientation", "vertical")
    pack = ET.SubElement(child_wrap, "packing")
    set_property(pack, "expand", "False")
    set_property(pack, "fill", "True")
    return child_wrap


def build_ribbon_tab(
    tab_page_id: str,
    merged_box_id: str,
    label_id: str,
    label_text: str,
    sections: list[tuple[str, list[tuple[str, str]]]],
) -> tuple[ET.Element, ET.Element]:
    """Return (page_child, tab_label_child) pair ready to insert into NotebookbarTabControl."""
    page_child = ET.Element("child")
    prio_hbox = ET.SubElement(page_child, "object", {"class": "sfxlo-PriorityHBox", "id": tab_page_id})
    set_property(prio_hbox, "visible", "True")
    set_property(prio_hbox, "can_focus", "False")
    set_property(prio_hbox, "spacing", "6")

    inner_child = ET.SubElement(prio_hbox, "child")
    merged = ET.SubElement(inner_child, "object", {"class": "sfxlo-PriorityMergedHBox", "id": merged_box_id})
    set_property(merged, "visible", "True")
    set_property(merged, "can_focus", "False")
    set_property(merged, "valign", "center")
    set_property(merged, "vexpand", "True")
    set_property(merged, "spacing", "4")

    pos = 0
    for idx, (sec_id, buttons) in enumerate(sections):
        if idx > 0:
            sep = build_separator(f"{merged_box_id}-Sep-{idx}")
            set_property(sep.find("packing"), "position", str(pos))
            merged.append(sep)
            pos += 1
        sec = build_toolbox_section(sec_id, buttons)
        set_property(sec.find("packing"), "position", str(pos))
        merged.append(sec)
        pos += 1

    inner_pack = ET.SubElement(inner_child, "packing")
    set_property(inner_pack, "expand", "True")
    set_property(inner_pack, "fill", "True")
    set_property(inner_pack, "position", "0")

    page_pack = ET.SubElement(page_child, "packing")
    set_property(page_pack, "position", "0")

    tab_child = ET.Element("child", {"type": "tab"})
    lbl = ET.SubElement(tab_child, "object", {"class": "GtkLabel", "id": label_id})
    set_property(lbl, "visible", "True")
    set_property(lbl, "can_focus", "False")
    set_property(lbl, "label", label_text)
    set_property(lbl, "use_underline", "True")

    tab_pack = ET.SubElement(tab_child, "packing")
    set_property(tab_pack, "position", "0")
    set_property(tab_pack, "tab_fill", "False")

    return page_child, tab_child


def reindex_notebook_positions(notebook: ET.Element) -> None:
    """Keep <packing><property name='position'> strictly synchronized across page/tab pairs."""
    page_idx = 0
    tab_idx = 0
    for child in notebook.findall("child"):
        packing = child.find("packing")
        if packing is None:
            packing = ET.SubElement(child, "packing")
        if child.get("type") == "tab":
            set_property(packing, "position", str(tab_idx))
            tab_idx += 1
        else:
            set_property(packing, "position", str(page_idx))
            page_idx += 1


def insert_tab_before(
    notebook: ET.Element,
    before_page_id: str,
    page_child: ET.Element,
    tab_child: ET.Element,
) -> bool:
    children = list(notebook)
    for idx, child in enumerate(children):
        if child.tag == "child" and child.get("type") != "tab":
            obj = child.find("object")
            if obj is not None and obj.get("id") == before_page_id:
                notebook.insert(idx, page_child)
                notebook.insert(idx + 1, tab_child)
                reindex_notebook_positions(notebook)
                return True
    return False


def patch_writer(root: ET.Element) -> list[str]:
    notes = []
    nb = find_notebook(root)
    if hide_tab(nb, "Extension Tab", "ExtensionLabel"):
        notes.append("Hid Extension clutter tab")
    return notes


def patch_calc(root: ET.Element) -> list[str]:
    notes = []
    nb = find_notebook(root)
    if rename_tab_label(root, "LayoutLabel", "~Page Layout"):
        notes.append("Renamed Layout -> Page Layout")

    # Inject Excel-style Formulas tab right before Data tab (idempotent check)
    already_exists = any(o.get("id") == "FormulasLabel" for o in root.iter("object"))
    if not already_exists:
        formulas_sections = [
            (
                "LF-Formulas-Functions",
                [
                    ("LF-Formulas-AutoSum", ".uno:AutoSum"),
                    ("LF-Formulas-Wizard", ".uno:FunctionDialog"),
                ],
            ),
            (
                "LF-Formulas-Names",
                [
                    ("LF-Formulas-DefineName", ".uno:DefineName"),
                    ("LF-Formulas-ManageNames", ".uno:InsertName"),
                    ("LF-Formulas-CreateNames", ".uno:CreateNames"),
                ],
            ),
            (
                "LF-Formulas-Audit",
                [
                    ("LF-Formulas-Precedents", ".uno:ShowPrecedents"),
                    ("LF-Formulas-Dependents", ".uno:ShowDependents"),
                    ("LF-Formulas-ClearArrows", ".uno:ClearArrows"),
                    ("LF-Formulas-ToggleFormula", ".uno:ToggleFormula"),
                ],
            ),
            (
                "LF-Formulas-Calc",
                [
                    ("LF-Formulas-Recalc", ".uno:Calculate"),
                    ("LF-Formulas-RecalcHard", ".uno:CalculateHard"),
                    ("LF-Formulas-GoalSeek", ".uno:GoalSeekDialog"),
                    ("LF-Formulas-Solver", ".uno:SolverDialog"),
                ],
            ),
        ]
        page_el, tab_el = build_ribbon_tab(
            "Formulas Tab",
            "LibreFluentFormulas",
            "FormulasLabel",
            "For~mulas",
            formulas_sections,
        )
        if insert_tab_before(nb, "Data Tab", page_el, tab_el):
            notes.append("Injected Excel-style Formulas tab before Data")

    if hide_tab(nb, "Extension Tab", "ExtensionLabel"):
        notes.append("Hid Extension clutter tab")
    return notes


def patch_impress(root: ET.Element) -> list[str]:
    notes = []
    nb = find_notebook(root)
    if rename_tab_label(root, "LayoutLabel", "~Design"):
        notes.append("Renamed Layout -> Design")

    already_exists = any(o.get("id") == "AnimationsLabel" for o in root.iter("object"))
    if not already_exists:
        anim_sections = [
            (
                "LF-Impress-Transitions",
                [
                    ("LF-Impress-SlideTransition", ".uno:SlideChangeWindow"),
                ],
            ),
            (
                "LF-Impress-Animations",
                [
                    ("LF-Impress-CustomAnim", ".uno:CustomAnimation"),
                ],
            ),
            (
                "LF-Impress-Master",
                [
                    ("LF-Impress-MasterLayouts", ".uno:MasterLayouts"),
                ],
            ),
        ]
        page_el, tab_el = build_ribbon_tab(
            "Animations Tab",
            "LibreFluentAnimations",
            "AnimationsLabel",
            "~Animations",
            anim_sections,
        )
        if insert_tab_before(nb, "Slide Show Tab", page_el, tab_el):
            notes.append("Injected PowerPoint-style Animations tab before Slide Show")

    if hide_tab(nb, "Extension Tab", "ExtensionLabel"):
        notes.append("Hid Extension clutter tab")
    return notes


def patch_draw(root: ET.Element) -> list[str]:
    notes = []
    nb = find_notebook(root)
    if hide_tab(nb, "Extension Tab", "ExtensionLabel"):
        notes.append("Hid Extension clutter tab")
    return notes


PATCHERS = {
    "swriter": patch_writer,
    "scalc": patch_calc,
    "simpress": patch_impress,
    "sdraw": patch_draw,
}


def build_all(source_modules_dir: Path, out_modules_dir: Path) -> None:
    for mod, patch_fn in PATCHERS.items():
        src = source_modules_dir / mod / "ui" / "notebookbar.ui"
        if not src.exists():
            print(f"[WARN] Missing stock UI file: {src} (skipping {mod})", file=sys.stderr)
            continue
        tree = ET.parse(src)
        root = tree.getroot()
        notes = patch_fn(root)

        dest = out_modules_dir / mod / "ui" / "notebookbar.ui"
        dest.parent.mkdir(parents=True, exist_ok=True)
        ET.indent(tree, space="  ")
        tree.write(dest, encoding="UTF-8", xml_declaration=True)

        # Re-parse immediately to guarantee valid XML
        ET.parse(dest)
        print(f"[OK] Built {mod}/ui/notebookbar.ui -> {', '.join(notes)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build LibreFluent custom Ribbon notebookbar.ui files")
    parser.add_argument("--source", type=Path, default=BASE_SOFFICE_CFG, help="Stock LibreOffice modules dir")
    parser.add_argument("--outdir", type=Path, required=True, help="Target soffice.cfg/modules output dir")
    args = parser.parse_args()
    build_all(args.source, args.outdir)


if __name__ == "__main__":
    main()
