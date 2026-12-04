const API_URL = "http://localhost:8000/api";
let isVideoReady = false;
let currentVideoId = null;

document.addEventListener('DOMContentLoaded', async () => {
    let [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    if (tab.url.includes("youtube.com/watch")) {
        const urlParams = new URLSearchParams(new URL(tab.url).search);
        currentVideoId = urlParams.get('v');
        
        if (currentVideoId) {
            document.getElementById('status').innerText = "Loading transcript... Please wait.";
            processVideo(currentVideoId);
            return;
        }
    }
    document.getElementById('status').innerText = "❌ Please open a YouTube video first.";
    document.getElementById('status').style.color = "red";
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
            document.getElementById('status').style.color = "green";
        } else {
            document.getElementById('status').innerText = "❌ Failed to load transcript.";
            document.getElementById('status').style.color = "red";
        }
    } catch (error) {
        document.getElementById('status').innerText = "❌ Backend server offline.";
        document.getElementById('status').style.color = "red";
    }
}

// 1. Send on Button Click
document.getElementById('send-btn').addEventListener('click', sendMessage);

// 2. Send on Enter Key Press
document.getElementById('question').addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

// 3. Clear Chat Button (Acts like the X)
document.getElementById('clear-btn').addEventListener('click', () => {
    document.getElementById('chat-box').innerHTML = '';
    if (currentVideoId) processVideo(currentVideoId); // Reload the video context
});

async function sendMessage() {
    const input = document.getElementById('question');
    const q = input.value.trim();
    
    if (!q) return;
    if (!isVideoReady) {
        addMessage("Please wait for the video to load or open a valid YouTube video.", 'bot');
        return;
    }

    addMessage(q, 'user');
    input.value = '';

    const tempMsg = addMessage("Thinking...", 'bot');

    try {
        const res = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ question: q })
        });
        const data = await res.json();
        tempMsg.innerText = data.answer || "Error generating answer.";
    } catch (error) {
        tempMsg.innerText = "❌ Connection failed. Is the backend running?";
    }
}

function addMessage(text, sender) {
    const chatBox = document.getElementById('chat-box');
    const div = document.createElement('div');
    div.className = `msg ${sender}`;
    div.innerText = text;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
    return div; // Return the element so we can edit it later
}