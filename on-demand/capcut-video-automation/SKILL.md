---
name: capcut-video-automation
description: "Automasi CapCut Desktop Pro Suite via MCP & Python draft bridge: inspeksi timeline, auto-relink missing media, auto-edit montase dinamis, AI Script-to-Video (neural voiceover Edge-TTS + subtitle sync), Beat-Sync auto-cut on music drops, silence removal jump-cuts, dan peluncuran aplikasi."
---

# 🎬 CapCut Desktop Automation & Pro MCP Suite

Modul keahlian otomasi video tingkat lanjut (Advanced Video Engineering) dan integrasi CapCut Desktop dengan ASTRA AI / Antigravity untuk Komandan DAFFA.

## 1. Arsitektur Jembatan CapCut
- **Executable:** `C:\Users\USER\AppData\Local\CapCut\Apps\9.5.0.4050\CapCut.exe`
- **Drafts Root:** `C:\Users\USER\AppData\Local\CapCut\User Data\Projects\com.lveditor.draft`
- **Metadata Induk:** `root_meta_info.json`
- **Protokol:** Model Context Protocol (MCP) JSON-RPC 2.0 via Stdio (`capcut_mcp_server.py`)
- **Engine Core:** `D:\Game\DAFFA_PROJECTS\capcut_bridge.py`

## 2. 13 Senjata & Fitur Tool MCP CapCut
1. `capcut_ping`: Cek status kesiapan CapCut Desktop (terinstall & status proses running).
2. `capcut_get_status`: Telemetri real-time (versi, instance PID aktif, konsumsi RAM, total proyek draft).
3. `capcut_list_drafts`: Daftar seluruh draft proyek CapCut di PC beserta nama, durasi, tanggal modifikasi, thumbnail, dan path.
4. `capcut_inspect_draft`: Analisis mendalam timeline draft (resolusi canvas, rasio, FPS, durasi, layer track video/audio/teks, dan audit deteksi file media yang hilang / broken path).
5. `capcut_fix_missing_media`: Pemindaian otomatis disk (`Downloads`, `Videos`, `D:\Game`, `Desktop`) untuk melacak file media yang hilang dan merelink path ke `draft_content.json` secara otomatis dengan backup `.bak_astra`.
6. `capcut_create_draft`: Pembuatan proyek draft CapCut baru secara instan dengan struktur JSON terverifikasi dan UUID unik.
7. `capcut_add_media`: Injeksi klip video, foto, atau audio (BGM/voiceover) langsung ke timeline draft dengan kalkulasi durasi microsecond.
8. `capcut_add_text`: Penambahan teks, caption, atau subtitel overlay ke timeline draft.
9. `capcut_auto_edit`: **Mesin Auto Edit Montase** — menyusun rangkaian klip mentah, memotong highlight dinamis (misal 2.5s per klip), menyinkronkan musik latar (BGM), mengatur rasio canvas 9:16 (Shorts/Reels) atau 16:9, dan menempelkan teks overlay/subtitel berurutan secara instan.
10. `capcut_script_to_video`: **AI Script-to-Video Generator** — mengubah naskah teks menjadi video utuh di CapCut: menghasilkan neural voiceover alami (Edge-TTS `id-ID-ArdiNeural`/`id-ID-GadisNeural`), membagi kalimat menjadi subtitel tersinkronisasi, memotong klip video agar pas dengan tempo suara, dan mengatur audio ducking musik latar (BGM volume 0.15).
11. `capcut_beat_sync`: **Beat-Synced Auto-Cut** — mendeteksi transien ketukan musik (beat) pada file BGM menggunakan analisis spektral `scipy`, lalu memotong klip video tepat pada ketukan beat lagu (gaya sinematik TikTok/Reels hype).
12. `capcut_silence_cut`: **Silence Removal Jump-Cut** — mendeteksi jeda hening pada video berbicara (talking-head / vlog), lalu memotong bagian hening secara non-destruktif langsung di timeline CapCut tanpa perlu re-encode.
13. `capcut_launch_app`: Peluncuran aplikasi CapCut Desktop langsung dari Antigravity.

## 3. Quick Launcher
- Jalankan `D:\Game\DAFFA_PROJECTS\BUKA_CAPCUT_BRIDGE.bat` untuk kontrol konsol interaktif lengkap menu 1–8.
