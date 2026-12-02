# 🎥 YouTube Chat Copilot (Groq + LangChain + Chrome Extension)

An advanced AI Chrome Extension that allows you to chat with any YouTube video in real-time. Built with a FastAPI backend, LangChain for RAG, FAISS for vector storage, and Groq (Llama 3) for ultra-fast inference.

## 🚀 Features
- **Real-time YouTube Transcript Extraction:** Instantly pulls captions from any video.
- **Blazing Fast AI:** Uses Groq API for near-instant answers.
- **RAG Architecture:** Uses local HuggingFace embeddings and FAISS to search the transcript.
- **Chrome Extension UI:** A seamless popup interface that doesn't disturb your video watching experience.

## 🛠️ Tech Stack
- **Frontend:** HTML, CSS, JavaScript (Chrome Extension Manifest V3)
- **Backend:** Python, FastAPI
- **AI/ML:** LangChain, Groq (Llama 3), HuggingFace, FAISS

## ⚙️ How to Run Locally

### 1. Start the Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
pip install -r requirements.txt
# Add your GROQ_API_KEY to a .env file
uvicorn main:app --reload