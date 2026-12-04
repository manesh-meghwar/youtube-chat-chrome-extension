# 🎥 YouTube Chat Copilot (Groq + FastAPI + Chrome Extension)

An advanced, full-stack AI application that allows users to chat with any YouTube video in real-time. Built with a **FastAPI** backend, **LangChain** for Retrieval-Augmented Generation (RAG), **FAISS** for vector storage, and **Groq** for ultra-fast inference. The frontend is a seamless **Chrome Extension** (Manifest V3).

![YouTube Chat Copilot Demo](screenshoots/Screenshot1.png)
![YouTube Chat Copilot Demo](screenshoots/Screenshot2.png)
![YouTube Chat Copilot Demo](screenshoots/Screenshot3.png)
![YouTube Chat Copilot Demo](screenshoots/Screenshot4.png)

*(Replace the link above with a screenshot of your working extension)*

---

## 🚀 Key Features

*   **Real-time Transcript Extraction:** Instantly pulls captions directly from YouTube (supports English, Hindi, and Urdu).
*   **Blazing Fast AI:** Utilizes the **Groq API (`openai/gpt-oss-120b`)** for near-instant, highly accurate LLM responses.
*   **Advanced RAG Architecture:** Implements local **HuggingFace** embeddings (`all-MiniLM-L6-v2`) and **FAISS** vector search to chunk and retrieve context without external embedding costs.
*   **Seamless Chrome Extension UI:** A clean, modern popup interface that sits in your browser toolbar, allowing you to chat without leaving the video page.
*   **Anti-Hallucination Prompting:** Strict prompt engineering ensures the AI answers *only* using the video transcript context.

---

## 🛠️ Tech Stack

*   **Frontend:** HTML, CSS, JavaScript (Chrome Extension Manifest V3)
*   **Backend:** Python, FastAPI, Uvicorn, Pydantic
*   **AI/ML:** LangChain, Groq (GPT-OSS-120B), HuggingFace, FAISS
*   **Tools:** `youtube-transcript-api`, `python-dotenv`

---

## 📂 Project Structure

```text
youtube-chat-chrome-extension/
│
├── backend/
│   ├── main.py               # FastAPI server & RAG logic
│   ├── requirements.txt      # Python dependencies
│   ├── .env                  # API keys (Not tracked by Git)
│   └── .venv/                # Virtual environment (Not tracked by Git)
│
├── extension/
│   ├── manifest.json         # Extension configuration
│   ├── popup.html            # UI layout and styling
│   ├── popup.js              # Frontend logic & API calls
│   └── icon.png              # Extension icon
│
├── .gitignore                # Git ignore rules
└── README.md                 # Project documentation