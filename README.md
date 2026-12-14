# LibreFluent — Patch LibreOffice Bergaya Microsoft Office (Open Source & Super Ringan)

**LibreFluent** adalah rangkaian patch modular 100% open source (`MPL-2.0`) untuk **LibreOffice** di Linux agar tampilan Ribbon, shortcut keyboard, kompatibilitas dokumen (`.docx`, `.xlsx`, `.pptx`), pemetaan font, dan performanya terasa familier bagi pengguna Windows/Microsoft Office—namun tetap ringan, bersih, dan aman di-rollback kapan saja.

---

## Fitur Phase 1 (Sudah Tersedia)

1. **MS-Office Style Ribbon UI v1** (`patches/ui/build_ribbon_ui.py` + `ToolbarMode-Ribbon.xcu`)
   - Mengaktifkan mode **Tabbed Ribbon** secara otomatis di Writer, Calc, Impress, dan Draw, sekaligus menyembunyikan toolbar klasik ganda.
   - **Writer:** `File | Home | Insert | Layout | References | Review | View | Tools`
   - **Calc:** Mengubah `Layout` → **`Page Layout`** dan menambahkan tab khusus **`Formulas`** (AutoSum, Function Wizard, Define/Manage Names, Trace Precedents/Dependents, Show Formulas, Recalculate, Goal Seek, Solver) tepat sebelum `Data`.
   - **Impress:** Mengubah `Layout` → **`Design`** dan menambahkan tab **`Animations`** (Slide Transition, Custom Animation, Master Slide) sebelum `Slide Show`.
   - Menyembunyikan tab `Extension` agar baris tab atas lebih bersih.

2. **Kompatibilitas Dokumen & Font Metrik** (`patches/fonts/60-librefluent-ms-fonts.conf`, `Setup-OOXML.xcu`, `Calc-ExcelCompat.xcu`, `Writer-WordCompat.xcu`)
   - Pemetaan ketat Fontconfig + tabel substitusi internal LibreOffice ke font open-source *metric-compatible*:
     - `Calibri` & `Aptos` → **Carlito**
     - `Cambria` & `Georgia` → **Caladea**
     - `Arial` → **Liberation Sans**, `Times New Roman` → **Liberation Serif**, `Courier New` / `Consolas` → **Liberation Mono**
     - `Segoe UI` → **Selawik** / **Carlito**
   - Default format simpan: **`.docx`**, **`.xlsx`**, **`.pptx`** tanpa popup peringatan berulang (`WarnAlienFormat=false`). Opsi `--odf-default` tersedia bila ingin tetap `.odt/.ods/.odp`.
   - Writer memakai default `Calibri 11pt` / `Cambria 14pt` sehingga mulus dibuka di Linux (via Carlito/Caladea) maupun di Microsoft Word Windows tanpa pergeseran halaman.
   - Calc memakai sintaks formula **Excel A1**, nama fungsi bahasa Inggris universal, wildcard Excel, serta perilaku *merge cell* & *hyperlink* kompatibel Excel.

3. **35+ Shortcut Keyboard Microsoft Office** (`patches/registry/Accelerators-MSOffice.xcu`)
   - **Global:** `Ctrl+K` (Hyperlink), `Ctrl+Shift+V` (Paste Unformatted), `Ctrl+Alt+V` (Paste Special)
   - **Writer (Word):** `Ctrl+D` (Font Dialog), `Ctrl+M` / `Ctrl+Shift+M` (Indent), `Ctrl+Space` (Clear Formatting), `Ctrl+Shift+C` (Format Painter), `Ctrl+Shift+L` (Bullets), `Ctrl+]` / `Ctrl+[` (Grow/Shrink Font), `Ctrl+1/2/5` (Line Spacing), `Ctrl+Alt+1/2/3` (Heading 1–3), `Ctrl+Shift+E` (Track Changes), `Ctrl+Alt+M` (Comment), `Ctrl+=` / `Ctrl+Shift+=` (Sub/Superscript), `F4` (Repeat Last Action), `Ctrl+G` (Go To Page)
   - **Calc (Excel):** `Alt+=` (AutoSum), `Ctrl+5` (Strikethrough), `Ctrl+R` (Fill Right), `Ctrl+9` / `Ctrl+Shift+9` (Hide/Unhide Rows), `Ctrl+0` / `Ctrl+Shift+0` (Hide/Unhide Columns), `Shift+F11` (Insert Sheet), `Ctrl+Shift+C` (Format Painter)
   - **Impress (PowerPoint):** `Ctrl+D` (Duplicate Slide), `Ctrl+G` / `Ctrl+Shift+G` (Group/Ungroup), `Ctrl+]` / `Ctrl+[` (Grow/Shrink Font), `Ctrl+Shift+C` (Format Painter)

4. **Profil Optimasi Super Ringan** (`Common-Performance.xcu`, `javasettings_Linux_X86_64.xml`)
   - Menonaktifkan inisialisasi JVM/Java otomatis (`PreloadJVM=false`, `javasettings` disabled), *Tip of the Day*, telemetry CrashReport, OpenCL probing, dan pembuatan thumbnail ODF.
   - Membatasi cache grafis ke 128 MB dengan auto-swap idle 180 detik, OLE cache lebih ramping, Undo 50 langkah, dan rendering native GTK3/Cairo + ikon SVG `colibre_svg`.

5. **Instalasi Aman, Rollback 100%, & Benchmark Terukur**
   - Konfigurasi dikemas sebagai ekstensi resmi LibreOffice (`.oxt`) yang dipasang lewat `unopkg`, sehingga tidak merusak `registrymodifications.xcu`.
   - Backup otomatis dibuat sebelum patch pertama kali dijalankan.

---

## Cara Pemasangan & Rollback

### Pasang Patch (termasuk font metrik open-source di Linux Mint / Ubuntu / Debian)
```bash
./tools/install.sh --install-fonts
```

### Pasang Patch Tanpa `sudo` (hanya profil pengguna)
```bash
./tools/install.sh
```

### Opsi Tambahan
- Tetap simpan default sebagai `.odt/.ods/.odp`: `./tools/install.sh --odf-default`
- Tanpa mengubah toolbar klasik: `./tools/install.sh --classic-ui`
- Tetap aktifkan Java/JRE (untuk pengguna LibreOffice Base): `./tools/install.sh --keep-jre`

### Rollback Penuh (Kembali ke LibreOffice Bawaan 100%)
```bash
./tools/uninstall.sh
```

### Verifikasi & Benchmark
```bash
./tests/verify.sh
python3 ./tools/benchmark.py --runs 3
```

---

## Roadmap

- **Phase 1 (Selesai):** Fondasi repo, benchmark baseline, Font & OOXML fidelity, 35+ MS Office shortcuts, optimasi ringan, Custom Ribbon UI v1, installer/rollback aman, verifikasi otomatis.
- **Phase 2 (Berikutnya):** Paket ikon Fluent SVG, poles tema GTK3 & aksen warna aplikasi, template modern (CV, Skripsi, Laporan Keuangan, Pitch Deck), integrasi klik-kanan *"New Office File"* di Nemo/Nautilus.
- **Phase 3:** Extension `.oxt` Python UNO (*Calc & Writer Power Pack*), GUI Control Center (Mode Switcher & Benchmark), dan paket `.deb`.
- **Phase 4:** Core C++ quilt patches via GitHub Actions CI (target LibreOffice 25.x+) serta ekspansi modul ekosistem Linux lainnya.

---

## Lisensi

Proyek ini dirilis di bawah lisensi **Mozilla Public License 2.0 (MPL-2.0)**, selaras dengan lisensi resmi LibreOffice.
