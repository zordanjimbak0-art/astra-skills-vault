---
name: academic-journal-hunter
description: "Pencarian jurnal bereputasi Scopus/Sinta/Crossref, verifikasi DOI ground-truth, dan sitasi APA/IEEE."
---

# 📚 Academic Journal Hunter & Citation Architect

Modul otomasi penelusuran literatur ilmiah bereputasi, ekstraksi metadata riset, penyusunan sitasi standar internasional (APA 7th, IEEE, Harvard), dan audit keaslian referensi ilmiah secara 100% anti-halusinasi (Zero-Hallucination).

---

## 1. Sumber Data Ilmiah Bereputasi (Verified Repositories)
Skill ini mengarahkan pencarian ke basis data akademik resmi:
1. **Internasional Bereputasi**:
   - **Crossref API** (pi.crossref.org): Verifikasi DOI resmi, judul artikel, penulis, volume, issue, dan ISSN jurnal.
   - **OpenAlex & Semantic Scholar**: Penelusuran abstrak, sitasi, dan keterhubungan riset grafika / manufaktur.
   - **Directory of Open Access Journals (DOAJ)**: Jurnal *open-access* peer-reviewed bebas paywall.
   - **Google Scholar**: Penelusuran multi-disiplin cepat menggunakan query terstruktur (site:edu, site:ac.id, iletype:pdf).
2. **Nasional Terakreditasi (Kemdikbudristek)**:
   - **SINTA (Science and Technology Index) S1 s/d S4**: Jurnal nasional terakreditasi bidang Teknik Grafika, Desain Kemasan, Rekayasa Material Polimer, dan Manajemen Industri.
   - **Garuda (Garba Rujukan Digital)**: Repositori karya ilmiah perguruan tinggi di Indonesia (termasuk repositori PNJ, UI, ITB, ITS).

---

## 2. Aturan Sitasi & Anti-Halusinasi Mutlak
1. **Dilarang Keras Mengarang Sitasi (Zero-Hallucination Reference):**
   - Setiap artikel yang dimasukkan ke Daftar Pustaka **wajib memiliki bukti nyata**: Penulis asli, tahun terbit valid, nama jurnal/prosiding resmi, dan jika ada, tautan DOI aktif (https://doi.org/...).
   - Jangan pernah menyatukan nama penulis fiktif dengan judul yang terdengar ilmiah.
2. **Format Sitasi APA 7th Edition (Standar PNJ & Skripsi Grafika):**
   - Format Jurnal:  
     Penulis, A. A., & Penulis, B. B. (Tahun). Judul artikel ilmiah secara lengkap. Nama Jurnal Grafika, Volume(Nomor), Halaman-Halaman. https://doi.org/xxxx
   - Format Buku Teks:  
     Kipphan, H. (2001). Handbook of Print Media: Technologies and Production Methods. Springer-Verlag Berlin Heidelberg.
   - Format Standar Industri / ISO:  
     International Organization for Standardization. (2013). Graphic technology — Process control for the production of half-tone colour separations, proof and production prints (ISO Standard No. 12647-2:2013).

---

## 3. Script Helper Verifikasi DOI via Crossref
Gunakan helper script di scripts/verify_doi.py untuk menguji apakah suatu artikel valid di Crossref:
`python
import urllib.request, json

def verify_doi(doi):
    url = f'https://api.crossref.org/works/{doi}'
    req = urllib.request.Request(url, headers={'User-Agent': 'AstraAcademicHunter/1.0 (mailto:daffa@astra.ai)'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            title = data['message']['title'][0]
            authors = [a.get('family', '') for a in data['message'].get('author', [])]
            year = data['message']['issued']['date-parts'][0][0]
            print(f'[VALID] {authors} ({year}). {title}. DOI: {doi}')
            return True
    except Exception as e:
        print(f'[INVALID DOI] {doi}: {e}')
        return False
`
