<p align="center">
  <img src="docs/assets/banner.svg" alt="LibreFluent — Bikin LibreOffice Rasa Microsoft Office di Linux" width="100%"/>
</p>

<p align="center">
  <a href="https://github.com/arsyadrafi91-lgtm/librefluent/stargazers"><img src="https://img.shields.io/github/stars/arsyadrafi91-lgtm/librefluent?style=for-the-badge&color=F59E0B" alt="GitHub Stars"/></a>
  <a href="https://github.com/arsyadrafi91-lgtm/librefluent/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/arsyadrafi91-lgtm/librefluent/ci.yml?style=for-the-badge&label=CI" alt="CI Status"/></a>
  <a href="https://github.com/arsyadrafi91-lgtm/librefluent/releases"><img src="https://img.shields.io/github/v/release/arsyadrafi91-lgtm/librefluent?style=for-the-badge&color=0078D4" alt="Rilis Terbaru"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Lisensi-MPL--2.0-0078D4?style=for-the-badge" alt="Lisensi: MPL-2.0"/></a>
  <img src="https://img.shields.io/badge/Platform-Linux-107C41?style=for-the-badge&logo=linux&logoColor=white" alt="Platform: Linux"/>
  <img src="https://img.shields.io/badge/Rollback-100%25%20Aman-22C55E?style=for-the-badge" alt="Rollback 100% Aman"/>
</p>

<p align="center">
  <a href="README.md">🇬🇧 English</a> &nbsp;|&nbsp; <strong>🇮🇩 Bahasa Indonesia</strong>
</p>

---

> **Kenapa banyak orang masih ragu pindah dari Windows ke Linux?**
> Bukan karena sistem operasinya — melainkan **ekosistem Office**. Menu Ribbon yang familier, kebiasaan shortcut Excel/Word, dan file `.docx`/`.xlsx`/`.pptx` yang tidak berantakan saat dikirim ke rekan kerja pengguna Windows.
>
> **LibreFluent** menambal LibreOffice secara rapi agar pindah ke Linux terasa mulus — **100% open source, tanpa telemetri, super ringan, dan 100% bisa dikembalikan ke kondisi awal.**

<p align="center">
  <img src="docs/assets/comparison.svg" alt="Perbandingan LibreOffice Bawaan vs LibreFluent" width="100%"/>
</p>

---

## ⚡ Cara Pasang Cepat

### Opsi 1 — Pasang Langsung (Tanpa `sudo`, Semua Distro Linux)

```bash
git clone https://github.com/arsyadrafi91-lgtm/librefluent.git
cd librefluent
./tools/install.sh
```

> **Direkomendasikan di Debian / Ubuntu / Linux Mint** (sekaligus memasang font gratis *metric-compatible* 1:1 untuk Calibri & Cambria agar halaman `.docx`/`.pptx` tidak bergeser):
> ```bash
> ./tools/install.sh --install-fonts
> ```

### Opsi 2 — Pasang Lewat File Installer `.deb` (Linux Mint / Ubuntu / Debian)

```bash
./packaging/build_deb.sh 1.0.0
sudo apt install ./dist/librefluent_1.0.0_all.deb
librefluent install
```

### Buka Control Center (GUI)

Cari **LibreFluent Control Center** di Menu aplikasi Linux Anda, atau jalankan:

```bash
./tools/control-center/librefluent_cc.py
```

### Kembali ke LibreOffice Bawaan (Rollback 100%)

```bash
./tools/uninstall.sh
```

---

## ✨ Fitur Lengkap (Phase 1 – Phase 4)

1. **Ribbon UI Bergaya Microsoft Office:**
   - **Writer (Word):** `File | Home | Insert | Layout | References | Review | View | Tools`
   - **Calc (Excel):** Mengubah `Layout` → **`Page Layout`** dan menambahkan tab khusus **`Formulas`** (*AutoSum, Function Wizard, Define/Manage Names, Trace Precedents/Dependents, Show Formulas, Recalculate, Goal Seek, Solver*) sebelum `Data`.
   - **Impress (PowerPoint):** Mengubah `Layout` → **`Design`** dan menambahkan tab khusus **`Animations`** (*Slide Transition, Custom Animation, Master Slide*) sebelum `Slide Show`.
