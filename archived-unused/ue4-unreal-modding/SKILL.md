---
name: ue4-unreal-modding
description: "Modifikasi game Unreal Engine 4 dan 5 menggunakan UE4SS."
---

# 🎮 UE4 & UE5 Engine Modding Specialist Skill

Skill ini memberikan instruksi teknis untuk memodifikasi game berbasis Unreal Engine 4 dan Unreal Engine 5 di komputer Komandan DAFFA (seperti *Upin & Ipin Universe*, *Snowed Under*, *Minecraft Dungeons*, dan *Subnautica 2*).

## 1. Arsitektur UE4SS (Unreal Engine Scripting System)
- **Lokasi Binaries:** Terletak di folder binary 64-bit game:  
  `.../Binaries/Win64/ue4ss/` atau langsung berdampingan dengan executable utama shipping (`*-Win64-Shipping.exe`).
- **Folder Mod Skrip:** `.../Mods/<NamaMod>/Scripts/main.lua`
- **Konfigurasi `mods.txt`:** Setiap mod baru harus didaftarkan di `mods.txt` dengan status `: 1` agar otomatis dimuat saat game dinyalakan.

## 2. Pola Penulisan Lua Modding UE4SS
1. **Hooking Fungsi Mesin Game:**
   ```lua
   RegisterHook("/Script/Engine.PlayerController:ClientRestart", function(self)
       print("[DAFFA MOD] Player Controller restarted!")
   end)
   ```
2. **Manipulasi Aktor / Pawn Pemain:**
   ```lua
   local player = GetPlayerController():GetPawn()
   if player:IsValid() then
       -- Modifikasi kecepatan, lompatan, atau status
       player.CharacterMovement.MaxWalkSpeed = 1200.0
   end
   ```

## 3. Reverse Engineering Save File UE4 (*.sav)
- Save file UE4 diawali dengan magic header `GVAS` (Hex: `47 56 41 53`).
- Data properti disimpan dengan format `[Nama Properti (String)] + [Tipe (IntProperty, FloatProperty, BoolProperty)] + [Ukuran] + [Nilai]`.
- Gunakan tool `save_editor.py` di `D:\Game\GameTools\Python\` untuk mengedit nilai tanpa merusak struktur binary chunk.
