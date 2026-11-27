---
name: cmake-build-systems
description: "Konfigurasi sistem build CMake untuk proyek C/C++ multi-platform."
---

# CMake Build Systems & Multi-Platform C/C++ Engineering

Modul keahlian khusus untuk merancang arsitektur build system modern berbasis CMake (Modern CMake 3.20+) untuk proyek C dan C++ lintas platform (Windows, Linux, macOS, Android, Embedded).

## Deskripsi
Keahlian ini mencakup penulisan skrip `CMakeLists.txt` yang modular, deklaratif, dan berbasis target (`target_link_libraries`, `target_include_directories`, `target_compile_features`). Meliputi konfigurasi cross-compilation menggunakan toolchain files, manajemen dependensi modern (FetchContent, vcpkg, Conan, `find_package`), pembuatan library dinamis (.so, .dll) dan statis (.a, .lib), otomatisasi testing melalui CTest, serta pembuatan paket instalasi menggunakan CPack.

## Kapan Menggunakan
- Menginisialisasi proyek baru C/C++ dengan struktur modular dan portabel lintas OS.
- Mengintegrasikan library eksternal pihak ketiga (misal: OpenCV, Boost, SDL2, spdlog, nlohmann_json, ImGui).
- Mengonfigurasi cross-compilation untuk platform target (misal: kompilasi dari Windows ke Linux ARM64 atau Android NDK).
- Menyusun pipeline testing otomatis menggunakan framework CTest bersama GoogleTest atau Catch2.
- Mengoptimalkan waktu build dengan generator modern seperti Ninja dan compiler cache (ccache / sccache).
- Mengelola konfigurasi build multi-tipe (Debug, Release, RelWithDebInfo, MinSizeRel) dengan flag compiler yang tepat (MSVC, GCC, Clang).

## Prosedur
1. **Perancangan Struktur Direktori Proyek:**
   - Pisahkan kode sumber: `src/` untuk implementasi, `include/` untuk header publik, `tests/` untuk unit test, dan `cmake/` untuk modul custom.
2. **Penulisan `CMakeLists.txt` Berbasis Modern CMake:**
   - Deklarasikan versi minimum dan nama proyek:
     ```cmake
     cmake_minimum_required(VERSION 3.20)
     project(MyProject VERSION 1.0.0 LANGUAGES C CXX)
     set(CMAKE_CXX_STANDARD 20)
     set(CMAKE_CXX_STANDARD_REQUIRED ON)
     ```
   - Hindari manipulasi variabel global (`include_directories`, `link_libraries`); gunakan scope target (`target_include_directories(my_target PUBLIC ...)`) dengan batasan `PRIVATE`, `INTERFACE`, atau `PUBLIC`.
3. **Manajemen Dependensi:**
   - Gunakan `FetchContent` untuk library ringan atau `find_package(CONFIG)` untuk integrasi dengan vcpkg/Conan.
4. **Konfigurasi Generator & Build:**
   - Buat build directory terpisah (out-of-source build):
     ```bash
     cmake -B build -G "Ninja" -DCMAKE_BUILD_TYPE=Release
     cmake --build build --config Release -j
     ```
5. **Testing & Packaging:**
   - Aktifkan testing via `include(CTest)` dan buat target test dengan `add_test(NAME UnitTests COMMAND test_runner)`.
   - Jalankan test suite: `ctest --test-dir build --output-on-failure`.

## Best Practices
- **Target-Centric Design:** Semua properti (flags, includes, defines, libraries) harus melekat pada target individual, bukan didefinisikan secara global di root.
- **Out-of-Source Build:** Selalu lakukan build di folder terpisah (`build/` atau `out/`) agar kode sumber tetap bersih dari artifak kompilasi.
- **Cross-Platform Flag Hygiene:** Hindari hardcoding flag spesifik seperti `-Wall` atau `/W4` langsung di command line; gunakan conditional generator expressions: `$<CXX_COMPILER_ID:MSVC>` dan `$<CXX_COMPILER_ID:GNU,Clang>`.
- **Reproducible Toolchain:** Simpan konfigurasi cross-compilation di file `toolchain.cmake` yang terpisah dan terversioning di git.
- **Exporting & Installing:** Sediakan konfigurasi `install(TARGETS ... EXPORT ...)` dan buat file `MyProjectConfig.cmake` agar library dapat dikonsumsi oleh proyek CMake lain secara mulus.

## Referensi Tools
- **CMake CLI:** Mesin build generator multi-platform.
- **Ninja:** Generator build berkecepatan tinggi yang optimal untuk CMake.
- **vcpkg / Conan:** C/C++ package manager untuk resolusi dependensi otomatis.
- **CTest:** Sistem runner dan pelaporan pengujian otomatis bawaan CMake.
- **clang-tidy / include-what-you-use:** Tool analisa statis yang terintegrasi dengan `CMAKE_CXX_CLANG_TIDY`.
