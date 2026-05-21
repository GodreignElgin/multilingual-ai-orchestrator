# Multilingual AI Agent

A robust, multilingual AI chat application that responds to users in their own language. Built with a modern tech stack featuring a FastAPI backend, a React/Vite frontend, and orchestrated using LangGraph. 

## Features & Approach

- **Multilingual LLM Generation**: Uses NVIDIA NIM (`meta/llama-3.1-8b-instruct`) via LangChain to seamlessly detect and respond in the user's input language.
- **Resilience & Fallbacks**: Implements a robust 3-attempt exponential backoff retry mechanism. If the primary model fails, the system automatically falls back to a secondary model on NVIDIA NIM (`mistralai/mistral-7b-instruct-v0.3`).
- **Human-In-The-Loop (HITL)**: Utilizes LangGraph's interruption feature. If both the primary model and fallback model fail (e.g., due to an invalid API key), execution pauses and prompts the user via the UI to input a valid NVIDIA API Key to resume.
- **Metrics & Cost Dashboard**: Uses SQLite to automatically log all API interactions, tracking prompt tokens, completion tokens, latency, and estimated cost (assuming $0.0005 per 1k tokens for open models). The dashboard surfaces these metrics and raises a warning if the total cost exceeds a configurable threshold.
- **Audio/Speech Support**: The frontend includes a microphone recording interface to capture spoken audio (ready to be hooked up to a speech-to-text translation model).

## Quickstart

This project strictly uses `uv` for package management. Ensure `uv` and Node.js are installed.

### 1. Start the Backend

Open a terminal and navigate to the backend directory:

```bash
cd backend
uv run uvicorn main:app --host 0.0.0.0 --port 8001
```

### 2. Start the Frontend

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
npm install
npm run dev
```

Visit the provided localhost URL (e.g., `http://localhost:5173`) in your browser to interact with the Multilingual Agent and view the Cost/Metrics Dashboard.
