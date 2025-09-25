import os
import json
import re
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import requests
from config import *

# Flask setup
app = Flask(__name__)
CORS(app)

# Global variables
chat_history = []
document_chunks = []
chunk_metadata = []

class UltraSimpleRAG:
    def __init__(self):
        self.document_chunks = []
        self.chunk_metadata = []
        
    def load_documents(self):
        """Load and process OwlVest documents"""
        print("📚 Loading OwlVest documents...")
        
        data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        files = [
            "owlvest_master_data.txt",
            "clean_whitepaper.txt", 
            "clean_pic_data.txt",
            "website_data.txt"
        ]
        
        all_text = ""
        for file_name in files:
            file_path = os.path.join(data_path, file_name)
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()
                    all_text += f"\n\n--- {file_name} ---\n\n{content}"
                    print(f"✅ Loaded {file_name} ({len(content)} characters)")
            except Exception as e:
                print(f"⚠️ Error loading {file_name}: {e}")
        
        return all_text
    
    def split_text_into_chunks(self, text, chunk_size=1000, overlap=200):
        """Split text into overlapping chunks"""
        print("✂️ Splitting text into chunks...")
        
        # Clean the text
        text = re.sub(r'\s+', ' ', text).strip()
        
        chunks = []
        metadata = []
        
        # Simple sentence-based splitting
        sentences = re.split(r'[.!?]+', text)
        current_chunk = ""
        chunk_count = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # If adding this sentence would exceed chunk size
            if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                metadata.append({
                    "chunk_id": chunk_count,
                    "length": len(current_chunk),
                    "type": "owlvest_data"
                })
                chunk_count += 1
                
                # Start new chunk with overlap
                overlap_text = current_chunk[-overlap:] if overlap > 0 else ""
                current_chunk = overlap_text + " " + sentence
            else:
                current_chunk += " " + sentence
        
        # Add the last chunk
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
            metadata.append({
                "chunk_id": chunk_count,
                "length": len(current_chunk),
                "type": "owlvest_data"
            })
        
        print(f"✅ Created {len(chunks)} chunks")
        return chunks, metadata
    
    def simple_text_similarity(self, query, text):
        """Calculate simple text similarity using word overlap"""
        query_words = set(re.findall(r'\b\w+\b', query.lower()))
        text_words = set(re.findall(r'\b\w+\b', text.lower()))
        
        if not query_words:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(query_words.intersection(text_words))
        union = len(query_words.union(text_words))
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def search_similar_chunks(self, query, k=3):
        """Search for similar chunks using simple text similarity"""
        if not self.document_chunks:
            return []
        
        try:
            # Calculate similarity scores for all chunks
            chunk_scores = []
            for i, chunk in enumerate(self.document_chunks):
                score = self.simple_text_similarity(query, chunk)
                chunk_scores.append({
                    'index': i,
                    'score': score,
                    'content': chunk
                })
            
            # Sort by score (highest first) and take top k
            chunk_scores.sort(key=lambda x: x['score'], reverse=True)
            top_chunks = chunk_scores[:k]
            
            # Filter out chunks with very low similarity
            relevant_chunks = []
            for chunk_info in top_chunks:
                if chunk_info['score'] > 0.01:  # Minimum similarity threshold
                    relevant_chunks.append({
                        'content': chunk_info['content'],
                        'score': chunk_info['score'],
                        'metadata': self.chunk_metadata[chunk_info['index']] if chunk_info['index'] < len(self.chunk_metadata) else {}
                    })
            
            return relevant_chunks
            
        except Exception as e:
            print(f"⚠️ Error searching chunks: {e}")
            return []
    
    def initialize(self):
        """Initialize the complete RAG system"""
        print("🚀 Initializing OwlVest Ultra-Simple RAG system...")
        
        # Load documents
        text = self.load_documents()
        if not text:
            return False
        
        # Split into chunks
        self.document_chunks, self.chunk_metadata = self.split_text_into_chunks(text, CHUNK_SIZE, CHUNK_OVERLAP)
        
        print("🎉 Ultra-Simple RAG system initialized successfully!")
        return True
    
    def get_relevant_context(self, query, k=None):
        """Get relevant context for a query"""
        k = k or SIMILARITY_SEARCH_K
        
        relevant_chunks = self.search_similar_chunks(query, k)
        
        if not relevant_chunks:
            return "No relevant information found in the knowledge base."
        
        # Combine relevant chunks
        context_parts = []
        for chunk in relevant_chunks:
            context_parts.append(f"[Relevance: {chunk['score']:.3f}]\n{chunk['content']}")
        
        return "\n\n---\n\n".join(context_parts)

