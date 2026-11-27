---
name: trainer-maker-autohotkey
description: "Pembuatan game trainer AutoHotkey, hotkey-driven memory editing."
---

# Trainer Maker AutoHotkey

## Deskripsi
Skill untuk membuat game trainer sederhana menggunakan AutoHotkey (AHK). Trainer AHK dapat mengirim input keyboard/mouse, memanipulasi window game, membuat overlay GUI, dan dikompilasi menjadi file .exe standalone.

## Kapan Menggunakan
- Membuat macro dan hotkey otomatis untuk game
- Membuat GUI overlay sederhana di atas game
- Automasi input repetitif (farming, grinding)
- Kompilasi script menjadi .exe portable

## Prosedur

### 1. Instalasi AutoHotkey v2
```
1. Download dari https://www.autohotkey.com
2. Install AHK v2 (recommended)
3. Buat file .ahk dengan text editor
4. Double-click untuk menjalankan
```

### 2. Hotkey Dasar untuk Game
```autohotkey
#Requires AutoHotkey v2.0

; Numpad tidak tersedia (keyboard 60%), gunakan Ctrl+kombinasi
^1:: {  ; Ctrl+1 = Toggle auto-click
    static toggled := false
    toggled := !toggled
    while toggled {
        Click
        Sleep 50
    }
}

^2:: {  ; Ctrl+2 = Rapid key press
    Loop 10 {
        Send "{Space}"
        Sleep 100
    }
}

^q:: ExitApp  ; Ctrl+Q = Exit trainer
```

### 3. GUI Overlay Trainer
```autohotkey
#Requires AutoHotkey v2.0

; Buat window transparan overlay
trainer := Gui("+AlwaysOnTop -Caption +ToolWindow")
trainer.BackColor := "000000"
WinSetTransColor("000000 200", trainer)

trainer.SetFont("s12 cLime", "Consolas")
trainer.Add("Text", "vStatus w300", "DAFFA TRAINER v1.0")
trainer.Add("Text", "vHp w300", "[Ctrl+1] Infinite HP: OFF")
trainer.Add("Text", "vGold w300", "[Ctrl+2] Max Gold: OFF")
trainer.Show("x10 y10 NoActivate")

hpActive := false
goldActive := false

^1:: {
    global hpActive
    hpActive := !hpActive
    trainer["Hp"].Value := "[Ctrl+1] Infinite HP: " (hpActive ? "ON" : "OFF")
}

^2:: {
    global goldActive
    goldActive := !goldActive
    trainer["Gold"].Value := "[Ctrl+2] Max Gold: " (goldActive ? "ON" : "OFF")
}
```

### 4. Automasi Input Game
```autohotkey
; Auto-farming: tekan E setiap 2 detik
^3:: {
    static farming := false
    farming := !farming
    while farming {
        Send "{e}"
        Sleep 2000
    }
}

; Auto-dodge: tekan Shift berulang
^4:: {
    Loop 5 {
        Send "{Shift down}"
        Sleep 50
        Send "{Shift up}"
        Sleep 200
    }
}
```

### 5. Kompilasi ke .exe
```
1. Klik kanan file .ahk
2. Pilih "Compile Script" (atau "Convert .ahk to .exe")
3. Pilih icon kustom jika diinginkan
4. Output: file .exe standalone (tidak perlu AHK terinstall)

Atau via command line:
Ahk2Exe.exe /in "trainer.ahk" /out "DaffaTrainer.exe" /icon "icon.ico"
```

### 6. Window Management untuk Game
```autohotkey
; Deteksi window game
GameTitle := "Game Window Title"

; Pastikan game aktif sebelum kirim input
^5:: {
    if WinActive(GameTitle) {
        Send "{F5}"  ; Quick save
        ToolTip "Game Saved!"
        Sleep 1000
        ToolTip
    }
}

; Toggle borderless windowed
^b:: {
    WinSetStyle "-0xC40000", GameTitle  ; Remove title bar
    WinMove 0, 0, A_ScreenWidth, A_ScreenHeight, GameTitle
}
```

## Best Practices
- Hindari penggunaan tombol F1-F12, tilde, dan numpad (keyboard 60%)
- Gunakan kombinasi Ctrl+angka atau Ctrl+huruf sebagai hotkey
- Tambahkan toggle ON/OFF untuk setiap fitur
- Tampilkan status aktif/nonaktif di overlay atau tooltip
- Test di windowed mode dulu sebelum fullscreen
- Tambahkan `^q:: ExitApp` sebagai emergency exit

## Referensi Tools
- **AutoHotkey v2**: Scripting language untuk Windows automation
- **Ahk2Exe**: Compiler AHK ke executable standalone
- **SciTE4AutoHotkey**: IDE khusus untuk penulisan script AHK
- **Window Spy (AU3_Spy)**: Identifikasi class name dan title window
- **AHK Studio**: IDE alternatif dengan auto-complete dan debugger
