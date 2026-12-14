# Phase 4: Core C++ / Source Quilt Patches & Slim LibreOffice 25.x Build

Folder ini menampung **Layer 3** dari arsitektur LibreFluent: patch sumber resmi berformat Quilt (`series` + `0001..0003`) dan konfigurasi kompilasi ultra-ringan (`autogen-lite.input`) untuk membangun biner LibreOffice 25.x custom yang lebih ramping di server CI (GitHub Actions) tanpa membebani RAM/SSD laptop pengembangan lokal.

## Mengapa Dipisahkan dari Layer 1 & 2?
- **Layer 1–2** (`patches/`, `extensions/`, `packaging/build_deb.sh`) bekerja di atas LibreOffice bawaan distro tanpa perlu kompilasi C++ — instalasi < 5 detik dan aman saat update sistem.
- **Layer 3** (`cpp-patches/`) dipakai saat Anda ingin membangun paket biner **LibreOffice 25.x Slim** khusus (dengan LTO, `--enable-mergelibs=more`, tanpa Java/Qt/KDE/SDK, serta formula Excel modern `XLOOKUP`/`LET`/`LAMBDA` bawaan 25.x).

## Cara Menerapkan pada Source Tree LibreOffice (CI / Mesin RAM ≥ 16 GB)

```bash
git clone --depth 1 --branch libreoffice-25-2 https://gerrit.libreoffice.org/core libreoffice-core
cd libreoffice-core

# Terapkan patch Quilt LibreFluent
QUILT_PATCHES=/path/to/librefluent/cpp-patches quilt push -a

# Gunakan profil kompilasi ultra-ringan
cp /path/to/librefluent/cpp-patches/autogen-lite.input autogen.input
./autogen.sh
make -j$(nproc) build-nocheck
```

Atau jalankan workflow manual **GitHub Actions** `.github/workflows/release-deb.yml` (`build-slim-core` via `workflow_dispatch`) agar proses kompilasi berjalan di cloud runner.
