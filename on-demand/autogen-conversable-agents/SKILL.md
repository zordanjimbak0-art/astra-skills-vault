---
name: autogen-conversable-agents
description: "Arsitektur agen multi-percakapan Microsoft AutoGen."
---

# 🤖 Microsoft AutoGen Conversable Agents & GroupChat Architecture

Modul keahlian tingkat lanjut untuk menguasai platform orkestrasi multi-agen **Microsoft AutoGen** (AutoGen 0.2/0.4+ AgentChat). Modul ini berfokus pada pembangunan sistem agen yang dapat berkomunikasi satu sama lain melalui pertukaran pesan dinamis, eksekusi kode di lingkungan terisolasi (sandboxed code execution), manajemen diskusi grup via `GroupChatManager`, serta orkestrasi berbasis event untuk menyelesaikan tugas pemrograman dan analitik data tingkat tinggi.

---

## ## Deskripsi
Microsoft AutoGen memperkenalkan paradigma di mana agen AI adalah entitas percakapan (`ConversableAgent`) yang dapat mengirim, menerima, dan memproses pesan dari agen lain maupun manusia. Fondasi terkuat AutoGen terletak pada integrasi native antara kemampuan penalaran LLM dan eksekusi kode interpreter secara iteratif.

Fitur arsitektural utama:
1. **ConversableAgent Abstraction**: Entitas dasar yang dapat dikonfigurasi sebagai asisten berbasis LLM (`AssistantAgent`) atau proksi interaksi manusia/eksekutor kode (`UserProxyAgent`).
2. **Code Execution Sandboxing**: Kemampuan otomatis untuk mengekstrak blok kode (Python/Bash) dari pesan teks, mengeksekusinya di dalam lingkungan Docker terisolasi atau direktori kerja lokal, dan mengembalikan `stdout`/`stderr` ke dalam percakapan sebagai umpan balik untuk agen pembuat kode.
3. **GroupChat & GroupChatManager**: Pengaturan orkestrasi ruang obrolan multi-agen di mana `GroupChatManager` bertindak sebagai moderator yang memilih giliran berbicara (`speaker_selection_method`) berdasarkan analisis konteks atau aturan transisi state graf.
4. **Human-in-the-Loop Integration**: Opsi intervensi fleksibel (`human_input_mode="ALWAYS"`, `"TERMINATE"`, atau `"NEVER"`), memungkinkan supervisi real-time oleh operator.

---

## ## Kapan Menggunakan
- **Siklus Pemrograman Mandiri (Self-Healing Code)**: Asisten menulis script, UserProxy mengeksekusinya, mendeteksi error traceback, dan asisten secara otomatis merevisi script sampai berhasil tanpa intervensi manual.
- **Analisis Data & Eksplorasi Statistik**: Mengunduh dataset, membersihkan data, menjalankan regresi/machine learning, dan memplot visualisasi grafik secara otomatis.
- **Simulasi Debat & Verifikasi Multiperspektif**: Melibatkan agen dengan persona berlawanan (misal: Red Team vs. Blue Team atau Optimis vs. Skeptis) untuk membedah celah keamanan atau kelayakan ide.
- **Workflow Interaktif Human-AI**: Sistem di mana AI menangani riset komputasi berat dan meminta persetujuan manusia hanya sebelum commit akhir.

---

## ## Prosedur & Implementasi Kode

### 1. Konfigurasi Agen dan Sandboxing Eksekusi Kode
Konfigurasikan `AssistantAgent` sebagai programmer dan `UserProxyAgent` sebagai eksekutor lingkungan:

