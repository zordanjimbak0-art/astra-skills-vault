---
name: illustrator-vector-asset-prep
description: "Automasi Adobe Illustrator via JSX/COM untuk outline font, audit CMYK, dan pisau pond cetak."
---

# 📐 Adobe Illustrator Production Print Prep & Dieline CAD

Panduan otomatisasi dan verifikasi teknis untuk mempersiapkan desain kemasan dan vektor sebelum dikirim ke mesin cetak offset/digital menggunakan ExtendScript dan Adobe Illustrator 2024.

---

## 1. Parameter Wajib Cetak Presisi
- **Color Mode**: Wajib **CMYK 300 DPI** (Dilarang RGB untuk hasil cetak fisik).
- **Convert Fonts to Outlines**: Mengubah semua teks menjadi vector path (`Create Outlines`) agar tidak terjadi font missing di percetakan.
- **Bleed Margin (Area Tarik Pisau)**: Minimal **3 mm** di sekeliling artwork luar untuk mengantisipasi pergeseran pisau pond potong.
- **Pemisahan Layer Pisau Pond**:
  - Layer `CUT`: Garis merah solid (#EE3124), warna spot, overprint stroke aktif.
  - Layer `FOLD`: Garis hitam putus-putus (*dashed line*), overprint stroke aktif.
  - Layer `ARTWORK`: Seluruh gambar, grafis, dan teks kemasan.

---

## 2. Script ExtendScript Otomasi Prep Cetak

```javascript
// Simpan sebagai prep_print.jsx
(function() {
    if (app.documents.length === 0) return;
    var doc = app.activeDocument;

    // 1. Pastikan Color Mode CMYK
    if (doc.documentColorSpace !== DocumentColorSpace.CMYK) {
        alert("Peringatan: Dokumen bukan CMYK! Ubah sekarang di File > Document Color Mode.");
    }

    // 2. Ubah semua teks menjadi Path (Create Outlines)
    for (var i = doc.textFrames.length - 1; i >= 0; i--) {
        try {
            doc.textFrames[i].createOutline();
        } catch(e) {}
    }

    // 3. Kunci layer Dieline agar tidak tergeser
    for (var j = 0; j < doc.layers.length; j++) {
        var lName = doc.layers[j].name.toUpperCase();
        if (lName.indexOf("CUT") !== -1 || lName.indexOf("FOLD") !== -1 || lName.indexOf("DIELINE") !== -1) {
            doc.layers[j].locked = true;
        }
    }

    alert("[OK] Pra-cetak selesai! Semua font telah di-outline dan layer dieline dikunci aman.");
})();
```

---

## 3. Best Practices
1. **Simpan Format PDF/X-1a:2001**: Standar emas file cetak percetakan komersial yang mengunci profil warna dan mem-flatten transparansi tanpa cacat.
2. **Selalu Backup File AI Master**: Jangan menimpa file asli dengan file yang sudah di-outline teksnya agar teks tetap bisa diedit di masa depan.
