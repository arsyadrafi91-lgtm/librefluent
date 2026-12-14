# LibreFluent v1.0.0 — Patch LibreOffice Bergaya Microsoft Office (Open Source & Super Ringan)

**LibreFluent** adalah rangkaian patch, ekstensi, template, Control Center GUI, dan paket `.deb` **100% open source (`MPL-2.0`)** untuk **LibreOffice** di Linux. Tujuannya sederhana: membuat pengguna Windows/Microsoft Office bisa berpindah ke Linux dengan mulus—tampilan Ribbon familier, shortcut sama, dokumen `.docx/.xlsx/.pptx` tidak berantakan, fitur produktivitas cepat, dan tetap super ringan.

---

## Ringkasan Fitur Lengkap (Phase 1 – Phase 4)

### Phase 1 — Fondasi, Kompatibilitas, Shortcut & Optimasi Ringan
- **MS-Office Ribbon UI (`patches/ui/build_ribbon_ui.py`):** Tabbed Ribbon aktif otomatis di Writer, Calc (`Layout` → `Page Layout` + tab baru **`Formulas`**), Impress (`Layout` → `Design` + tab baru **`Animations`**), dan Draw.
- **Kompatibilitas OOXML & Font Metrik:** Pemetaan ketat Fontconfig + tabel substitusi LibreOffice (`Calibri/Aptos` → `Carlito`, `Cambria/Georgia` → `Caladea`, `Arial/TNR/Courier` → `Liberation`), default simpan `.docx/.xlsx/.pptx` tanpa popup `WarnAlienFormat`, sintaks formula **Excel A1**, wildcard Excel, dan default font Writer `Calibri 11pt` / `Cambria 14pt`.
- **35+ Shortcut Microsoft Office:** `Ctrl+K`, `Ctrl+Shift+V`, `Ctrl+Alt+V`, `Ctrl+D`, `Ctrl+M`, `Ctrl+Space`, `Ctrl+Shift+C`, `Ctrl+Shift+L`, `Ctrl+]`/`[`, `Ctrl+1/2/5`, `Ctrl+Alt+1/2/3`, `F4`, `Alt+=` (AutoSum), `Ctrl+R`, `Ctrl+9/0`, `Shift+F11`, dll.
- **Profil Ultra-Ringan:** Menonaktifkan pre-init JVM/Java, *Tip of the Day*, CrashReport, OpenCL probing, dan thumbnail ODF; membatasi cache grafis ke 128 MB + auto-swap, Undo 50 langkah, dan rendering native GTK3/Cairo.

### Phase 2 — Poles Visual, Template Modern & Integrasi Desktop
- **Fluent SVG Icon Theme (`librefluent-icons.oxt`):** Paket ikon SVG bergaya Fluent modern (66 override ikon utama Ribbon + cakupan lengkap 4.500 ikon SVG berbasis `colibre_svg`).
- **GTK3 Fluent CSS Polish (`patches/theme/librefluent-gtk3.css`):** Aksen tab Ribbon dan tombol modern tanpa merusak tema Linux Mint/Ubuntu (terisolasi dalam blok penanda rollback aman).
- **Fast-Start Launchers (`--nologo`) & Fluent App Icons:** Ikon ubin modern biru/hijau/oranye/teal untuk Writer, Calc, Impress, Draw, dan Control Center tanpa delay splash screen.
- **6 Template Modern Siap Pakai:** `CV_Modern_ATS.docx`, `Makalah_Skripsi_Akademik.docx`, `Laporan_Bisnis_Modern.docx`, `Laporan_Keuangan_Otomatis.xlsx`, `Tracker_Proyek_Tim.xlsx`, dan `Pitch_Deck_Modern_16x9.pptx`.
- **File Manager Right-Click Integration:** Menambahkan `Word Document.docx`, `Excel Spreadsheet.xlsx`, dan `PowerPoint Presentation.pptx` ke `~/Templates/` sehingga klik kanan di **Nemo / Nautilus / Thunar** langsung menampilkan menu buat file Office baru.

### Phase 3 — Power Tools `.oxt`, Control Center GUI & Paket `.deb`
- **LibreFluent Power Tools (`librefluent-powertools.oxt`):** Ekstensi StarBasic UNO ringan (0 dependensi eksternal) menambahkan menu **LibreFluent** di:
  - **Calc:** *Paste Values Only (Instant)*, *Format Header + AutoFilter + Freeze Top Row*, *Remove Duplicate Rows*, *Quick Format Rupiah (IDR) + Auto-Fit*.
  - **Writer:** *Apply Modern Word Typography*, *Insert Modern Document Title Header*, *Clean Direct Formatting*.
  - **Impress:** *Convert All Slides to Widescreen 16:9*, *Duplicate Current Slide*.
- **LibreFluent Control Center (`tools/control-center/librefluent_cc.py`):** Aplikasi GUI GTK3 native (sekaligus CLI) untuk berganti mode (*MS Office Ribbon ↔ Classic*, *OOXML ↔ ODF*, *Ultra-Light ↔ Standard*), menjalankan benchmark & audit font, melihat Cheat Sheet shortcut, serta membuka **Ecosystem Hub**.
- **Debian/Ubuntu/Mint `.deb` Packager (`packaging/build_deb.sh`):** Menghasilkan `dist/librefluent_1.0.0_all.deb` siap pasang lewat `sudo apt install ./dist/librefluent_1.0.0_all.deb`.

### Phase 4 — Core C++ Quilt Patches, GitHub Actions CI & Ecosystem Hub
- **Core C++ Quilt Patch Series (`cpp-patches/`):** Seri patch Quilt (`0001..0003` + `series`) dan profil kompilasi ramping `autogen-lite.input` (LTO, `--enable-mergelibs=more`, `--without-java`, tanpa bloat Qt/KDE/SDK) untuk target build LibreOffice 25.x di CI.
- **GitHub Actions CI & Release (`.github/workflows/ci.yml`, `release-deb.yml`):** Validasi XML/JSON/Quilt otomatis, uji render OOXML, verifikasi font metrik 8/8, serta rilis otomatis `.oxt` + `.deb`.
- **Windows → Linux Ecosystem Hub (`ecosystem/`):** Peta & detektor status aplikasi pengganti ekosistem Microsoft lainnya (OneNote → Xournal++/Joplin, Outlook → Thunderbird/Betterbird, OneDrive → Syncthing/Nextcloud/rclone, Snipping Tool → Flameshot, Paint → Drawing/Pinta).

---

## Cara Menggunakan

### 1. Pasang Langsung dari Repository (Tanpa `sudo`)
```bash
./tools/install.sh
```
*(Tambahkan `--install-fonts` jika ingin sekaligus memasang font metrik `Carlito` & `Caladea` via `apt`.)*

### 2. Atau Pasang Lewat Paket `.deb` (Linux Mint / Ubuntu / Debian)
```bash
./packaging/build_deb.sh 1.0.0
sudo apt install ./dist/librefluent_1.0.0_all.deb
librefluent install
```

### 3. Buka Control Center GUI / CLI
```bash
./tools/control-center/librefluent_cc.py           # Buka GUI GTK3
./tools/control-center/librefluent_cc.py --status  # Cek status via CLI
./tools/control-center/librefluent_cc.py --ecosystem
```

### 4. Verifikasi, Benchmark & Rollback 100%
```bash
./tests/verify.sh
python3 ./tools/benchmark.py --ab ~/.config/libreoffice/4 --runs 3
./tools/uninstall.sh
```

---

## Lisensi

Dirilis di bawah lisensi **Mozilla Public License 2.0 (MPL-2.0)**.
