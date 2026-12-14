#!/usr/bin/env python3
"""LibreFluent Control Center (Native GTK3 GUI + Fast CLI).

Provides one-click management of:
- UI Mode: MS Office Ribbon <-> LibreOffice Classic
- Default Save Format: OOXML (.docx/.xlsx/.pptx) <-> ODF (.odt/.ods/.odp)
- Performance Profile: Ultra-Light (No JRE) <-> Standard (JRE enabled)
- Visual & Productivity Pack: Fluent SVG Icons, GTK3 Polish, Power Tools, Templates
- Live Font Fidelity Audit & Performance Benchmark
- Windows -> Linux Open-Source Ecosystem Hub
- 100% Clean Rollback
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import threading
from pathlib import Path

# Resolve project root whether running from source repo or /usr/share/librefluent
THIS_FILE = Path(__file__).resolve()
if (THIS_FILE.parent.parent / "install.sh").exists():
    ROOT_DIR = THIS_FILE.parent.parent.parent
elif Path("/usr/share/librefluent/tools/install.sh").exists():
    ROOT_DIR = Path("/usr/share/librefluent")
else:
    ROOT_DIR = THIS_FILE.parent.parent.parent

sys.path.insert(0, str(ROOT_DIR / "tools"))
sys.path.insert(0, str(ROOT_DIR / "ecosystem"))

import benchmark  # noqa: E402
import ecosystem_manager  # noqa: E402

SHORTCUTS_DATA = [
    ("Global", "Ctrl + K", "Insert Hyperlink"),
    ("Global", "Ctrl + Shift + V", "Paste Unformatted Text"),
    ("Global", "Ctrl + Alt + V", "Paste Special Dialog"),
    ("Writer (Word)", "Ctrl + D", "Font Formatting Dialog"),
    ("Writer (Word)", "Ctrl + M / Ctrl + Shift + M", "Increase / Decrease Indent"),
    ("Writer (Word)", "Ctrl + Space", "Clear Direct Formatting"),
    ("Writer (Word)", "Ctrl + Shift + C", "Format Painter (Clone Formatting)"),
    ("Writer (Word)", "Ctrl + Shift + L", "Bulleted List"),
    ("Writer (Word)", "Ctrl + ] / Ctrl + [", "Grow / Shrink Font Size"),
    ("Writer (Word)", "Ctrl + 1 / 2 / 5", "Line Spacing 1.0 / 2.0 / 1.5"),
    ("Writer (Word)", "Ctrl + Alt + 1 / 2 / 3", "Heading 1 / 2 / 3"),
    ("Writer (Word)", "Ctrl + = / Ctrl + Shift + =", "Subscript / Superscript"),
    ("Writer (Word)", "Ctrl + Shift + E", "Toggle Track Changes"),
    ("Writer (Word)", "Ctrl + Alt + M", "Insert Comment"),
    ("Writer (Word)", "F4", "Repeat Last Action"),
    ("Writer (Word)", "Ctrl + G", "Go To Page"),
    ("Calc (Excel)", "Alt + =", "AutoSum"),
    ("Calc (Excel)", "Ctrl + D / Ctrl + R", "Fill Down / Fill Right"),
    ("Calc (Excel)", "Ctrl + 5", "Strikethrough"),
    ("Calc (Excel)", "Ctrl + Shift + L", "Toggle AutoFilter"),
    ("Calc (Excel)", "Ctrl + 9 / Ctrl + Shift + 9", "Hide / Unhide Rows"),
    ("Calc (Excel)", "Ctrl + 0 / Ctrl + Shift + 0", "Hide / Unhide Columns"),
    ("Calc (Excel)", "Shift + F11", "Insert New Worksheet"),
    ("Calc (Excel)", "F4", "Toggle Absolute Cell Reference ($A$1)"),
    ("Impress (PPT)", "Ctrl + D", "Duplicate Slide"),
    ("Impress (PPT)", "Ctrl + M", "Insert New Slide"),
    ("Impress (PPT)", "Ctrl + G / Ctrl + Shift + G", "Group / Ungroup Objects"),
    ("Impress (PPT)", "F5 / Shift + F5", "Start Slideshow / From Current Slide"),
]


def read_status(profile_dir: Path) -> dict:
    marker = profile_dir / ".librefluent-installed"
    info = {
        "libreoffice_version": "Not installed",
        "installed": marker.exists(),
        "version": "-",
        "ui_mode": "ribbon",
        "format": "ooxml",
        "jre_disabled": (profile_dir / "user/config/javasettings_Linux_X86_64.xml").exists(),
        "extensions": [],
    }
    try:
        info["libreoffice_version"] = subprocess.check_output(["libreoffice", "--version"], text=True).strip()
    except Exception:
        pass

    if marker.exists():
        for line in marker.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                if k == "version":
                    info["version"] = v
                elif k == "classic_ui":
                    info["ui_mode"] = "classic" if v == "1" else "ribbon"
                elif k == "odf_default":
                    info["format"] = "odf" if v == "1" else "ooxml"

    uri = f"file://{profile_dir.resolve()}"
    proc = subprocess.run(["unopkg", "list", f"-env:UserInstallation={uri}"], capture_output=True, text=True, check=False)
    for ext_id in ("org.librefluent.core", "org.librefluent.icons", "org.librefluent.powertools"):
        if ext_id in proc.stdout:
            info["extensions"].append(ext_id)

    fonts = benchmark.audit_fonts()
    info["fonts"] = fonts
    info["fonts_ok"] = sum(1 for v in fonts.values() if v["metric_compatible"])
    info["fonts_total"] = len(fonts)
    return info


def run_cli(args: argparse.Namespace) -> int:
    profile = args.profile
    if args.status:
        st = read_status(profile)
        print(f"LibreOffice     : {st['libreoffice_version']}")
        print(f"LibreFluent     : {'INSTALLED v' + st['version'] if st['installed'] else 'NOT INSTALLED'}")
        print(f"UI Mode         : {st['ui_mode']}")
        print(f"Default Format  : {st['format']}")
        print(f"Ultra-Light JRE : {'Disabled (Fast)' if st['jre_disabled'] else 'Enabled (Standard)'}")
        print(f"Extensions      : {', '.join(st['extensions']) or 'None'}")
        print(f"Font Fidelity   : {st['fonts_ok']}/{st['fonts_total']} metric-compatible")
        return 0

    if args.apply:
        cmd = ["bash", str(ROOT_DIR / "tools" / "install.sh"), "--profile", str(profile)]
        if args.mode == "classic":
            cmd.append("--classic-ui")
        if args.format == "odf":
            cmd.append("--odf-default")
        if args.keep_jre:
            cmd.append("--keep-jre")
        return subprocess.call(cmd)

    if args.rollback:
        return subprocess.call(["bash", str(ROOT_DIR / "tools" / "uninstall.sh"), "--profile", str(profile)])

    if args.ecosystem:
        subprocess.call([sys.executable, str(ROOT_DIR / "ecosystem" / "ecosystem_manager.py")])
        return 0

    return 0


def launch_gui(profile_dir: Path) -> int:
    import gi

    gi.require_version("Gtk", "3.0")
    from gi.repository import GLib, Gtk  # noqa: E402

    class ControlCenterWindow(Gtk.Window):
        def __init__(self) -> None:
            super().__init__(title="LibreFluent Control Center")
            self.set_default_size(820, 560)
            self.set_border_width(12)
            self.profile_dir = profile_dir

            outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            self.add(outer)

            # Header banner
            header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            title_lbl = Gtk.Label()
            title_lbl.set_markup(
                "<span size='x-large' weight='bold' foreground='#185ABD'>LibreFluent Control Center</span>\n"
                "<span size='small' foreground='#605E5C'>MS-Office Experience • 100% Open Source • Ultra-Light for Linux</span>"
            )
            title_lbl.set_xalign(0)
            header.pack_start(title_lbl, True, True, 0)

            launch_box = Gtk.Box(spacing=6)
            for label, flag in (("Writer", "--writer"), ("Calc", "--calc"), ("Impress", "--impress")):
                btn = Gtk.Button(label=label)
                btn.connect("clicked", self._on_launch_lo, flag)
                launch_box.pack_start(btn, False, False, 0)
            header.pack_end(launch_box, False, False, 0)
            outer.pack_start(header, False, False, 0)

            notebook = Gtk.Notebook()
            outer.pack_start(notebook, True, True, 0)

            notebook.append_page(self._build_dashboard_tab(), Gtk.Label(label="Mode & Patch"))
            notebook.append_page(self._build_fonts_bench_tab(), Gtk.Label(label="Font & Benchmark"))
            notebook.append_page(self._build_ecosystem_tab(), Gtk.Label(label="Ecosystem Hub"))
            notebook.append_page(self._build_shortcuts_tab(), Gtk.Label(label="MS Office Shortcuts"))

            self.status_bar = Gtk.Label(label="Siap.")
            self.status_bar.set_xalign(0)
            outer.pack_end(self.status_bar, False, False, 0)

            self._refresh_status()

        def _on_launch_lo(self, _btn, flag: str) -> None:
            subprocess.Popen(["libreoffice", "--nologo", flag])

        def _build_dashboard_tab(self):
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            box.set_border_width(12)

            self.summary_label = Gtk.Label()
            self.summary_label.set_xalign(0)
            self.summary_label.set_line_wrap(True)
            box.pack_start(self.summary_label, False, False, 0)

            grid = Gtk.Grid(column_spacing=18, row_spacing=10)
            box.pack_start(grid, False, False, 4)

            self.rb_ribbon = Gtk.RadioButton.new_with_label_from_widget(None, "MS Office Tabbed Ribbon (Direkomendasikan)")
            self.rb_classic = Gtk.RadioButton.new_with_label_from_widget(self.rb_ribbon, "LibreOffice Classic Toolbar")
            grid.attach(Gtk.Label(label="Antarmuka UI:", xalign=0), 0, 0, 1, 1)
            ui_box = Gtk.Box(spacing=12)
            ui_box.pack_start(self.rb_ribbon, False, False, 0)
            ui_box.pack_start(self.rb_classic, False, False, 0)
            grid.attach(ui_box, 1, 0, 1, 1)

            self.rb_ooxml = Gtk.RadioButton.new_with_label_from_widget(None, ".docx / .xlsx / .pptx (MS Office)")
            self.rb_odf = Gtk.RadioButton.new_with_label_from_widget(self.rb_ooxml, ".odt / .ods / .odp (ODF Standar)")
            grid.attach(Gtk.Label(label="Default Format Simpan:", xalign=0), 0, 1, 1, 1)
            fmt_box = Gtk.Box(spacing=12)
            fmt_box.pack_start(self.rb_ooxml, False, False, 0)
            fmt_box.pack_start(self.rb_odf, False, False, 0)
            grid.attach(fmt_box, 1, 1, 1, 1)

            self.chk_ultralight = Gtk.CheckButton(label="Mode Ultra-Ringan (Nonaktifkan pre-init Java/JRE)")
            self.chk_ultralight.set_active(True)
            grid.attach(Gtk.Label(label="Performa:", xalign=0), 0, 2, 1, 1)
            grid.attach(self.chk_ultralight, 1, 2, 1, 1)

            self.chk_extras = Gtk.CheckButton(label="Sertakan Fluent SVG Icons, Power Tools, Template Modern & Klik-Kanan Nemo")
            self.chk_extras.set_active(True)
            grid.attach(Gtk.Label(label="Paket Lengkap:", xalign=0), 0, 3, 1, 1)
            grid.attach(self.chk_extras, 1, 3, 1, 1)

            btn_row = Gtk.Box(spacing=10)
            self.btn_apply = Gtk.Button(label="Terapkan / Perbarui Patch")
            self.btn_apply.get_style_context().add_class("suggested-action")
            self.btn_apply.connect("clicked", self._on_apply)

            self.btn_rollback = Gtk.Button(label="Rollback 100% ke Bawaan")
            self.btn_rollback.get_style_context().add_class("destructive-action")
            self.btn_rollback.connect("clicked", self._on_rollback)

            btn_row.pack_start(self.btn_apply, False, False, 0)
            btn_row.pack_start(self.btn_rollback, False, False, 0)
            box.pack_start(btn_row, False, False, 6)

            self.log_view = Gtk.TextView()
            self.log_view.set_editable(False)
            self.log_view.set_monospace(True)
            sc = Gtk.ScrolledWindow()
            sc.add(self.log_view)
            box.pack_start(sc, True, True, 0)
            return box

        def _build_fonts_bench_tab(self):
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            box.set_border_width(12)

            top = Gtk.Box(spacing=10)
            self.font_score_lbl = Gtk.Label(xalign=0)
            top.pack_start(self.font_score_lbl, True, True, 0)
            btn_bench = Gtk.Button(label="Jalankan Benchmark Performa")
            btn_bench.connect("clicked", self._on_run_benchmark)
            top.pack_end(btn_bench, False, False, 0)
            box.pack_start(top, False, False, 0)

            tip = Gtk.Label(xalign=0)
            tip.set_markup(
                "<span size='small'>Untuk 8/8 kompatibilitas font metrik Calibri &amp; Cambria, jalankan di terminal: "
                "<tt>sudo apt install fonts-crosextra-carlito fonts-crosextra-caladea &amp;&amp; fc-cache -f</tt></span>"
            )
            tip.set_selectable(True)
            box.pack_start(tip, False, False, 0)

            self.font_store = Gtk.ListStore(str, str, str)
            tv = Gtk.TreeView(model=self.font_store)
            for idx, title in enumerate(("Font MS Office", "Resolusi di Linux", "Status Metrik")):
                col = Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=idx)
                col.set_expand(True)
                tv.append_column(col)
            sc = Gtk.ScrolledWindow()
            sc.set_min_content_height(190)
            sc.add(tv)
            box.pack_start(sc, False, True, 0)

            self.bench_view = Gtk.TextView()
            self.bench_view.set_editable(False)
            self.bench_view.set_monospace(True)
            self.bench_view.get_buffer().set_text("Klik 'Jalankan Benchmark Performa' untuk mengukur startup & RAM LibreOffice saat ini.")
            sc2 = Gtk.ScrolledWindow()
            sc2.add(self.bench_view)
            box.pack_start(sc2, True, True, 0)
            return box

        def _build_ecosystem_tab(self):
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            box.set_border_width(12)
            intro = Gtk.Label(
                label="Peta pengganti ekosistem Windows/Microsoft ke aplikasi Open Source ringan di Linux:",
                xalign=0,
            )
            box.pack_start(intro, False, False, 0)

            store = Gtk.ListStore(str, str, str, str)
            for r in ecosystem_manager.collect_status():
                st = f"✓ {r['status_detail']}" if r["installed"] else r["status_detail"]
                store.append([r["ms_equivalent"], r["linux_app"], st, r["install_cmd"]])

            tv = Gtk.TreeView(model=store)
            for idx, title in enumerate(("Ekosistem Windows / MS", "Alternatif Linux Open Source", "Status", "Perintah Install")):
                col = Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=idx)
                col.set_resizable(True)
                col.set_expand(idx in (0, 1))
                tv.append_column(col)
            sc = Gtk.ScrolledWindow()
            sc.add(tv)
            box.pack_start(sc, True, True, 0)
            return box

        def _build_shortcuts_tab(self):
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            box.set_border_width(12)
            store = Gtk.ListStore(str, str, str)
            for row in SHORTCUTS_DATA:
                store.append(list(row))
            tv = Gtk.TreeView(model=store)
            for idx, title in enumerate(("Aplikasi", "Shortcut", "Fungsi (Gaya Microsoft Office)")):
                col = Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=idx)
                col.set_expand(idx == 2)
                tv.append_column(col)
            sc = Gtk.ScrolledWindow()
            sc.add(tv)
            box.pack_start(sc, True, True, 0)
            return box

        def _refresh_status(self) -> None:
            st = read_status(self.profile_dir)
            badge = f"<b>TERPASANG (v{st['version']})</b>" if st["installed"] else "<b>BELUM TERPASANG</b>"
            exts = ", ".join(st["extensions"]) if st["extensions"] else "Belum ada"
            self.summary_label.set_markup(
                f"<b>Status Patch:</b> {badge}   |   <b>LibreOffice:</b> {st['libreoffice_version']}\n"
                f"<b>Ekstensi Aktif:</b> {exts}   |   <b>Font Metrik:</b> {st['fonts_ok']}/{st['fonts_total']}"
            )
            self.rb_ribbon.set_active(st["ui_mode"] == "ribbon")
            self.rb_classic.set_active(st["ui_mode"] == "classic")
            self.rb_ooxml.set_active(st["format"] == "ooxml")
            self.rb_odf.set_active(st["format"] == "odf")
            self.chk_ultralight.set_active(st["jre_disabled"])

            self.font_score_lbl.set_markup(f"<b>Skor Kompatibilitas Font Metrik:</b> {st['fonts_ok']}/{st['fonts_total']}")
            self.font_store.clear()
            for font, info in st["fonts"].items():
                self.font_store.append([font, info["resolved_family"], "OK (1:1 Metrik)" if info["metric_compatible"] else "Fallback"])

        def _run_bg(self, cmd: list[str], done_msg: str) -> None:
            self.btn_apply.set_sensitive(False)
            self.btn_rollback.set_sensitive(False)
            self.status_bar.set_text("Menjalankan proses...")
            buf = self.log_view.get_buffer()
            buf.set_text(f"$ {' '.join(cmd)}\n\n")

            def worker() -> None:
                proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
                out = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")

                def finish() -> bool:
                    buf.insert(buf.get_end_iter(), out)
                    self.btn_apply.set_sensitive(True)
                    self.btn_rollback.set_sensitive(True)
                    self.status_bar.set_text(done_msg if proc.returncode == 0 else f"Gagal (rc={proc.returncode})")
                    self._refresh_status()
                    return False

                GLib.idle_add(finish)

            threading.Thread(target=worker, daemon=True).start()

        def _on_apply(self, _btn) -> None:
            cmd = ["bash", str(ROOT_DIR / "tools" / "install.sh"), "--profile", str(self.profile_dir)]
            if self.rb_classic.get_active():
                cmd.append("--classic-ui")
            if self.rb_odf.get_active():
                cmd.append("--odf-default")
            if not self.chk_ultralight.get_active():
                cmd.append("--keep-jre")
            if not self.chk_extras.get_active():
                cmd.append("--minimal")
            self._run_bg(cmd, "Patch LibreFluent berhasil diterapkan! Buka ulang LibreOffice untuk melihat perubahan.")

        def _on_rollback(self, _btn) -> None:
            cmd = ["bash", str(ROOT_DIR / "tools" / "uninstall.sh"), "--profile", str(self.profile_dir)]
            self._run_bg(cmd, "Rollback selesai — LibreOffice dikembalikan ke kondisi bawaan.")

        def _on_run_benchmark(self, _btn) -> None:
            self.status_bar.set_text("Menjalankan benchmark (sekitar 10-15 detik)...")
            buf = self.bench_view.get_buffer()
            buf.set_text("Mengukur startup & konsumsi RAM Writer/Calc/Impress...\n")

            def worker() -> None:
                proc = subprocess.run(
                    [sys.executable, str(ROOT_DIR / "tools" / "benchmark.py"), "--profile", str(self.profile_dir), "--runs", "2"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                txt = (proc.stdout or "") + (proc.stderr or "")

                def finish() -> bool:
                    buf.set_text(txt)
                    self.status_bar.set_text("Benchmark selesai.")
                    return False

                GLib.idle_add(finish)

            threading.Thread(target=worker, daemon=True).start()

    win = ControlCenterWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="LibreFluent Control Center (GUI & CLI)")
    parser.add_argument("--profile", type=Path, default=Path.home() / ".config/libreoffice/4")
    parser.add_argument("--status", action="store_true", help="Show live patch & font status (CLI)")
    parser.add_argument("--apply", action="store_true", help="Apply patch via CLI")
    parser.add_argument("--rollback", action="store_true", help="Rollback patch via CLI")
    parser.add_argument("--ecosystem", action="store_true", help="Show Windows->Linux Ecosystem Hub (CLI)")
    parser.add_argument("--mode", choices=["ribbon", "classic"], default="ribbon")
    parser.add_argument("--format", choices=["ooxml", "odf"], default="ooxml")
    parser.add_argument("--keep-jre", action="store_true")
    args = parser.parse_args()

    if any((args.status, args.apply, args.rollback, args.ecosystem)):
        return run_cli(args)

    if not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        args.status = True
        return run_cli(args)

    return launch_gui(args.profile)


if __name__ == "__main__":
    raise SystemExit(main())