# Initialize RAG system
rag_system = UltraSimpleRAG()

def query_openrouter_api(prompt, context=""):
    """Query OpenRouter API with context"""
    if not OPENROUTER_API_KEY or OPENROUTER_API_KEY == "your_openrouter_api_key_here":
        return "❌ Please configure your OpenRouter API key in config.py"
    
    # Prepare the full prompt with context
    if context:
        full_prompt = f"""You are OwlVest AI Assistant. Use this context from OwlVest's knowledge base to answer the user's question accurately and helpfully:

Context Information:
{context}

User Question: {prompt}

Instructions:
- Answer based ONLY on the provided context
- If the context doesn't contain enough information, say so clearly
- Be professional, helpful, and accurate
- Focus on OwlVest-specific information
- If asked about something not in the context, politely redirect to relevant OwlVest topics

Please provide a helpful answer:"""
    else:
        full_prompt = prompt
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": full_prompt}],
        "temperature": TEMPERATURE,
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        data = response.json()
        
        if "choices" in data and len(data["choices"]) > 0:
            return data["choices"][0]["message"]["content"]
        elif "error" in data:
            return f"❌ API Error: {data['error'].get('message', 'Unknown error')}"
        else:
            return f"❌ Unexpected response: {data}"
    except requests.exceptions.Timeout:
        return "❌ Request timeout. Please try again."
    except requests.exceptions.RequestException as e:
        return f"❌ Request failed: {e}"
    except Exception as e:
        return f"❌ Error: {e}"