2. **Kompatibilitas Dokumen & Font Metrik 1:1:**
   - Default format simpan: **`.docx`**, **`.xlsx`**, **`.pptx`** tanpa pop-up peringatan berulang (tersedia opsi `--odf-default` bila ingin tetap `.odt/.ods/.odp`).
   - Rumus **Excel A1**, wildcard Excel, dan pemetaan font ketat (`Calibri/Aptos` → `Carlito`, `Cambria/Georgia` → `Caladea`, `Arial/TNR/Courier` → `Liberation`).
3. **35+ Shortcut Keyboard MS Office:** `Alt+=` (AutoSum), `Ctrl+K` (Hyperlink), `Ctrl+Shift+V` (Paste Plain Text), `Ctrl+Alt+V` (Paste Special), `Ctrl+D`, `Ctrl+M`, `Ctrl+Space`, `Ctrl+Shift+C` (Format Painter), `Ctrl+]`/`[`, `Ctrl+1/2/5`, `Ctrl+Alt+1/2/3`, `F4`, `Ctrl+R`, `Ctrl+9/0`, `Shift+F11`, dll.
4. **Paket Visual Fluent & Launcher Cepat (`--nologo`):** Tema ikon **Fluent SVG** (`librefluent-icons.oxt`), poles CSS GTK3 halus, 5 ikon aplikasi ubin warna khas, serta shortcut buka cepat tanpa layar splash.
5. **Ekstensi Power Tools (`.oxt` Tanpa Dependensi Eksternal):**
   - **Calc:** *Paste Values Only (Instant)*, *Format Header + AutoFilter + Freeze Top Row*, *Remove Duplicate Rows*, *Quick Format Rupiah (IDR) + Auto-Fit*.
   - **Writer:** *Apply Modern Word Typography*, *Insert Modern Document Title Header*, *Clean Direct Formatting*.
   - **Impress:** *Convert All Slides to Widescreen 16:9*, *Duplicate Current Slide*.
6. **6 Template Modern & Klik-Kanan File Manager (`~/Templates/`):**
   - Klik kanan di Nemo/Nautilus → *Create New Document* → langsung ada `Word Document.docx`, `Excel Spreadsheet.xlsx`, dan `PowerPoint Presentation.pptx`.
   - 6 template siap pakai: CV ATS Modern, Makalah/Skripsi, Laporan Bisnis, Laporan Keuangan Otomatis, Tracker Proyek Tim, dan Pitch Deck 16:9.
7. **Control Center GUI GTK3 & Windows → Linux Ecosystem Hub:**
   - Ganti mode (*Ribbon ↔ Classic*, *OOXML ↔ ODF*, *Ultra-Light ↔ Standard*), jalankan benchmark, cek font, lihat cheat sheet shortcut, dan pantau aplikasi Linux pengganti OneNote, Outlook, OneDrive, Snipping Tool, dan Paint.
8. **Core C++ Quilt Patches & GitHub Actions CI (`cpp-patches/`, `.github/workflows/`):**
   - Seri patch Quilt (`0001..0003`) dan `autogen-lite.input` untuk membangun biner LibreOffice 25.x ultra-ramping lewat GitHub Actions CI.

---

## 📊 Hasil Benchmark Nyata (Linux Mint 22.3, LibreOffice 24.2)

- **Tambahan RAM:** Hanya **`+0,4 MB`** (`224,1 MB` → `224,5 MB`) untuk seluruh Ribbon, ekstensi, dan shortcut.
- **Kecepatan:** Impress **4,3% lebih cepat** (`1400 ms` → `1340 ms`), pemuatan ekstensi `.oxt` Writer **2,7% lebih cepat** (`1225 ms` → `1191 ms`), batas cache grafis dipangkas 57% (`300 MB` → `128 MB`).
- **Verifikasi Otomatis:** 100% lulus 6 tahap pengujian (`./tests/verify.sh`) termasuk uji rollback penuh.

---

## 📄 Lisensi

Dirilis di bawah lisensi **Mozilla Public License Version 2.0 ([MPL-2.0](LICENSE))**. Kalau proyek ini bermanfaat untuk migrasi ke Linux, jangan lupa beri **⭐ Star**!
