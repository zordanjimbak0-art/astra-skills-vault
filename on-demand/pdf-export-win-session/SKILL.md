---
name: pdf-export-win-session
description: "Skill bypass Word COM session isolation di Windows. Saat AI background task tidak bisa mengakses sesi GUI pengguna (error RPC, hang), gunakan teknik 'cmd /c start' untuk spawn proses Python baru di sesi desktop interaktif, sehingga win32com Word COM dapat mengakses GUI tanpa hang."
---

# PDF Export Windows Session Bypass

## Masalah

Ketika AI (Antigravity/AGY) menjalankan script Python via background task:
- Script berjalan di **Windows sesi terisolasi** (non-interactive)
- `win32com.client.Dispatch('Word.Application')` berhasil tapi **hang** saat `Documents.Open()` atau `SaveAs()`
- Error: `-2147023170` (RPC failed) atau `-2147023174` (RPC server unavailable)
- `docx2pdf` tidak membantu — di Windows tetap pakai `win32com`

## Root Cause

Windows memisahkan sesi desktop interaktif (Session 1 — user login) dari sesi background/service (Session 0 atau sesi berbeda). Word COM butuh sesi interaktif untuk render GUI dan mengeksekusi COM calls.

## Solusi: Spawn via `cmd /c start`

```python
import subprocess, os, time

def spawn_interactive(script_path):
    """Spawn Python script di sesi desktop interaktif user via cmd start."""
    proc = subprocess.Popen(
        ['cmd', '/c', 'start', '', 'python', os.path.abspath(script_path)],
        cwd=os.path.dirname(script_path)
    )
    return proc

def wait_for_flag(flag_path, timeout=120):
    """Tunggu flag file sebagai sinyal proses selesai."""
    for _ in range(timeout // 2):
        time.sleep(2)
        if os.path.exists(flag_path):
            result = open(flag_path).read()
            os.remove(flag_path)
            return result
    return None
```

## Pola Lengkap — Word COM PDF Export

```python
# 1. Tulis script worker
worker_script = r'''
import os, win32com.client

FOLDER = r'C:\path\to\folder'
FILES  = ['file1.docx', 'file2.docx']
FLAG   = r'C:\path\to\pdf_done.flag'
results = []

word = win32com.client.Dispatch('Word.Application')
word.Visible = True

for fname in FILES:
    fpath = os.path.join(FOLDER, fname)
    pdf_out = fpath.replace('.docx', '.pdf')
    try:
        doc = word.Documents.Open(os.path.abspath(fpath))
        doc.SaveAs(os.path.abspath(pdf_out), FileFormat=17)
        doc.Close(False)
        results.append(f'OK:{os.path.basename(pdf_out)}:{os.path.getsize(pdf_out)//1024}KB')
    except Exception as e:
        results.append(f'ERROR:{fname}:{e}')

word.Quit()
open(FLAG, 'w').write('\n'.join(results))
'''

with open('worker_pdf.py', 'w', encoding='utf-8') as f:
    f.write(worker_script)

# 2. Spawn di sesi interaktif
import subprocess, time
subprocess.Popen(['cmd', '/c', 'start', '', 'python', 'worker_pdf.py'])

# 3. Tunggu flag
FLAG = 'pdf_done.flag'
for i in range(60):
    time.sleep(2)
    if os.path.exists(FLAG):
        print(open(FLAG).read())
        os.remove(FLAG)
        break
```

## Aturan Penting

- **SELALU** gunakan `word.Visible = True` — Word tanpa window bisa hang
- **SELALU** tulis flag file saat selesai — satu-satunya cara AI tahu proses selesai
- **JANGAN** gunakan `WaitMsBeforeAsync` terlalu besar — gunakan polling loop via flag file
- Flag file path harus absolut dan di folder yang writeable
- Jika ada multiple file, proses dalam **satu instance Word** (buka → SaveAs → Close) per loop, bukan instance baru per file
- Encode worker script dengan `encoding='utf-8'` jika ada karakter Unicode/emoji

## Integrasi dengan Laporan Magang TCG706

Untuk ekspor PDF batch LP01–LP16 Pak Markuat:
1. Buat `worker_lp_export.py` dengan semua path DOCX
2. Spawn via `cmd /c start python worker_lp_export.py`  
3. Poll flag file `lp_export_done.flag` setiap 2 detik
4. Batas tunggu 120 detik per file (5 file × 120s = 10 menit maks)
