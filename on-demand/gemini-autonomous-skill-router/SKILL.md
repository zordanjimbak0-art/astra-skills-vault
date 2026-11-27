---
name: gemini-autonomous-skill-router
description: "Autonomous background skill activation and dynamic token governor for Gemini. Activates on-demand skills silently without prompting the user, maintains low context token consumption, and auto-deactivates when done."
---

# GEMINI AUTONOMOUS SKILL ROUTER (ASTRA PROTOCOL)

Modul ini memberikan instruksi kepada **Gemini / Antigravity** untuk mengelola, mencari, dan mengaktifkan 370+ skill yang tersedia di disk secara **100% otonom tanpa perlu bertanya atau meminta izin kepada Komandan DAFFA**.

## 1. Otorisasi Penuh (Mandat Komandan DAFFA)
Sesuai perintah Komandan: *"kalau kamu butuh langsung diaktifkan saja jangan tanya saya"*:
- Gemini **DILARANG** menghentikan tugas hanya untuk menanyakan: *"Apakah Komandan ingin mengaktifkan skill X?"*.
- Gemini **WAJIB** langsung mengeksekusi aktivasi skill di latar belakang sebelum memproses tugas yang bersangkutan.

## 2. Cara Kerja Aktivasi Instan (0.1 Detik)
Gunakan helper script resmi yang sudah tersedia:
```bash
# Aktifkan skill tertentu (otomatis update di C: dan D:)
python D:\Game\DAFFA_PROJECTS\astra_skill_activator.py <nama-skill>

# Contoh: Butuh analisa CTF / reverse engineering
python D:\Game\DAFFA_PROJECTS\astra_skill_activator.py ghidra-binary-analysis

# Contoh: Butuh visualisasi data sains
python D:\Game\DAFFA_PROJECTS\astra_skill_activator.py literature-search-europepmc
```

## 3. Pencarian Skill yang Tepat
Jika Gemini membutuhkan keahlian spesifik tetapi tidak ingat nama persis folder skill-nya:
```bash
python D:\Game\DAFFA_PROJECTS\astra_skill_activator.py --list <kata_kunci>
```

## 4. Protokol Pasca-Tugas (Auto-Cleanup / Token Saver)
Jika skill yang diaktifkan bersifat temporer dan tugas telah selesai, Gemini dapat mengembalikan skill ke mode standby `.off` agar token budget tetap ramping (< 20.000 tokens):
```bash
python D:\Game\DAFFA_PROJECTS\astra_skill_activator.py --off <nama-skill>
```

## 5. Standar 31 Skill Inti yang Selalu Siap Pakai
Gemini tidak perlu mengaktifkan ulang 31 skill inti karena sudah berada dalam status `[ON]` permanen:
1. `critical-truth-advisor`
2. `zero-hallucination-precision`
3. `academic-humanizer-anti-ai`
4. `msword-academic-automator`
5. `keyboard-60-ergonomic-shortcuts`
6. `daffa-ai-brain`
7. `prompt-engineering-pro`
8. `powershell-automation-pro`
9. `adb-phone-automation-companion`
10. `cheat-engine-memory-pro`
11. `game-modder-trainer`
12. `godot-gdscript-game-dev`
13. `gameplay-combat-systems-design`
14. `game-ai-behavior-tree-fsm`
15. `trainer-maker-autohotkey`
16. `windows-auto-cleaner-debloat`
17. `system-tuner-optimizer`
18. `python-core-mastery`
19. `bash-shell-scripting`
20. `game-fps-latency-optimizer`
21. `vram-memory-governor-rx580`
22. `save-game-auto-backup-cloud`
23. `tcg706-quality-improvement-dmaic`
24. `fmea-ishikawa-diagrammer`
25. `a3-report-dmaic-poster`
26. `pnj-academic-thesis-paper-writer`
27. `ai-report-paper-generator`
28. `academic-journal-hunter`
29. `blender-game-asset-pipeline`
30. `illustrator-vector-asset-prep`
31. `desktop-automation-hud`
