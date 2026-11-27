---
name: crewai-hierarchical-crews
description: "Orkestrasi tim agen AI otonom berbasis peran (CrewAI)."
---

# 👥 CrewAI Hierarchical Crews & Role-Based Autonomous Orchestration

Modul keahlian tingkat lanjut untuk mengonfigurasi dan mengoperasikan tim multi-agen AI otonom berbasis peran terstruktur menggunakan framework **CrewAI**. Framework ini mensimulasikan dinamika tim profesional di dunia nyata dengan hierarki kepemimpinan, pembagian peran spesifik (Role, Goal, Backstory), delegasi tugas otomatis, sistem memori berlapis (Short-term, Long-term, Entity memory), dan mode eksekusi sekuensial maupun hierarkis.

---

## ## Deskripsi
CrewAI menyusun agen-agen AI ke dalam struktur "Crew" yang kohesif. Berbeda dengan pendekatan chaining statis, agen dalam CrewAI memiliki otonomi untuk memutuskan apakah mereka dapat menyelesaikan tugas secara mandiri, mendelegasikannya kepada rekan tim yang memiliki keahlian relevan, atau meminta masukan tambahan.

Fitur arsitektural utama:
1. **Hierarchical Process (`Process.hierarchical`)**: Memungkinkan pembentukan manajer otomatis (Manager LLM) yang mengevaluasi tugas, memecahnya menjadi sub-task, mendelegasikan kepada agen bawahan yang tepat, dan meninjau kualitas output sebelum diserahkan ke pengguna.
2. **Layered Memory System**:
   - *Short-Term Memory*: Menggunakan RAG berbasis embedding lokal untuk mempertahankan konteks tugas saat ini.
   - *Long-Term Memory*: Menyimpan riwayat keberhasilan eksekusi tugas masa lalu menggunakan SQLite persisten.
   - *Entity Memory*: Melacak subjek, variabel, dan entitas kunci yang sering disebut dalam interaksi.
3. **Task Delegation & Tool Execution**: Agen dapat saling mengirim pesan internal untuk meminta klarifikasi atau memanfaatkan tools pihak ketiga (search, scraper, code executor, API client).

---

## ## Kapan Menggunakan
- **Analisis Komprehensif & Pembuatan Konten**: Menghasilkan whitepaper teknis, laporan intelijen, atau artikel mendalam melalui kolaborasi Research Analyst, Senior Technical Writer, dan Fact Checker.
- **Pengembangan Perangkat Lunak Kolaboratif**: Arsitektur di mana Product Manager membuat spesifikasi, Software Engineer menulis kode, dan QA Engineer memvalidasi test suite.
- **Workflow Delegasi Kompleks**: Kasus di mana input pengguna terlalu abstrak dan membutuhkan manajer cerdas untuk memecah objektif menjadi tahapan terukur.
- **Audit & Analisis Finansial/Keamanan**: Tim yang memerlukan verifikasi bertingkat sebelum menghasilkan rekomendasi final.

---

## ## Prosedur & Implementasi Kode

### 1. Inisialisasi Agen Berbasis Peran
Definisikan spesialisasi setiap agen dengan kejelasan peran, tujuan, dan backstory mendalam:

```python
import os
from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool, ScrapeWebsiteTool
from langchain_openai import ChatOpenAI

# Konfigurasi LLM Manager & Worker
manager_llm = ChatOpenAI(model="gpt-4o", temperature=0.2)
worker_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1)

# Inisialisasi Tools
search_tool = SerperDevTool()
scrape_tool = ScrapeWebsiteTool()

# 1. Agen Peneliti (Senior Research Analyst)
researcher = Agent(
    role="Senior Market & Tech Analyst",
    goal="Mengidentifikasi terobosan arsitektur AI terbaru dan dampaknya terhadap efisiensi sistem",
    backstory="""Pakar riset teknologi dengan pengalaman 15 tahun dalam analisis infrastruktur AI. 
    Dikenal sangat teliti, skeptis terhadap klaim tanpa benchmark, dan selalu memverifikasi data mentah.""",
    tools=[search_tool, scrape_tool],
    llm=worker_llm,
    verbose=True,
    allow_delegation=False
)

# 2. Agen Penulis Teknis (Lead Technical Architect Writer)
writer = Agent(
    role="Lead Technical Architect Writer",
    goal="Menyusun dokumen teknis yang komprehensif, terstruktur, dan langsung dapat diimplementasikan",
    backstory="""Arsitek sistem senior yang beralih menjadi penulis teknis. Ahli dalam menerjemahkan 
    data riset yang rumit menjadi arsitektur modular, diagram alur, dan panduan kode yang elegan.""",
    tools=[],
    llm=worker_llm,
    verbose=True,
    allow_delegation=False
)
```

### 2. Definisi Tasks & Perakitan Hierarchical Crew
Susun tugas dan delegasikan orkestrasi penuh kepada Manager LLM:

```python
# Definisi Tugas Riset
research_task = Task(
    description="Lakukan riset mendalam tentang tren framework agentic 2025-2026. Fokus pada perbandingan latensi dan konsumsi memori.",
    expected_output="Laporan ringkas berisi 5 temuan utama beserta tabel metrik komparasi.",
    agent=researcher
)

# Definisi Tugas Penulisan
writing_task = Task(
    description="Berdasarkan hasil riset, susun dokumen panduan implementasi untuk Komandan DAFFA.",
    expected_output="Dokumen teknis berformat Markdown lengkap dengan rekomendasi arsitektur produksi.",
    agent=writer
)

# Pembentukan Tim dengan Proses Hierarkis
ai_crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, writing_task],
    process=Process.hierarchical,
    manager_llm=manager_llm,
    memory=True,  # Mengaktifkan memori jangka pendek, panjang, dan entitas
    verbose=True
)

# Eksekusi Crew
inputs = {"topik": "Agentic Multi-Agent Frameworks"}
result = ai_crew.kickoff(inputs=inputs)

print("\n=== HASIL AKHIR CREWAI ===")
print(result)
```

---

## ## Best Practices
1. **Backstory yang Tajam & Anti-Hallucination**: Berikan batasan etika dan skeptisisme pada backstory agen agar tidak menciptakan fakta fiktif. Hindari deskripsi ambigu seperti "Kamu adalah AI yang pintar".
2. **Kekuatan Manager LLM**: Saat menggunakan `Process.hierarchical`, wajib gunakan model berkemampuan penalaran tinggi (misal Claude 3.5 Sonnet atau GPT-4o) sebagai `manager_llm`. Penggunaan model kecil sebagai manajer sering menyebabkan kegagalan routing tugas.
3. **Pembatasan Loop Delegasi**: Atur `max_iter` (misal 15) dan `max_execution_time` pada setiap agen untuk mencegah loop diskusi tanpa akhir antar agen yang saling melempar tanggung jawab.
4. **Optimasi Cache Tooling**: Manfaatkan caching built-in CrewAI pada tools pencarian web agar query identik tidak memboroskan kuota API dan waktu inferensi.
5. **Pemisahan Output Parsial**: Gunakan parameter `output_file="hasil_riset.md"` pada objek Task penting untuk menjamin output parsial tersimpan ke disk meskipun task berikutnya mengalami kegagalan.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [joaomdmoura/crewAI](https://github.com/joaomdmoura/crewAI)
- **Koleksi Tools Resmi:** [crewAIInc/crewAI-tools](https://github.com/crewAIInc/crewAI-tools)
- **Dokumentasi Resmi:** https://docs.crewai.com
- **Pustaka Python:** `pip install crewai crewai-tools`
