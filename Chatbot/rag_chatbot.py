import os
import json
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import requests
from config import *

# LangChain imports for RAG
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# Flask setup
app = Flask(__name__)
CORS(app)

# Global variables for RAG components
vectorstore = None
qa_chain = None
chat_history = []

class OwlVestRAG:
    def __init__(self):
        self.vectorstore = None
        self.qa_chain = None
        self.embeddings = None
        self.documents = []
        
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
        
        docs = []
        for file_name in files:
            file_path = os.path.join(data_path, file_name)
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()
                    # Create document with metadata
                    doc = Document(
                        page_content=content,
                        metadata={
                            "source": file_name,
                            "file_size": len(content),
                            "type": "owlvest_data"
                        }
                    )
                    docs.append(doc)
                    print(f"✅ Loaded {file_name} ({len(content)} characters)")
            except Exception as e:
                print(f"⚠️ Error loading {file_name}: {e}")
        
        self.documents = docs
        return docs
    
    def create_embeddings(self):
        """Initialize HuggingFace embeddings"""
        print("🔍 Initializing embeddings...")
        try:
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
            print("✅ Embeddings initialized successfully")
            return True
        except Exception as e:
            print(f"❌ Error initializing embeddings: {e}")
            return False
    
    def create_vectorstore(self):
        """Create FAISS vector store from documents"""
        if not self.documents:
            print("❌ No documents loaded")
            return False
            
        print("🗃️ Creating vector store...")
        try:
            # Split documents into chunks
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=CHUNK_SIZE,
                chunk_overlap=CHUNK_OVERLAP
            )
            texts = splitter.split_documents(self.documents)
            print(f"✅ Split into {len(texts)} chunks")
            
            # Create vector store
            self.vectorstore = FAISS.from_documents(texts, self.embeddings)
            print("✅ Vector store created successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error creating vector store: {e}")
            return False
    
    def create_qa_chain(self):
        """Create QA chain for RAG"""
        if not self.vectorstore:
            print("❌ Vector store not available")
            return False
            
        print("🔗 Creating QA chain...")
        try:
            # Custom prompt template for OwlVest
            prompt_template = """You are OwlVest AI Assistant, a knowledgeable AI that helps users understand OwlVest's services, products, and information.

Use the following context from OwlVest's official materials to answer the user's question accurately and helpfully:

Context: {context}

Question: {question}

Instructions:
- Answer based ONLY on the provided context
- If the context doesn't contain enough information, say so clearly
- Be professional, helpful, and accurate
- Focus on OwlVest-specific information
- If asked about something not in the context, politely redirect to relevant OwlVest topics

Answer:"""
            
            prompt = PromptTemplate(
                template=prompt_template,
                input_variables=["context", "question"]
            )
            
            # Create retrieval QA chain
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=None,  # We'll handle LLM calls separately
                chain_type="stuff",
                retriever=self.vectorstore.as_retriever(
                    search_kwargs={"k": SIMILARITY_SEARCH_K}
                ),
                chain_type_kwargs={"prompt": prompt}
            )
            
            print("✅ QA chain created successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error creating QA chain: {e}")
            return False
    
    def initialize(self):
        """Initialize the complete RAG system"""
        print("🚀 Initializing OwlVest RAG system...")
        
        # Load documents
        if not self.load_documents():
            return False
        
        # Create embeddings
        if not self.create_embeddings():
            return False
        
        # Create vector store
        if not self.create_vectorstore():
            return False
        
        # Create QA chain
        if not self.create_qa_chain():
            return False
        
        print("🎉 RAG system initialized successfully!")
        return True
    
    def get_relevant_context(self, query, k=None):
        """Get relevant context for a query"""
        if not self.vectorstore:
            return "No knowledge base available."
        
        try:
            k = k or SIMILARITY_SEARCH_K
            results = self.vectorstore.similarity_search(query, k=k)
            context = "\n\n".join([doc.page_content for doc in results])
            return context
        except Exception as e:
            print(f"⚠️ Error retrieving context: {e}")
            return "Error retrieving context."

# Initialize RAG system
rag_system = OwlVestRAG()