# Flask routes
@app.route("/")
def home():
    """Main chat interface with enhanced modern UI"""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🦉 OwlVest AI Assistant</title>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        :root {
            --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --dark-gradient: linear-gradient(135deg, #2c3e50 0%, #3498db 100%);
            --success-color: #10b981;
            --warning-color: #f59e0b;
            --error-color: #ef4444;
            --text-primary: #1f2937;
            --text-secondary: #6b7280;
            --bg-light: #f8fafc;
            --bg-white: #ffffff;
            --border-color: #e5e7eb;
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1);
            --shadow-xl: 0 20px 25px -5px rgb(0 0 0 / 0.1);
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
            min-height: 100vh;
            padding: 20px;
            color: var(--text-primary);
            overflow-x: hidden;
        }

        .particles {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 1;
        }

        .particle {
            position: absolute;
            width: 4px;
            height: 4px;
            background: rgba(255, 255, 255, 0.3);
            border-radius: 50%;
            animation: float 6s ease-in-out infinite;
        }

        @keyframes float {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-20px) rotate(180deg); }
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            box-shadow: var(--shadow-xl);
            overflow: hidden;
            position: relative;
            z-index: 2;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .header {
            background: var(--dark-gradient);
            color: white;
            padding: 40px 30px;
            text-align: center;
            position: relative;
            overflow: hidden;
        }

        .header::before {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px);
            background-size: 30px 30px;
            animation: shimmer 20s linear infinite;
        }

        @keyframes shimmer {
            0% { transform: translate(-50%, -50%) rotate(0deg); }
            100% { transform: translate(-50%, -50%) rotate(360deg); }
        }

        .header-content { position: relative; z-index: 2; }

        .logo {
            font-size: 4rem;
            margin-bottom: 10px;
            animation: bounce 2s ease-in-out infinite;
        }

        @keyframes bounce {
            0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
            40% { transform: translateY(-10px); }
            60% { transform: translateY(-5px); }
        }

        .header h1 {
            font-size: 2.8rem;
            margin-bottom: 15px;
            font-weight: 700;
            background: linear-gradient(45deg, #fff, #e2e8f0);
            background-clip: text;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .header p {
            opacity: 0.9;
            font-size: 1.2rem;
            font-weight: 300;
        }

        .status-bar {
            background: linear-gradient(90deg, var(--success-color), #06d6a0);
            color: white;
            padding: 15px 30px;
            text-align: center;
            font-weight: 600;
            position: relative;
            overflow: hidden;
        }

        .status-bar::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
            animation: scan 2s linear infinite;
        }

        @keyframes scan {
            0% { left: -100%; }
            100% { left: 100%; }
        }

        .chat-wrapper {
            display: flex;
            height: 600px;
            background: var(--bg-light);
        }

        .sidebar {
            width: 280px;
            background: var(--bg-white);
            border-right: 1px solid var(--border-color);
            padding: 20px;
            overflow-y: auto;
        }

        .sidebar h3 {
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 15px;
            color: var(--text-primary);
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .feature-list {
            list-style: none;
        }

        .feature-list li {
            padding: 12px 0;
            border-bottom: 1px solid #f1f5f9;
            font-size: 0.9rem;
            color: var(--text-secondary);
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .feature-list i {
            color: var(--success-color);
            width: 16px;
        }

        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 30px;
            background: linear-gradient(145deg, #f8fafc 0%, #e2e8f0 100%);
            position: relative;
        }

        .chat-container::-webkit-scrollbar {
            width: 6px;
        }

        .chat-container::-webkit-scrollbar-track {
            background: transparent;
        }

        .chat-container::-webkit-scrollbar-thumb {
            background: #cbd5e1;
            border-radius: 3px;
        }

        .message {
            margin: 20px 0;
            padding: 20px 25px;
            border-radius: 20px;
            max-width: 85%;
            word-wrap: break-word;
            animation: slideIn 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
            position: relative;
            box-shadow: var(--shadow-lg);
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(20px) scale(0.95);
            }
            to {
                opacity: 1;
                transform: translateY(0) scale(1);
            }
        }

        .user-message {
            background: var(--primary-gradient);
            color: white;
            margin-left: auto;
            border-bottom-right-radius: 8px;
            position: relative;
        }

        .user-message::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: linear-gradient(45deg, rgba(255,255,255,0.1), transparent);
            border-radius: inherit;
            pointer-events: none;
        }

        .bot-message {
            background: var(--bg-white);
            border: 2px solid #e2e8f0;
            color: var(--text-primary);
            border-bottom-left-radius: 8px;
            position: relative;
        }

        .bot-message::before {
            content: '🤖';
            position: absolute;
            left: -40px;
            top: 50%;
            transform: translateY(-50%);
            width: 32px;
            height: 32px;
            background: var(--primary-gradient);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.9rem;
            box-shadow: var(--shadow-lg);
        }

        .error-message {
            background: linear-gradient(135deg, var(--error-color), #dc2626);
            color: white;
            border: none;
        }

        .loading-container {
            display: none;
            justify-content: center;
            align-items: center;
            padding: 30px;
            flex-direction: column;
            gap: 15px;
        }

        .loading-spinner {
            width: 50px;
            height: 50px;
            border: 4px solid #e2e8f0;
            border-top: 4px solid;
            border-top-color: #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .loading-text {
            color: var(--text-secondary);
            font-weight: 500;
        }

        .input-section {
            padding: 30px;
            background: var(--bg-white);
            border-top: 1px solid var(--border-color);
            position: relative;
        }

        .input-container {
            display: flex;
            gap: 15px;
            align-items: center;
            background: #f8fafc;
            border-radius: 30px;
            padding: 8px;
            border: 2px solid transparent;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }

        .input-container::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: var(--primary-gradient);
            opacity: 0;
            transition: opacity 0.3s ease;
            border-radius: inherit;
        }

        .input-container:focus-within::before {
            opacity: 0.1;
        }

        .input-container:focus-within {
            border-color: #667eea;
            box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
        }

        #userInput {
            flex: 1;
            padding: 18px 25px;
            border: none;
            background: transparent;
            font-size: 16px;
            outline: none;
            color: var(--text-primary);
            position: relative;
            z-index: 2;
        }

        #userInput::placeholder {
            color: var(--text-secondary);
        }

        .send-btn {
            padding: 18px 30px;
            background: var(--primary-gradient);
            color: white;
            border: none;
            border-radius: 25px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
            display: flex;
            align-items: center;
            gap: 8px;
            position: relative;
            z-index: 2;
            min-width: 120px;
            justify-content: center;
        }

        .send-btn:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow-lg);
        }

        .send-btn:active {
            transform: translateY(0);
        }

        .send-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }

        @media (max-width: 768px) {
            .chat-wrapper {
                flex-direction: column;
                height: auto;
            }
            
            .sidebar {
                width: 100%;
                border-right: none;
                border-bottom: 1px solid var(--border-color);
            }
            
            .chat-container {
                height: 400px;
            }
            
            .container {
                margin: 10px;
                border-radius: 16px;
            }
            
            .header {
                padding: 30px 20px;
            }
            
            .header h1 {
                font-size: 2rem;
            }
            
            .message {
                max-width: 95%;
                padding: 15px 20px;
            }
        }
    </style>
