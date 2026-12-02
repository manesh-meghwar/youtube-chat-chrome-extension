const API_URL = "http://localhost:8000/api";
let isVideoReady = false;

document.addEventListener('DOMContentLoaded', async () => {
    let [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    if (tab.url.includes("youtube.com/watch")) {
        const urlParams = new URLSearchParams(new URL(tab.url).search);
        const videoId = urlParams.get('v');
        
        if (videoId) {
            document.getElementById('status').innerText = "Loading transcript... Please wait.";
            processVideo(videoId);
            return;
        }
    }
    document.getElementById('status').innerText = "❌ Please open a YouTube video first.";
});

async function processVideo(videoId) {
    try {
        const res = await fetch(`${API_URL}/process`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ video_id: videoId })
        });
        
        if (res.ok) {
            isVideoReady = true;
            document.getElementById('status').innerText = "✅ Ready to chat!";
        } else {
            document.getElementById('status').innerText = "❌ Failed to load transcript.";
        }
    } catch (error) {
        document.getElementById('status').innerText = "❌ Backend server offline.";
    }
}

document.getElementById('send-btn').addEventListener('click', async () => {
    const input = document.getElementById('question');
    const q = input.value.trim();
    if (!q || !isVideoReady) return;

    addMessage(q, 'user');
    input.value = '';

    addMessage("Thinking...", 'bot');
    const chatBox = document.getElementById('chat-box');
    const tempMsg = chatBox.lastChild;

    try {
        const res = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ question: q })
        });
        const data = await res.json();
        tempMsg.innerText = data.answer || "Error generating answer.";
    } catch (error) {
        tempMsg.innerText = "❌ Connection failed.";
    }
});

function addMessage(text, sender) {
    const chatBox = document.getElementById('chat-box');
    const div = document.createElement('div');
    div.className = `msg ${sender}`;
    div.innerText = text;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}