def query_openrouter_api(prompt, context=""):
    """Query OpenRouter API with context"""
    if not OPENROUTER_API_KEY or OPENROUTER_API_KEY == "your_openrouter_api_key_here":
        return "❌ Please configure your OpenRouter API key in config.py"
    
    # Prepare the full prompt with context
    if context:
        full_prompt = f"""You are OwlVest AI Assistant. Use this context to answer the user's question:

Context: {context}

User Question: {prompt}

Please provide a helpful, accurate answer based on the context above."""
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
    """Main chat interface"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>🦉 OwlVest RAG Chatbot</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            
            .container {
                max-width: 1000px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                overflow: hidden;
            }
            
            .header {
                background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }
            
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
                font-weight: 300;
            }
            
            .header p {
                opacity: 0.9;
                font-size: 1.1em;
            }
            
            .chat-container {
                height: 500px;
                overflow-y: auto;
                padding: 20px;
                background: #f8f9fa;
            }
            
            .message {
                margin: 15px 0;
                padding: 15px 20px;
                border-radius: 15px;
                max-width: 80%;
                word-wrap: break-word;
                animation: fadeIn 0.3s ease-in;
            }
            
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(10px); }
                to { opacity: 1; transform: translateY(0); }
            }
            
            .user-message {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                margin-left: auto;
                text-align: right;
            }
            
            .bot-message {
                background: white;
                border: 2px solid #e9ecef;
                color: #2c3e50;
            }
            
            .error-message {
                background: #ff6b6b;
                color: white;
                border: none;
            }
            
            .input-section {
                padding: 20px;
                background: white;
                border-top: 1px solid #e9ecef;
            }
            
            .input-container {
                display: flex;
                gap: 15px;
                align-items: center;
            }
            
            #userInput {
                flex: 1;
                padding: 15px 20px;
                border: 2px solid #e9ecef;
                border-radius: 25px;
                font-size: 16px;
                outline: none;
                transition: border-color 0.3s ease;
            }
            
            #userInput:focus {
                border-color: #667eea;
            }
            
            .send-btn {
                padding: 15px 30px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 25px;
                font-size: 16px;
                cursor: pointer;
                transition: transform 0.2s ease;
            }
            
            .send-btn:hover {
                transform: translateY(-2px);
            }
            
            .send-btn:disabled {
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }
            
            .status {
                text-align: center;
                padding: 10px;
                background: #e8f5e8;
                color: #2d5a2d;
                border-radius: 10px;
                margin-bottom: 20px;
                font-size: 14px;
            }
            
            .loading {
                display: none;
                text-align: center;
                padding: 20px;
                color: #666;
            }
            
            .spinner {
                border: 3px solid #f3f3f3;
                border-top: 3px solid #667eea;
                border-radius: 50%;
                width: 30px;
                height: 30px;
                animation: spin 1s linear infinite;
                margin: 0 auto 10px;
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🦉 OwlVest AI Assistant</h1>
                <p>Powered by RAG (Retrieval-Augmented Generation) with your knowledge base</p>
            </div>
            
            <div class="status" id="status">
                ✅ RAG system ready - Ask me anything about OwlVest!
            </div>
            
            <div class="chat-container" id="chatContainer">
                <div class="message bot-message">
                    👋 Hello! I'm your OwlVest AI Assistant. I have access to your company's knowledge base and can help answer questions about OwlVest's services, products, and information. What would you like to know?
                </div>
            </div>
            
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <p>Thinking...</p>
            </div>
            
            <div class="input-section">
                <div class="input-container">
                    <input type="text" id="userInput" placeholder="Ask me about OwlVest..." onkeypress="handleKeyPress(event)">
                    <button class="send-btn" onclick="sendMessage()" id="sendBtn">Send</button>
                </div>
            </div>
        </div>
        
        <script>
            let isProcessing = false;
            
            function addMessage(message, isUser = false, isError = false) {
                const container = document.getElementById('chatContainer');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'} ${isError ? 'error-message' : ''}`;
                messageDiv.textContent = message;
                container.appendChild(messageDiv);
                container.scrollTop = container.scrollHeight;
            }
            
            function setLoading(loading) {
                isProcessing = loading;
                document.getElementById('loading').style.display = loading ? 'block' : 'none';
                document.getElementById('sendBtn').disabled = loading;
                document.getElementById('userInput').disabled = loading;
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
                    addMessage(data.response, false, data.response.startsWith('❌'));
                    
                    // Update status
                    document.getElementById('status').textContent = '✅ RAG system working - Ready for next question!';
                    
                } catch (error) {
                    addMessage('❌ Failed to send message: ' + error.message, false, true);
                } finally {
                    setLoading(false);
                }
            }
            
            // Check system status on load
            window.addEventListener('load', async () => {
                try {
                    const response = await fetch('/status');
                    const data = await response.json();
                    if (data.rag_ready) {
                        document.getElementById('status').textContent = '✅ RAG system ready - Ask me anything about OwlVest!';
                    } else {
                        document.getElementById('status').textContent = '⚠️ RAG system initializing...';
                    }
                } catch (error) {
                    document.getElementById('status').textContent = '⚠️ Status check failed';
                }
            });
        </script>
    </body>
    </html>
    """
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
        "rag_ready": rag_system.vectorstore is not None,
        "api_key_configured": OPENROUTER_API_KEY != "your_openrouter_api_key_here",
        "chat_history_count": len(chat_history),
        "documents_loaded": len(rag_system.documents),
        "vectorstore_ready": rag_system.vectorstore is not None
    })

@app.route("/health")
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "rag_system": "ready" if rag_system.vectorstore else "initializing",
        "api_configured": OPENROUTER_API_KEY != "your_openrouter_api_key_here"
    })

if __name__ == "__main__":
    print("🚀 Starting OwlVest RAG Chatbot...")
    print(f"📝 Configure your API key in config.py")
    print(f"🌐 Will be available at http://{FLASK_HOST}:{FLASK_PORT}")
    
    # Initialize RAG system
    if rag_system.initialize():
        print("✅ RAG system initialized successfully!")
        print("🎯 Ready to answer questions about OwlVest!")
    else:
        print("⚠️ RAG system initialization failed, running in basic mode")
    
    # Start Flask app
    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=FLASK_DEBUG
    )
