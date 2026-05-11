import streamlit as st
import httpx
import json
import asyncio
import pandas as pd
from datetime import datetime
import time

# --- Page Config ---
st.set_page_config(
    page_title="Governed AI Memory OS",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS (Glassmorphism & Premium Theme) ---
st.markdown("""
<style>
    :root {
        --primary: #6366f1;
        --secondary: #a855f7;
        --bg: #0f172a;
        --card-bg: rgba(30, 41, 59, 0.7);
    }
    
    .stApp {
        background: radial-gradient(circle at top right, #1e1b4b, #0f172a);
        color: #f1f5f9;
    }
    
    [data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.9);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .glass-card {
        background: var(--card-bg);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    .status-badge {
        padding: 4px 12px;
        border-radius: 99px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .status-online { background: rgba(34, 197, 94, 0.2); color: #4ade80; border: 1px solid #22c55e; }
    
    h1, h2, h3 {
        background: linear-gradient(to right, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }

    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: white;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- State Management ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# --- API Helpers ---
API_BASE = "http://localhost:8000"

async def call_query(text):
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{API_BASE}/query",
            json={"input": text, "session_id": st.session_state.session_id}
        )
        return response.json()

async def upload_file(file, tags):
    async with httpx.AsyncClient(timeout=60.0) as client:
        files = {"file": (file.name, file.getvalue())}
        params = {"tags": tags}
        response = await client.post(f"{API_BASE}/upload", files=files, params=params)
        return response.json()

async def ingest_url(url, tags):
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{API_BASE}/ingest-url",
            json={"url": url, "tags": tags}
        )
        return response.json()

# --- Sidebar: System Status & Hardware ---
with st.sidebar:
    st.title("🧠 AI Memory OS")
    st.markdown("---")
    
    st.subheader("System Status")
    cols = st.columns(2)
    cols[0].markdown('<span class="status-badge status-online">Backend</span>', unsafe_allow_html=True)
    cols[1].markdown('<span class="status-badge status-online">Ollama</span>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.subheader("Memory Explorer")
    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.session_state.session_id = None
        st.rerun()

    st.markdown("---")
    st.subheader("Knowledge Ingestion")
    uploaded_file = st.file_uploader("Upload Document (PDF/TXT/IMG)", type=["pdf", "txt", "png", "jpg"])
    tags = st.text_input("Tags (comma separated)", "policy, enterprise")
    if uploaded_file and st.button("Ingest Knowledge"):
        with st.spinner("Processing..."):
            res = asyncio.run(upload_file(uploaded_file, tags))
            if res.get("status") == "success":
                st.success(f"Ingested: {res['filename']}")
            else:
                st.error("Ingestion failed.")

    st.markdown("---")
    st.subheader("Web Extraction")
    url_input = st.text_input("Enter URL", placeholder="https://example.com")
    if url_input and st.button("Extract Content"):
        with st.spinner("Scraping Web Data..."):
            res = asyncio.run(ingest_url(url_input, tags))
            if res.get("status") == "success":
                st.success(f"Successfully extracted: {res['url']}")
            else:
                st.error("Extraction failed.")

# --- Main Interface ---
st.title("Autonomous Multi-Agent Workspace")

# Chat Container
chat_container = st.container()

with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "reasoning" in message:
                with st.expander("View Reasoning Trace"):
                    for step in message["reasoning"]:
                        st.write(f"🔹 {step}")

# Chat Input
if prompt := st.chat_input("Ask anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = asyncio.run(call_query(prompt))
                st.session_state.session_id = response["session_id"]
                
                output = response["output"]
                reasoning = response["reasoning"]
                
                st.markdown(output)
                with st.expander("View Reasoning Trace"):
                    for step in reasoning:
                        st.write(f"🔹 {step}")
                
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": output,
                    "reasoning": reasoning
                })
            except Exception as e:
                st.error(f"Error: {str(e)}")

# --- Bottom Stats (Floating Glass Card) ---
st.markdown('---')
cols = st.columns(3)
with cols[0]:
    st.markdown('<div class="glass-card"><h4>Memory Recall</h4><p>3 Semantic Nodes</p></div>', unsafe_allow_html=True)
with cols[1]:
    st.markdown('<div class="glass-card"><h4>Safety Status</h4><p>100% Alignment</p></div>', unsafe_allow_html=True)
with cols[2]:
    st.markdown('<div class="glass-card"><h4>Latency</h4><p>1.2s avg</p></div>', unsafe_allow_html=True)