</head>
<body>
    <!-- Animated Background Particles -->
    <div class="particles" id="particles"></div>

    <div class="container">
        <div class="header">
            <div class="header-content">
                <div class="logo">🦉</div>
                <h1>OwlVest AI Assistant</h1>
                <p>Powered by Ultra-Simple RAG with Advanced Text Similarity</p>
            </div>
        </div>
        
        <div class="status-bar" id="statusBar">
            <i class="fas fa-check-circle"></i>
            <span id="statusText">✅ Ultra-Simple RAG system ready - Ask me anything about OwlVest!</span>
        </div>
        
        <div class="chat-wrapper">
            <div class="sidebar">
                <h3><i class="fas fa-robot"></i> AI Features</h3>
                <ul class="feature-list">
                    <li><i class="fas fa-brain"></i> Intelligent RAG System</li>
                    <li><i class="fas fa-search"></i> Text Similarity Search</li>
                    <li><i class="fas fa-database"></i> Knowledge Base Access</li>
                    <li><i class="fas fa-lightning-bolt"></i> Real-time Responses</li>
                    <li><i class="fas fa-shield-alt"></i> Secure Processing</li>
                    <li><i class="fas fa-chart-line"></i> Relevance Scoring</li>
                </ul>
                
                <h3 style="margin-top: 30px;"><i class="fas fa-lightbulb"></i> Quick Tips</h3>
                <ul class="feature-list">
                    <li><i class="fas fa-comment"></i> Ask specific questions</li>
                    <li><i class="fas fa-file-alt"></i> Reference documents</li>
                    <li><i class="fas fa-question-circle"></i> Request clarifications</li>
                    <li><i class="fas fa-history"></i> Build on previous answers</li>
                </ul>
            </div>
            
            <div class="chat-container" id="chatContainer">
                <div class="message bot-message">
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                        <strong>OwlVest AI Assistant</strong>
                        <span style="background: var(--success-color); color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.75rem;">Online</span>
                    </div>
                    👋 Hello! I'm your advanced OwlVest AI Assistant powered by our Ultra-Simple RAG system. I have comprehensive access to your company's knowledge base and can help answer questions about OwlVest's services, products, and information.
                    <br><br>
                    <strong>What would you like to know today?</strong>
                </div>
            </div>
        </div>
        
        <div class="loading-container" id="loadingContainer">
            <div class="loading-spinner"></div>
            <div class="loading-text">AI is thinking...</div>
        </div>
        
        <div class="input-section">
            <div class="input-container">
                <input type="text" id="userInput" placeholder="Ask me about OwlVest..." onkeypress="handleKeyPress(event)">
                <button class="send-btn" onclick="sendMessage()" id="sendBtn">
                    <i class="fas fa-paper-plane"></i>
                    <span>Send</span>
                </button>
            </div>
        </div>
    </div>

    <script>
        let isProcessing = false;
        
        // Initialize particles
        function createParticles() {
            const particles = document.getElementById('particles');
            for (let i = 0; i < 50; i++) {
                const particle = document.createElement('div');
                particle.className = 'particle';
                particle.style.left = Math.random() * 100 + '%';
                particle.style.top = Math.random() * 100 + '%';
                particle.style.animationDelay = Math.random() * 6 + 's';
                particle.style.animationDuration = (3 + Math.random() * 3) + 's';
                particles.appendChild(particle);
            }
        }
        
        function addMessage(message, isUser = false, isError = false) {
            const container = document.getElementById('chatContainer');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'} ${isError ? 'error-message' : ''}`;
            
            if (isUser) {
                messageDiv.innerHTML = `
                    <div style="display: flex; align-items: center; justify-content: flex-end; gap: 10px; margin-bottom: 8px;">
                        <strong>You</strong>
                        <i class="fas fa-user" style="opacity: 0.7;"></i>
                    </div>
                    ${message}
                `;
            } else {
                messageDiv.innerHTML = `
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                        <strong>OwlVest AI</strong>
                        <span style="background: var(--success-color); color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.75rem;">
                            <i class="fas fa-circle" style="font-size: 0.5rem; margin-right: 4px; animation: pulse 2s ease-in-out infinite;"></i>
                            Active
                        </span>
                    </div>
                    ${message}
                `;
            }
            
            container.appendChild(messageDiv);
            container.scrollTop = container.scrollHeight;
        }
        
        function showTypingIndicator() {
            const container = document.getElementById('chatContainer');
            const typingDiv = document.createElement('div');
            typingDiv.id = 'typingIndicator';
            typingDiv.innerHTML = `
                <div class="message bot-message" style="margin: 0; opacity: 0.7;">
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <strong>OwlVest AI is typing</strong>
                        <div style="display: inline-flex; gap: 4px;">
                            <div style="width: 8px; height: 8px; background: var(--text-secondary); border-radius: 50%; animation: typing 1.4s ease-in-out infinite;"></div>
                            <div style="width: 8px; height: 8px; background: var(--text-secondary); border-radius: 50%; animation: typing 1.4s ease-in-out infinite; animation-delay: 0.2s;"></div>
                            <div style="width: 8px; height: 8px; background: var(--text-secondary); border-radius: 50%; animation: typing 1.4s ease-in-out infinite; animation-delay: 0.4s;"></div>
                        </div>
                    </div>
                </div>
            `;
            container.appendChild(typingDiv);
            container.scrollTop = container.scrollHeight;
        }
        
        function hideTypingIndicator() {
            const typing = document.getElementById('typingIndicator');
            if (typing) typing.remove();
        }
        
        function setLoading(loading) {
            isProcessing = loading;
            const sendBtn = document.getElementById('sendBtn');
            const userInput = document.getElementById('userInput');
            
            if (loading) {
                showTypingIndicator();
                sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i><span>Sending...</span>';
            } else {
                hideTypingIndicator();
                sendBtn.innerHTML = '<i class="fas fa-paper-plane"></i><span>Send</span>';
            }
            
            sendBtn.disabled = loading;
            userInput.disabled = loading;
        }
        
        function updateStatus(text, type = 'success') {
            const statusBar = document.getElementById('statusBar');
            const statusText = document.getElementById('statusText');
            
            if (type === 'error') {
                statusBar.style.background = 'linear-gradient(90deg, var(--error-color), #dc2626)';
                statusText.innerHTML = '<i class="fas fa-exclamation-triangle"></i> ' + text;
            } else if (type === 'warning') {
                statusBar.style.background = 'linear-gradient(90deg, var(--warning-color), #f59e0b)';
                statusText.innerHTML = '<i class="fas fa-info-circle"></i> ' + text;
            } else {
                statusBar.style.background = 'linear-gradient(90deg, var(--success-color), #06d6a0)';
                statusText.innerHTML = '<i class="fas fa-check-circle"></i> ' + text;
            }
        }
        
        function handleKeyPress(event) {
            if (event.key === 'Enter' && !isProcessing) {
                sendMessage();
            }
        }
        
        async function sendMessage() {
            if (isProcessing) return;
            
            const input = document.getElementById('userInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Add user message
            addMessage(message, true);
            input.value = '';
            
            // Show loading
            setLoading(true);
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: message })
                });
                
                const data = await response.json();
                const isError = data.response.startsWith('⌚') || data.response.startsWith('❌');
                
                addMessage(data.response, false, isError);
                
                // Update status
                if (isError) {
                    updateStatus('Error occurred - Please try again', 'error');
                } else {
                    updateStatus('✅ Response generated successfully - Ready for next question!', 'success');
                }
                
            } catch (error) {
                addMessage('⌚ Failed to send message: ' + error.message, false, true);
                updateStatus('Connection error - Please check your network', 'error');
            } finally {
                setLoading(false);
            }
        }
        
        // CSS animations for typing indicator
        const style = document.createElement('style');
        style.textContent = `
            @keyframes typing {
                0%, 60%, 100% { transform: translateY(0); }
                30% { transform: translateY(-10px); }
            }
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.7; }
            }
        `;
        document.head.appendChild(style);
        
        // Initialize on load
        window.addEventListener('load', async () => {
            createParticles();
            
            try {
                const response = await fetch('/status');
                const data = await response.json();
                
                if (data.rag_ready && data.api_key_configured) {
                    updateStatus('✅ Ultra-Simple RAG system ready - Ask me anything about OwlVest!', 'success');
                } else if (!data.api_key_configured) {
                    updateStatus('⚠️ API key not configured - Please check config.py', 'warning');
                } else {
                    updateStatus('⚠️ Ultra-Simple RAG system initializing...', 'warning');
                }
            } catch (error) {
                updateStatus('❌ Status check failed - System may be offline', 'error');
            }
        });
        
        // Auto-focus input
        document.getElementById('userInput').focus();
    </script>
