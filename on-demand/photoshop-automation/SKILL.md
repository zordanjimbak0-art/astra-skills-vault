---
name: photoshop-automation
description: "Automasi Adobe Photoshop via ExtendScript/UXP, batch processing layer."
---

# 🖼️ Adobe Photoshop Scripting & Workflow Automation

Skill ini membekali agen AI dengan panduan komprehensif dalam mengotomatisasi manipulasi gambar raster di Adobe Photoshop menggunakan script JavaScript (ExtendScript `.jsx` dan Modern UXP), perekaman Photoshop Action (.atn), batch processing layer, penggantian mockup Smart Object, serta penerapan color grading terstandarisasi.

## ## Deskripsi
Otomasi Photoshop memangkas ratusan jam kerja repetitif dalam workflow studio desain dan produksi grafis. Terdapat dua arsitektur automasi utama:
- **ExtendScript (Legacy JavaScript ES3):** Ekosistem stabil berbasis object model Photoshop (`app.activeDocument`, `ActionManager`) yang dapat dijalankan tanpa instalasi runtime tambahan.
- **UXP (Unified Extensibility Platform):** Arsitektur modern berbasis JavaScript modern (ES6+) dengan engine V8 native, antarmuka asynchronous (`photoshop.core.executeAsModal`), dan integrasi web standards.

Keahlian ini mencakup pengolahan batch massal (resize, crop, watermark), manipulasi Smart Object, masking, rendering variasi warna secara programatis, dan ekspor multi-format (WebP, PNG, TIFF, JPG).

## ## Kapan Menggunakan
- Batch processing ratusan/ribuan aset grafis (resize dimensi katalog e-commerce, cropping rasio aspek, watermarking logo).
- Generasi mockup produk otomatis: mengganti isi artwork di dalam Smart Object secara dinamis via script lalu menyimpan render realistis.
- Otomasi pipeline color grading: menerapkan adjustment layer (Curves, Levels, Color Balance) dan 3D LUT (`.cube`) ke batch foto.
- Ekspor aset UI/Game dengan variasi resolusi (1x, 2x, 3x) dan kompresi WebP lossy/lossless.
- Perekaman dan pemanggilan Photoshop Actions (.atn) dari command line atau skrip eksternal.

## ## Prosedur

### 1. Dasar Pemrograman ExtendScript (`.jsx`)
- Buat skrip manipulasi dasar dengan menonaktifkan dialog interaktif:
  ```javascript
  #target photoshop
  app.bringToFront();
  app.displayDialogs = DialogModes.NO;

  try {
      if (app.documents.length > 0) {
          var doc = app.activeDocument;
          
          // Ubah ukuran gambar dengan interpolasi Bicubic Sharper
          doc.resizeImage(UnitValue(1920, "px"), null, 72, ResampleMethod.BICUBICSHARPER);
          
          // Tambahkan layer teks watermark
          var artLayer = doc.artLayers.add();
          artLayer.kind = LayerKind.TEXT;
          var textItem = artLayer.textItem;
          textItem.contents = "CONFIDENTIAL ASTRA";
          textItem.size = 24;
          artLayer.opacity = 50;
      }
  } catch (e) {
      alert("Error: " + e.message);
  }
  ```

### 2. Otomasi Penggantian Smart Object (ActionManager)
- Ganti konten Smart Object tanpa membuka dokumen secara manual menggunakan event descriptor ID:
  ```javascript
  function replaceSmartObjectContent(newFilePath) {
      var idplacedLayerReplaceContents = stringIDToTypeID("placedLayerReplaceContents");
      var desc = new ActionDescriptor();
      var idnull = charIDToTypeID("null");
      desc.putPath(idnull, new File(newFilePath));
      executeAction(idplacedLayerReplaceContents, desc, DialogModes.NO);
  }
  ```

### 3. Pipeline Pemrosesan Direktori Batch
- Lakukan iterasi pada seluruh file gambar dalam folder:
  ```javascript
  var inputFolder = new Folder("C:/Projects/RawAssets");
  var outputFolder = new Folder("C:/Projects/ProcessedAssets");
  var fileList = inputFolder.getFiles(/\.(jpg|jpeg|png|tif|psd)$/i);

  for (var i = 0; i < fileList.length; i++) {
      var file = fileList[i];
      var doc = app.open(file);
      
      // Jalankan fungsi transformasi & filter
      applyColorGradingLUT(doc, "C:/LUTs/CinematicTealOrange.cube");
      
      // Simpan ke WebP / PNG
      var saveFile = new File(outputFolder + "/" + doc.name.replace(/\.[^\.]+$/, ".png"));
      var pngSaveOptions = new PNGSaveOptions();
      pngSaveOptions.compression = 8;
      doc.saveAs(saveFile, pngSaveOptions, true, Extension.LOWERCASE);
      
      doc.close(SaveOptions.DONOTSAVECHANGES);
  }
  ```

### 4. Color Grading Otomatis via Adjustment Layers
- Buat layer penyesuaian programatis atau panggil Color Lookup Table (3D LUT):
  - Buat Adjustment Layer `ColorLookup`.
  - Pasang file LUT `.cube` yang telah terkalibrasi.
  - Atur blend mode layer ke `Soft Light` atau `Overlay` dengan opacity `70%`.

### 5. Automasi Modern Menggunakan UXP API
- Pada Photoshop modern (v22+), gunakan modul UXP dengan `executeAsModal`:
  ```javascript
  const { app, core } = require("photoshop");

  await core.executeAsModal(async () => {
      const doc = app.activeDocument;
      await doc.resizeImage(1080, 1080);
  }, { commandName: "Astra Batch Resize" });
  ```

## ## Best Practices
1. **Matikan Display Dialogs:** Selalu set `app.displayDialogs = DialogModes.NO;` di awal skrip agar Photoshop tidak memunculkan popup konfirmasi modal yang dapat menghentikan automasi batch di tengah jalan.
2. **Kelola Memori RAM:** Saat memproses ribuan file, panggil `app.purge(PurgeTarget.ALLCACHES)` setiap 20-50 dokumen untuk membersihkan undo history dan clipboard cache.
3. **Selalu Tutup Dokumen dalam `finally` Block:** Pastikan file yang dibuka selalu ditutup dengan opsi `SaveOptions.DONOTSAVECHANGES` jika terjadi kegagalan/error agar RAM tidak bocor.
4. **Pilih Format File yang Sesuai:** Gunakan format PSD/PSB hanya untuk file master dengan layer terpisah, dan ekspor ke WebP atau optimized PNG-8/24 untuk aset produksi akhir.

## ## Referensi Tools
- **Adobe Photoshop (v2020 - 2026+):** Host environment eksekusi ExtendScript dan UXP.
- **Photoshop UXP Developer Tool (PDT):** Lingkungan inspeksi dan debugging plugin UXP modern.
- **VS Code ExtendScript Debugger Extension:** Debugger resmi untuk breakpoint dan evaluasi runtime skrip `.jsx`.
- **ImageMagick:** Alternatif utilitas CLI cepat untuk operasi gambar tanpa GUI Photoshop.