```python
import autogen

# 1. Konfigurasi LLM dengan caching untuk efisiensi biaya
llm_config = {
    "config_list": [
        {
            "model": "gpt-4o",
            "api_key": "YOUR_OPENAI_API_KEY",
        }
    ],
    "temperature": 0.1,
    "cache_seed": 42  # Caching respon API untuk pengujian berulang
}

# 2. Inisialisasi UserProxyAgent (Eksekutor Kode)
user_proxy = autogen.UserProxyAgent(
    name="Admin_Executor",
    system_message="Eksekutor kode dan verifikator hasil. Laporkan output terminal dan status eksekusi secara transparan.",
    code_execution_config={
        "work_dir": "coding_workspace",
        "use_docker": False,  # Gunakan True di lingkungan produksi untuk keamanan sandbox
    },
    human_input_mode="NEVER",  # Otonom tanpa interupsi terminal kecuali ada kata TERMINATE
    max_consecutive_auto_reply=8,
    is_termination_msg=lambda x: x.get("content", "").rstrip().endswith("TERMINATE"),
)

# 3. Inisialisasi AssistantAgent (AI Programmer)
coder = autogen.AssistantAgent(
    name="Senior_Python_Dev",
    system_message="""Kamu adalah Senior Python Developer. Tulis script Python yang rapi dan modular di dalam blok ```python. 
    Jika eksekutor melaporkan error traceback, perbaiki kode segera.
    Jika tugas telah selesai dengan verifikasi sukses, tulis 'TERMINATE' di akhir responmu.""",
    llm_config=llm_config,
)
```

### 2. Orkestrasi Multi-Agen dengan GroupChatManager
Bentuk grup diskusi yang melibatkan agen reviewer untuk menjaga kualitas kode:

```python
# Agen Reviewer Kualitas & Keamanan
qa_reviewer = autogen.AssistantAgent(
    name="Code_Auditor",
    system_message="""Auditor keamanan kode. Periksa apakah kode memiliki celah keamanan, 
    efisiensi memori buruk, atau dependensi usang sebelum dieksekusi oleh eksekutor.""",
    llm_config=llm_config,
)

# Pembentukan GroupChat
groupchat = autogen.GroupChat(
    agents=[user_proxy, coder, qa_reviewer],
    messages=[],
    max_round=12,
    speaker_selection_method="auto"  # LLM Manager memutuskan siapa yang merespons berikutnya
)

# Manager Orkestrator
manager = autogen.GroupChatManager(
    groupchat=groupchat,
    llm_config=llm_config
)

# Memulai Alur Kerja
task_prompt = """Buat script Python untuk menghitung benchmark throughput komputasi matriks NumPy 
pada array 4000x4000 dan simpan hasil visualisasi perbandingannya sebagai 'benchmark.png'."""

user_proxy.initiate_chat(
    manager,
    message=task_prompt
)
```

---

## ## Best Practices
1. **Wajib Isolasi Docker di Server Publik**: Selalu aktifkan `use_docker=True` pada `code_execution_config` saat menjalankan AutoGen di server cloud atau multi-tenant untuk menghindari eksekusi perintah shell berbahaya (`rm -rf` atau akses token env).
2. **Kondisi Terminasi yang Kuat**: Buat fungsi `is_termination_msg` yang spesifik dan batasi `max_consecutive_auto_reply` agar percakapan tidak terjebak dalam perdebatan tak terbatas antara dua bot.
3. **Pemanfaatan DiskCache**: Pertahankan `cache_seed` selama pengembangan prompt awal untuk menghemat ratusan ribu token API saat melakukan debugging alur percakapan.
4. **Minimalkan Konteks GroupChat**: Bersihkan riwayat percakapan secara berkala jika tugas membutuhkan banyak putaran percakapan, atau gunakan AutoGen v0.4+ dengan context compression agent.
5. **System Message Eksplisit**: Tentukan peran masing-masing agen dengan tegas; jangan biarkan agen reviewer mencoba menulis kode, dan jangan biarkan coder mengevaluasi dirinya sendiri tanpa pengujian.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [microsoft/autogen](https://github.com/microsoft/autogen)
- **Ekosistem Baru (v0.4+):** [microsoft/autogen-core](https://github.com/microsoft/autogen)
- **Dokumentasi Resmi:** https://microsoft.github.io/autogen/
- **Pustaka Python:** `pip install pyautogen autogen-agentchat`
