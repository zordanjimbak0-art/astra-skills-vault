---
name: langgraph-multi-agent
description: "Orkestrasi multi-agen berbasis state machine grafis siklik."
---

# 🕸️ LangGraph Multi-Agent Orchestration & State Machine

Modul keahlian tingkat lanjut untuk merancang, mengimplementasikan, dan mengelola orkestrasi multi-agen otonom menggunakan framework **LangGraph**. Modul ini memanfaatkan pemodelan state machine berbasis grafis siklik (cyclic graph), memungkinkan agen AI melakukan perulangan refleksi (self-reflection loops), percabangan kondisional dinamis, kolaborasi antar spesialis, persistensi status interaksi via checkpointer, dan intervensi manusia (human-in-the-loop).

---

## ## Deskripsi
LangGraph adalah ekstensi inti dari ekosistem LangChain yang mentransformasi eksekusi agen dari model Directed Acyclic Graph (DAG) kaku menjadi State Machine terdistribusi yang mendukung siklus (loops) dan branching non-deterministik.

Fitur arsitektural utama:
1. **State Reducer Pattern**: Menggunakan tipe data `TypedDict` atau model Pydantic dengan operator reducer (`operator.add` atau fungsi kustom) untuk menggabungkan pembaruan pesan atau status antar node tanpa merusak integritas riwayat.
2. **Cyclic Workflows**: Mendukung perulangan iteratif di mana output agen evaluator/reviewer dapat dikirim kembali ke agen pembuat kode atau periset untuk revisi mandiri hingga kondisi terminasi tercapai.
3. **Persistensi Checkpointing**: Kemampuan menyimpan snapshot status graf ke penyimpanan lokal/database (`MemorySaver`, `SqliteSaver`, atau `PostgresSaver`) berdasarkan `thread_id`, memungkinkan resume percakapan, rollback status, dan inspeksi riwayat eksekusi.
4. **Human-in-the-Loop (HITL)**: Penempatan titik interupsi (`interrupt_before` atau `interrupt_after`) sebelum eksekusi aksi berisiko tinggi (misal: penulisan file kritis, eksekusi perintah shell, atau transaksi finansial).

---

## ## Kapan Menggunakan
- **Reflective Coding & Bug Fixing**: Alur kerja di mana Coder Agent menulis kode, Tester Agent menjalankannya, dan Reviewer Agent menganalisis kesalahan sebelum memutuskan apakah harus looping kembali atau menyelesaikan tugas.
- **Riset Kolaboratif Multi-Spesialis**: Koordinasi antara Supervisor Agent, Web Search Agent, Data Extraction Agent, dan Report Synthesizer Agent.
- **Intervensi Persetujuan Manual**: Skenario yang mewajibkan Komandan DAFFA memvalidasi atau memodifikasi payload sebelum aksi destruktif dieksekusi oleh tools.
- **Sistem Agentic Stateful Jangka Panjang**: Aplikasi yang membutuhkan pelestarian konteks lintas sesi pengguna dengan mekanisme time-travel debugging.

---

## ## Prosedur & Implementasi Kode

### 1. Definisi Agent State & Nodes
Definisikan struktur state global yang akan dibagikan ke seluruh node dalam graf:

```python
from typing import Annotated, TypedDict, Literal
import operator
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

# 1. Definisikan AgentState dengan list pesan yang diappend secara inkremental
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    next_step: str
    iteration_count: int

# 2. Definisikan node spesialis
def researcher_node(state: AgentState):
    messages = state["messages"]
    # Logika eksekusi LLM riset
    response = AIMessage(content="[Researcher]: Menemukan data teknis terkait arsitektur.")
    return {"messages": [response], "iteration_count": state.get("iteration_count", 0) + 1}

def reviewer_node(state: AgentState):
    messages = state["messages"]
    # Evaluasi kualitas hasil riset
    iteration = state.get("iteration_count", 0)
    if iteration < 2:
        decision = "retry"
        feedback = AIMessage(content="[Reviewer]: Data kurang mendalam, lakukan riset tambahan.")
    else:
        decision = "finalize"
        feedback = AIMessage(content="[Reviewer]: Hasil riset disetujui untuk sintesis akhir.")
    return {"messages": [feedback], "next_step": decision}

# 3. Fungsi Router Kondisional
def route_evaluation(state: AgentState) -> Literal["researcher", "__end__"]:
    if state.get("next_step") == "retry":
        return "researcher"
    return "__end__"
```

### 2. Kompilasi Graf dengan Checkpointer & Interupsi
Bangun graf, hubungkan node dan edge, lalu kompilasi dengan kontrol status:

```python
# Inisialisasi StateGraph
workflow = StateGraph(AgentState)

# Daftarkan Nodes
workflow.add_node("researcher", researcher_node)
workflow.add_node("reviewer", reviewer_node)

# Konfigurasi Alur Edge
workflow.add_edge(START, "researcher")
workflow.add_edge("researcher", "reviewer")
workflow.add_conditional_edges(
    "reviewer",
    route_evaluation,
    {
        "researcher": "researcher",
        "__end__": END
    }
)

# Pasang Checkpointer untuk persistensi state
checkpointer = MemorySaver()
app = workflow.compile(
    checkpointer=checkpointer,
    interrupt_before=["reviewer"]  # Titik Human-in-the-loop jika diperlukan
)

# Eksekusi dengan thread context
config = {"configurable": {"thread_id": "session-daffa-001"}}
initial_input = {"messages": [HumanMessage(content="Riset framework AI agentic 2026.")], "iteration_count": 0}

for event in app.stream(initial_input, config=config):
    for node_name, state_update in event.items():
        print(f"--- Selesai Node: {node_name} ---")
        print(state_update)
```

---

## ## Best Practices
1. **Immutability pada Reducer State**: Jangan pernah memodifikasi in-place struktur state mutable di dalam node function; selalu kembalikan dictionary update yang akan digabungkan oleh reducer operator.
2. **Kondisi Terminasi Eksplisit**: Selalu sediakan pembatas `max_iterations` pada state untuk menghindari infinite loop saat agen evaluator terus-menerus menolak hasil kerja.
3. **Granular Human-in-the-loop**: Gunakan `interrupt_before` secara selektif hanya pada node yang memanggil fungsi destruktif (misal `write_to_file` atau API bermuatan finansial) agar tidak menghambat otonomi workflow non-kritis.
4. **Isolasi Logika Agen**: Pastikan setiap node hanya bertanggung jawab atas satu peran domain spesifik. Gunakan router node atau supervisor pattern jika jumlah agen melebihi 4 spesialis.
5. **Observabilitas & Tracing**: Integrasikan LangSmith atau OpenTelemetry tracer untuk memvisualisasikan perjalanan token, latensi node, dan payload state pada setiap step.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph)
- **Ekosistem Pendukung:** [langchain-ai/langsmith-sdk](https://github.com/langchain-ai/langsmith-sdk)
- **Dokumentasi Resmi:** https://langchain-ai.github.io/langgraph/
- **Pustaka Python:** `pip install langgraph langchain-core langchain-openai`
