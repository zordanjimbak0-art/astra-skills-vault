---
name: game-asset-ripper
description: "Ekstraksi asset game."
---

# Game Asset Ripper

## Deskripsi
Skill ini mencakup teknik ekstraksi asset dari game PC untuk keperluan modding, fan art reference, dan studi teknis. Termasuk model 3D, tekstur, shader, audio, dan animasi dari berbagai engine game.

## Kapan Menggunakan
- Ketika perlu mengekstrak model 3D untuk referensi atau modding
- Ketika ingin mendapatkan tekstur asli game untuk retexturing
- Ketika perlu mengekstrak audio/musik dari file archive game
- Ketika melakukan studi teknis terhadap pipeline rendering game

## Prosedur

### 1. Identifikasi Game Engine
| Engine | File Signature | Tools Utama |
|--------|---------------|-------------|
| Unity | .assets, .bundle, resources.assets | AssetStudio, UABE |
| Unreal Engine | .pak, .uasset, .umap | UModel, FModel, QuickBMS |
| Source Engine | .vpk, .bsp, .mdl | GCFScape, Crowbar, VTFEdit |
| GameMaker | data.win | UndertaleModTool |
| Godot | .pck, .import | Godot RE Tools |
| CryEngine | .pak (ZIP-based) | 7-Zip, CryEngine SDK |

### 2. Ekstraksi Asset Unity (AssetStudio)
```
1. Download AssetStudio dari GitHub releases
2. File > Load File atau Load Folder
3. Pilih file .assets atau globalgamemanagers
4. Tab Asset List: filter berdasarkan tipe (Texture2D, Mesh, AudioClip)
5. Pilih asset > Export > Export Selected Assets
6. Format output: PNG (tekstur), FBX (model), WAV (audio)
```

### 3. Ekstraksi Asset Unreal Engine (FModel/UModel)
```
1. Buka FModel, set game directory
2. Masukkan AES encryption key (jika ada)
3. Browse tree .pak > pilih asset
4. Double-click untuk preview
5. Right-click > Save (raw) atau Export (converted)
```

### 4. Runtime Ripping (Ninja Ripper)
Untuk game yang tidak bisa diekstrak secara statis:
```
1. Jalankan Ninja Ripper
2. Pilih target .exe game
3. Set wrapper (D3D9, D3D11, OpenGL)
4. Tekan hotkey di dalam game untuk capture frame
5. Semua mesh dan tekstur ter-render akan di-dump
6. Import .rip files ke Blender dengan plugin Ninja Ripper
```

### 5. Audio Extraction
```
# Wwise audio (.bnk/.wem)
1. Gunakan wwiser atau BNK Extract
2. Konversi .wem ke .ogg menggunakan ww2ogg + ReVorb

# FMOD audio (.bank/.fsb)
1. Gunakan FMOD Bank Tools
2. Ekstrak ke WAV/OGG
```

## Best Practices
- Hanya gunakan untuk keperluan modding personal dan non-komersial
- Simpan asset yang diekstrak di folder terpisah dari game asli
- Dokumentasikan sumber dan versi game untuk setiap asset
- Perhatikan format koordinat (Y-up vs Z-up) saat import ke 3D software
- Selalu cek apakah game menggunakan enkripsi sebelum mencoba ekstraksi

## Referensi Tools
- **AssetStudio**: Ekstraksi Unity assets (GUI)
- **UABE (Unity Assets Bundle Extractor)**: Editing dan ekstraksi Unity assets
- **FModel**: Browser dan ekstraktor Unreal Engine assets
- **UModel (Unreal Model Viewer)**: Viewer dan exporter UE assets
- **Ninja Ripper**: Runtime 3D asset ripper (DirectX/OpenGL)
- **QuickBMS**: Universal game archive extractor dengan skrip
- **GCFScape**: Valve archive browser (VPK, GCF, BSP)