</body>
</html>"""
    return html
@app.route("/chat", methods=["POST"])
def chat():
    """Chat endpoint with RAG"""
    try:
        user_query = request.json.get("query")
        if not user_query:
            return jsonify({"response": "❌ No query provided."})
        
        # Get relevant context from RAG system
        context = rag_system.get_relevant_context(user_query)
        
        # Query OpenRouter API with context
        response = query_openrouter_api(user_query, context)
        
        # Store in chat history
        chat_history.append({
            "user": user_query,
            "bot": response,
            "context_used": context[:200] + "..." if len(context) > 200 else context
        })
        
        return jsonify({"response": response})
        
    except Exception as e:
        return jsonify({"response": f"❌ Server error: {str(e)}"})

@app.route("/status")
def status():
    """Status endpoint"""
    return jsonify({
        "status": "running",
        "rag_ready": len(rag_system.document_chunks) > 0,
        "api_key_configured": OPENROUTER_API_KEY != "your_openrouter_api_key_here",
        "chat_history_count": len(chat_history),
        "documents_loaded": len(rag_system.document_chunks),
        "system_type": "Ultra-Simple RAG (Text Similarity)"
    })

@app.route("/health")
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "rag_system": "ready" if len(rag_system.document_chunks) > 0 else "initializing",
        "api_configured": OPENROUTER_API_KEY != "your_openrouter_api_key_here"
    })

if __name__ == "__main__":
    print("🚀 Starting OwlVest Ultra-Simple RAG Chatbot...")
    print(f"📝 Configure your API key in config.py")
    print(f"🌐 Will be available at http://{FLASK_HOST}:{FLASK_PORT}")
    
    # Initialize RAG system
    if rag_system.initialize():
        print("✅ Ultra-Simple RAG system initialized successfully!")
        print("🎯 Ready to answer questions about OwlVest!")
        print("🔍 Using text similarity for document retrieval")
    else:
        print("⚠️ Ultra-Simple RAG system initialization failed, running in basic mode")
    
    # Start Flask app
    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=FLASK_DEBUG
    )
