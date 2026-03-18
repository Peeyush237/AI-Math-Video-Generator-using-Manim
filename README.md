<div align="center">

# 🎬 TheoremExplain

**AI-Powered Math Video Generator — Upload a PDF, Get an Animated Explainer Video**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![Manim](https://img.shields.io/badge/Manim-CE%200.18.1-FFD700)](https://www.manim.community)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

*Upload any math paper PDF → AI reads it, searches the web, builds a complete understanding → Generates a narrated Manim animation video*

</div>

---

## 📌 What is TheoremExplain?

TheoremExplain is a **multi-agent AI pipeline** that transforms mathematical research paper PDFs into short, narrated explainer videos — like a 3Blue1Brown video generated on-the-fly.

It uses a team of **4 specialized AI agents** orchestrated by LangGraph, each responsible for one step of the video creation process.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A["📄 PDF Upload"] --> B["📚 Librarian Agent"]
    B --> C["✍️ Screenwriter Agent"]
    C --> D["💻 Manim Coder Agent"]
    D --> E["🎬 Director Agent"]
    E --> F["🎥 Final Video"]

    style A fill:#4A90D9,color:#fff
    style B fill:#F5A623,color:#fff
    style C fill:#7B68EE,color:#fff
    style D fill:#50C878,color:#fff
    style E fill:#FF6B6B,color:#fff
    style F fill:#4A90D9,color:#fff
```

### Agent Pipeline (Detailed Flow)

```mermaid
flowchart TD
    PDF["📄 User Uploads PDF"] --> EXTRACT["Extract Full Text<br/>(PyMuPDF4LLM)"]
    EXTRACT --> IDENTIFY["LLM Identifies Core Concept<br/>(Groq — Llama 3.3 70B)"]
    IDENTIFY --> SEARCH["Web Search for Formulas<br/>(DuckDuckGo)"]
    SEARCH --> PROFILE["Generate Comprehensive<br/>Theorem Profile<br/>(LLM Internal Knowledge<br/>+ PDF + Web)"]
    PROFILE --> SCRIPT["Generate Video Script<br/>(Scene-by-Scene JSON)"]
    SCRIPT --> CODE["Generate Manim Python Code<br/>(Animation)"]
    CODE --> RENDER{"Manim Renders<br/>Successfully?"}
    RENDER -->|Yes| AUDIO["Generate TTS Audio<br/>(gTTS)"]
    RENDER -->|No| RETRY["Feed Error Back to LLM<br/>(Up to 3 retries)"]
    RETRY --> CODE
    AUDIO --> MERGE["Merge Video + Audio<br/>(MoviePy)"]
    MERGE --> FINAL["🎥 Final .mp4 Video"]

    style PDF fill:#4A90D9,color:#fff
    style FINAL fill:#50C878,color:#fff
    style RETRY fill:#FF6B6B,color:#fff
```

---

## 🤖 The 4 AI Agents

| # | Agent | Role | Input | Output | Powered By |
|---|-------|------|-------|--------|------------|
| 1 | **📚 Librarian** | Reads PDF, searches web, builds complete understanding | Raw PDF | Comprehensive Theorem Profile | Groq LLM + DuckDuckGo |
| 2 | **✍️ Screenwriter** | Converts profile into a teaching script | Theorem Profile | Scene-by-scene JSON script | Groq LLM |
| 3 | **💻 Manim Coder** | Translates script into animation code | JSON Script | Python Manim code | Groq LLM + Manim CE |
| 4 | **🎬 Director** | Generates audio, merges with video | Silent video + script | Final narrated .mp4 | gTTS + MoviePy |

### Why 4 Agents Instead of 1?

Each agent is a **specialist** with a focused prompt. This produces dramatically better results than asking one LLM to do everything at once — the same way a film crew has a researcher, scriptwriter, animator, and editor.

---

## 🧠 Key Innovation: Hybrid Knowledge Extraction

Traditional RAG (chunk → embed → search) **loses context** and **misses formulas** that the PDF assumes the reader already knows.

TheoremExplain uses a **3-source knowledge fusion** approach:

| Source | What It Provides | Why It's Needed |
|--------|-----------------|-----------------|
| **📄 PDF Text** | The specific topic, notation, and context | Identifies *what* to explain |
| **🌐 Web Search** | Canonical definitions from Wikipedia/MathWorld | Fills gaps the PDF skipped |
| **🧠 LLM Knowledge** | Complete formulas, proofs, and intuitive examples | Guarantees mathematical rigor |

This ensures **every video is mathematically complete**, even if the source PDF is incomplete or assumes prior knowledge.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | FastAPI + LangGraph | API server + agent orchestration |
| **LLM** | Groq (Llama 3.3 70B) | Script generation, code generation, knowledge extraction |
| **Web Search** | DuckDuckGo Search | Augment PDF with web knowledge (no API key needed) |
| **PDF Parsing** | PyMuPDF4LLM | PDF → Markdown conversion |
| **Animation** | Manim Community 0.18.1 | Mathematical animation engine (used by 3Blue1Brown) |
| **TTS** | gTTS | Text-to-Speech narration |
| **Video Assembly** | MoviePy 1.0.3 | Audio + video merging |
| **Frontend** | React + Vite + TailwindCSS | Upload UI + video player |
| **Containerization** | Docker + Docker Compose | Optional sandboxed execution |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- [Manim CE 0.18.1](https://docs.manim.community/en/stable/installation.html) (requires FFmpeg + LaTeX)
- A free [Groq API key](https://console.groq.com)

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:

```env
GROQ_API_KEY=gsk_your_key_here
RENDER_MODE=local
FRONTEND_ORIGIN=http://localhost:3000
```

> **Note:** If `manim` is not on your PATH, also set:
> ```env
> MANIM_BIN=C:\path\to\manim.exe
> ```

### 3. Start Backend

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

### 5. Open & Use

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| API Docs | http://localhost:8000/docs |

Upload any math PDF and watch the magic! ✨

---

## 🐳 Docker Setup (Optional)

For containerized execution with sandboxed Manim rendering:

```bash
# Build the Manim sandbox image
docker build -t theoremexplain_manim ./manim_sandbox/

# Start everything
docker compose up --build
```

---

## 📁 Project Structure

```
theoremexplain/
├── backend/
│   ├── agents/
│   │   ├── librarian.py        # PDF reader + web search + knowledge extraction
│   │   ├── screenwriter.py     # Script generator
│   │   ├── manim_coder.py      # Animation code generator
│   │   └── director.py         # Audio + video assembly
│   ├── prompts/
│   │   ├── screenwriter.txt    # Screenwriter system prompt
│   │   └── manim_coder.txt     # Manim coder system prompt
│   ├── docker_runner.py        # Manim subprocess execution
│   ├── graph.py                # LangGraph pipeline definition
│   ├── state.py                # Pipeline state schema
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # React + Vite + TailwindCSS
├── manim_sandbox/
│   └── Dockerfile              # Sandboxed Manim container
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/generate-video/` | Upload a PDF and start video generation |
| `GET` | `/status/{job_id}` | Check job status |
| `GET` | `/video/{job_id}` | Download the generated video |
| `GET` | `/logs/{job_id}` | View pipeline debug logs |
| `GET` | `/health` | Health check |

---

## 🔧 Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | ✅ Yes | — | Free API key from [Groq Console](https://console.groq.com) |
| `RENDER_MODE` | No | `local` | `local` or `docker` |
| `FRONTEND_ORIGIN` | No | `http://localhost:3000` | CORS origin for frontend |
| `MANIM_BIN` | No | `manim` | Path to manim executable |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | LLM model to use |

---

## 📝 How It Works (Step by Step)

1. **Upload** — User uploads a math PDF via the React frontend.
2. **Extract** — The Librarian extracts full text using PyMuPDF4LLM.
3. **Identify** — Groq LLM identifies the core mathematical concept.
4. **Search** — DuckDuckGo searches for the theorem's canonical definition and formulas.
5. **Synthesize** — Groq merges PDF + Web + its own knowledge into a Comprehensive Theorem Profile.
6. **Script** — The Screenwriter creates a 3-5 scene teaching script (JSON).
7. **Code** — The Manim Coder translates the script into Python animation code.
8. **Render** — Manim executes the code and produces a silent `.mp4`.
9. **Narrate** — gTTS converts the script narrations into speech audio.
10. **Assemble** — MoviePy merges the video and audio into the final output.

---

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a pull request.

---

## 📄 License

This project is licensed under the MIT License.
