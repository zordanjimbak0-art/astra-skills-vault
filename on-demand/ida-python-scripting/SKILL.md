---
name: ida-python-scripting
description: "Automasi IDA Pro menggunakan IDAPython, scripted analysis."
---

# IDA Python Scripting

## Deskripsi
Skill untuk mengotomasi analisis reverse engineering di IDA Pro menggunakan IDAPython. Mencakup scripting untuk batch rename, struct creation, pattern searching, cross-reference analysis, dan export data secara programmatik.

## Kapan Menggunakan
- Ketika perlu mengotomasi tugas repetitif di IDA Pro
- Ketika menganalisis binary besar yang memerlukan batch processing
- Ketika membuat plugin IDA untuk workflow custom
- Ketika perlu mengekspor data analisis ke format eksternal

## Prosedur

### 1. Dasar IDAPython
```python
import idautils
import idaapi
import idc

# Mendapatkan semua fungsi dalam binary
for func_ea in idautils.Functions():
    func_name = idc.get_func_name(func_ea)
    func_size = idc.get_func_attr(func_ea, idc.FUNCATTR_SIZE)
    print(f"0x{func_ea:X}: {func_name} ({func_size} bytes)")
```

### 2. Pencarian Pattern / String
```python
# Cari string tertentu di binary
for s in idautils.Strings():
    if "password" in str(s).lower():
        print(f"0x{s.ea:X}: {s}")

# Cari byte pattern (AOB)
pattern = "48 89 5C 24 08 48 89 74 24 10"
addr = idc.find_binary(0, idc.SEARCH_DOWN, pattern)
while addr != idc.BADADDR:
    print(f"Found pattern at 0x{addr:X}")
    addr = idc.find_binary(addr + 1, idc.SEARCH_DOWN, pattern)
```

### 3. Cross-Reference Analysis
```python
# Cari semua xrefs ke suatu fungsi
target = idc.get_name_ea_simple("CreateFileW")
if target != idc.BADADDR:
    for xref in idautils.XrefsTo(target):
        caller = idc.get_func_name(xref.frm)
        print(f"Called from {caller} at 0x{xref.frm:X}")
```

### 4. Batch Rename Fungsi
```python
# Rename fungsi berdasarkan string yang di-reference
for func_ea in idautils.Functions():
    for item in idautils.FuncItems(func_ea):
        for xref in idautils.XrefsFrom(item):
            str_val = idc.get_strlit_contents(xref.to)
            if str_val and b"Log" in str_val:
                new_name = f"log_{str_val.decode()[:20]}"
                idc.set_name(func_ea, new_name, idc.SN_NOWARN)
                break
```

### 5. Export ke JSON
```python
import json

result = []
for func_ea in idautils.Functions():
    info = {
        "address": f"0x{func_ea:X}",
        "name": idc.get_func_name(func_ea),
        "size": idc.get_func_attr(func_ea, idc.FUNCATTR_SIZE),
        "xrefs_to": len(list(idautils.XrefsTo(func_ea))),
    }
    result.append(info)

with open(r"D:\Game\analysis_output.json", "w") as f:
    json.dump(result, f, indent=2)
print(f"Exported {len(result)} functions")
```

### 6. Plugin Skeleton
```python
import idaapi

class DaffaPlugin(idaapi.plugin_t):
    flags = idaapi.PLUGIN_KEEP
    comment = "Daffa Analysis Plugin"
    help = "Custom analysis automation"
    wanted_name = "Daffa Plugin"
    wanted_hotkey = "Ctrl+Shift+D"

    def init(self):
        print("[Daffa Plugin] Loaded")
        return idaapi.PLUGIN_KEEP

    def run(self, arg):
        print("[Daffa Plugin] Running analysis...")
        # Custom analysis code here

    def term(self):
        print("[Daffa Plugin] Unloaded")

def PLUGIN_ENTRY():
    return DaffaPlugin()
```

## Best Practices
- Selalu gunakan `idc.BADADDR` untuk cek alamat invalid
- Gunakan `idaapi.auto_wait()` sebelum scripting pada database baru
- Simpan script di folder `%IDADIR%/python/` agar mudah diakses
- Gunakan `ida_kernwin.ask_yn()` untuk konfirmasi operasi destruktif
- Backup .idb sebelum menjalankan script batch rename

## Referensi Tools
- **IDA Pro**: Disassembler utama dengan IDAPython built-in
- **IDAPython Docs**: hex-rays.com/products/ida/support/idapython_docs
- **IDA Plugin Loader**: Untuk mengembangkan plugin modular
- **Hex-Rays Decompiler**: Pseudocode generation (F5)
- **Diaphora**: Plugin diffing binary untuk patch analysis
