# 🧠 Governed AI Memory OS

[![Local-First](https://img.shields.io/badge/Local--First-100%25-green.svg)](#)
[![Agentic](https://img.shields.io/badge/Agentic-Multi--Agent-blue.svg)](#)
[![Privacy](https://img.shields.io/badge/Privacy-Enterprise--Grade-red.svg)](#)

An autonomous, local-first intelligence system featuring **Self-Evolving Memory**, **Hallucination-Aware Reasoning**, and **Enterprise Governance**. Built to be a private "Digital Brain" for your organization.

---

## 🚀 Key Features

### 🧬 Self-Evolving Agentic Loop
*   **Recursive Learning**: The agent automatically learns from its own history. It retrieves successful past reasoning chains (Episodic Memory) to improve current task execution.
*   **Multi-Agent Orchestra**: Orchestrates a team of Planner, Retriever, Executor, and Evaluator agents using **LangGraph**.

### 🧠 Hybrid Memory System
*   **Semantic Memory**: High-dimensional vector search using ChromaDB for document retrieval.
*   **Procedural Graph Memory**: A local-first Knowledge Graph (SQLite/Neo4j) that tracks logical relationships between entities.
*   **Episodic Memory**: Stores long-term experiences and successes to enable "wisdom" over time.

### 🛡️ Enterprise Governance & Safety
*   **Hallucination Checker**: Fact-checks every output against source context, providing a "Hallucination Score."
*   **Policy Engine**: Enforces security rules (PII blocking, secret detection) via externalized `settings.yaml`.
*   **Self-Healing**: Automatically retries and corrects answers that fail governance or factual checks.

### 🌐 Multi-Modal & Web Intelligence
*   **Document Processor**: Extract intelligence from PDFs and Images locally.
*   **Web Extraction**: Live URL scraping to ground internal data with real-world context.

---

## 🛠️ Technology Stack
*   **Core**: Python 3.10+, FastAPI
*   **Orchestration**: LangGraph, LangChain
*   **Models**: Ollama (Phi-3, Llama-3, etc.)
*   **Databases**: ChromaDB (Vector), SQLite (Relational/Graph), Redis (Optional)
*   **UI**: Streamlit (Premium Glassmorphism Design)

---

## 📦 Installation & Setup

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/jinhoo007/governed-ai-memory-os.git
    cd governed-ai-memory-os
    ```

2.  **Run the Setup Script**:
    ```powershell
    ./scripts/setup.ps1
    ```

3.  **Install Ollama**:
    Ensure [Ollama](https://ollama.com/) is installed and running with your desired models.

---

## 🚀 Launching the OS

Simply run the master orchestration script:
```powershell
python run_all.py
```
This will launch both the **FastAPI Backend** and the **Streamlit Dashboard** simultaneously.

---

## ⚙️ Configuration
Modify `config/settings.yaml` to update:
*   Model Profiles (LITE, PRO, ENTERPRISE)
*   Security Patterns
*   Hardware Settings

---

## 🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📄 License
MIT License - See [LICENSE](LICENSE) for details.

Developed with ❤️ by **jinhoo007** (Srinivas Yarlagadda)
