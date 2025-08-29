"""
Website Integration for OwlVest RAG Chatbot

This file shows how to integrate the RAG chatbot with your website.
You can use these endpoints to create a chat widget or integrate with your existing frontend.
"""

import requests
import json

class OwlVestChatbotAPI:
    def __init__(self, base_url="http://127.0.0.1:5001"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def send_message(self, message):
        """Send a message to the chatbot and get response"""
        try:
            response = self.session.post(
                f"{self.base_url}/chat",
                json={"query": message},
                timeout=30
            )
            return response.json()
        except Exception as e:
            return {"response": f"❌ Error: {str(e)}"}
    
    def get_status(self):
        """Get chatbot status"""
        try:
            response = self.session.get(f"{self.base_url}/status")
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def health_check(self):
        """Check if chatbot is healthy"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            return response.json()
        except Exception as e:
            return {"error": str(e)}

# Example usage for website integration
def example_website_integration():
    """Example of how to use the chatbot in your website"""
    
    # Initialize the API client
    chatbot = OwlVestChatbotAPI()
    
    # Check if chatbot is ready
    status = chatbot.get_status()
    print("Chatbot Status:", status)
    
    # Example conversation
    messages = [
        "What is OwlVest?",
        "Tell me about your services",
        "How can I contact you?"
    ]
    
    for message in messages:
        print(f"\nUser: {message}")
        response = chatbot.send_message(message)
        print(f"Bot: {response.get('response', 'No response')}")

# JavaScript code for website integration
JAVASCRIPT_WIDGET = """
// Add this to your website's HTML
<div id="owlvest-chat-widget" style="position: fixed; bottom: 20px; right: 20px; z-index: 1000;">
    <div id="chat-toggle" style="background: #667eea; color: white; padding: 15px; border-radius: 50%; cursor: pointer; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
        🦉
    </div>
    
    <div id="chat-window" style="display: none; position: absolute; bottom: 70px; right: 0; width: 350px; height: 500px; background: white; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); border: 1px solid #e9ecef;">
        <div style="background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%); color: white; padding: 20px; border-radius: 15px 15px 0 0;">
            <h3 style="margin: 0;">🦉 OwlVest AI Assistant</h3>
            <p style="margin: 5px 0 0 0; opacity: 0.9; font-size: 14px;">Ask me anything about OwlVest!</p>
        </div>
        
        <div id="chat-messages" style="height: 350px; overflow-y: auto; padding: 20px;">
            <div style="background: #f8f9fa; padding: 10px; border-radius: 10px; margin-bottom: 10px;">
                👋 Hello! How can I help you with OwlVest today?
            </div>
        </div>
        
        <div style="padding: 20px; border-top: 1px solid #e9ecef;">
            <div style="display: flex; gap: 10px;">
                <input type="text" id="chat-input" placeholder="Type your message..." 
                       style="flex: 1; padding: 10px; border: 1px solid #ddd; border-radius: 20px; outline: none;">
                <button onclick="sendChatMessage()" style="background: #667eea; color: white; border: none; padding: 10px 15px; border-radius: 20px; cursor: pointer;">
                    Send
                </button>
            </div>
        </div>
    </div>
</div>

<script>
const CHATBOT_URL = 'http://127.0.0.1:5001';

// Toggle chat window
document.getElementById('chat-toggle').addEventListener('click', function() {
    const chatWindow = document.getElementById('chat-window');
    chatWindow.style.display = chatWindow.style.display === 'none' ? 'block' : 'none';
});

// Send message
async function sendChatMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message
    addChatMessage(message, 'user');
    input.value = '';
    
    try {
        // Send to chatbot API
        const response = await fetch(CHATBOT_URL + '/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: message })
        });
        
        const data = await response.json();
        addChatMessage(data.response, 'bot');
        
    } catch (error) {
        addChatMessage('❌ Error connecting to chatbot', 'bot');
    }
}

// Add message to chat
function addChatMessage(message, sender) {
    const messagesDiv = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    
    messageDiv.style.cssText = `
        background: ${sender === 'user' ? '#667eea' : '#f8f9fa'};
        color: ${sender === 'user' ? 'white' : '#333'};
        padding: 10px;
        border-radius: 10px;
        margin-bottom: 10px;
        text-align: ${sender === 'user' ? 'right' : 'left'};
        max-width: 80%;
        margin-left: ${sender === 'user' ? 'auto' : '0'};
    `;
    
    messageDiv.textContent = message;
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// Enter key support
document.getElementById('chat-input').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        sendChatMessage();
    }
});
</script>
"""

# HTML snippet for easy integration
HTML_SNIPPET = """
<!-- Add this to your website's <head> section -->
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">

<!-- Add this before closing </body> tag -->
<div id="owlvest-chat-widget" style="position: fixed; bottom: 20px; right: 20px; z-index: 1000;">
    <div id="chat-toggle" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; width: 60px; height: 60px; border-radius: 50%; cursor: pointer; box-shadow: 0 4px 12px rgba(0,0,0,0.15); display: flex; align-items: center; justify-content: center; font-size: 24px;">
        🦉
    </div>
    
    <div id="chat-window" style="display: none; position: absolute; bottom: 80px; right: 0; width: 400px; height: 600px; background: white; border-radius: 20px; box-shadow: 0 20px 40px rgba(0,0,0,0.15); border: 1px solid #e9ecef; overflow: hidden;">
        <div style="background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%); color: white; padding: 25px; text-align: center;">
            <h3 style="margin: 0; font-size: 18px;">🦉 OwlVest AI Assistant</h3>
            <p style="margin: 8px 0 0 0; opacity: 0.9; font-size: 13px;">Powered by RAG - Ask me anything about OwlVest!</p>
        </div>
        
        <div id="chat-messages" style="height: 450px; overflow-y: auto; padding: 20px; background: #f8f9fa;">
            <div style="background: white; padding: 15px; border-radius: 15px; margin-bottom: 15px; border: 1px solid #e9ecef; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                👋 Hello! I'm your OwlVest AI Assistant. I have access to your company's knowledge base and can help answer questions about OwlVest's services, products, and information. What would you like to know?
            </div>
        </div>
        
        <div style="padding: 20px; background: white; border-top: 1px solid #e9ecef;">
            <div style="display: flex; gap: 12px; align-items: center;">
                <input type="text" id="chat-input" placeholder="Ask me about OwlVest..." 
                       style="flex: 1; padding: 12px 18px; border: 2px solid #e9ecef; border-radius: 25px; outline: none; font-size: 14px; transition: border-color 0.3s ease;">
                <button onclick="sendChatMessage()" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; padding: 12px 20px; border-radius: 25px; cursor: pointer; font-size: 14px; transition: transform 0.2s ease;">
                    Send
                </button>
            </div>
        </div>
    </div>
</div>

<script>
const CHATBOT_URL = 'http://127.0.0.1:5001';

// Toggle chat window
document.getElementById('chat-toggle').addEventListener('click', function() {
    const chatWindow = document.getElementById('chat-window');
    chatWindow.style.display = chatWindow.style.display === 'none' ? 'block' : 'none';
    
    // Add click outside to close
    if (chatWindow.style.display === 'block') {
        setTimeout(() => {
            document.addEventListener('click', closeChatOnOutsideClick);
        }, 100);
    }
});

function closeChatOnOutsideClick(event) {
    const chatWidget = document.getElementById('owlvest-chat-widget');
    if (!chatWidget.contains(event.target)) {
        document.getElementById('chat-window').style.display = 'none';
        document.removeEventListener('click', closeChatOnOutsideClick);
    }
}

// Send message
async function sendChatMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message
    addChatMessage(message, 'user');
    input.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        // Send to chatbot API
        const response = await fetch(CHATBOT_URL + '/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: message })
        });
        
        const data = await response.json();
        hideTypingIndicator();
        addChatMessage(data.response, 'bot');
        
    } catch (error) {
        hideTypingIndicator();
        addChatMessage('❌ Error connecting to chatbot. Please check if the server is running.', 'bot');
    }
}

// Add message to chat
function addChatMessage(message, sender) {
    const messagesDiv = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    
    messageDiv.style.cssText = `
        background: ${sender === 'user' ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' : 'white'};
        color: ${sender === 'user' ? 'white' : '#2c3e50'};
        padding: 15px;
        border-radius: 15px;
        margin-bottom: 15px;
        text-align: ${sender === 'user' ? 'right' : 'left'};
        max-width: 80%;
        margin-left: ${sender === 'user' ? 'auto' : '0'};
        border: ${sender === 'user' ? 'none' : '1px solid #e9ecef'};
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        word-wrap: break-word;
    `;
    
    messageDiv.textContent = message;
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// Typing indicator
function showTypingIndicator() {
    const messagesDiv = document.getElementById('chat-messages');
    const typingDiv = document.createElement('div');
    typingDiv.id = 'typing-indicator';
    typingDiv.style.cssText = `
        background: white;
        padding: 15px;
        border-radius: 15px;
        margin-bottom: 15px;
        border: 1px solid #e9ecef;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        display: flex;
        align-items: center;
        gap: 8px;
    `;
    typingDiv.innerHTML = '<div class="typing-dots"><span></span><span></span><span></span></div> OwlVest AI is typing...';
    messagesDiv.appendChild(typingDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function hideTypingIndicator() {
    const typingDiv = document.getElementById('typing-indicator');
    if (typingDiv) {
        typingDiv.remove();
    }
}

// Enter key support
document.getElementById('chat-input').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        sendChatMessage();
    }
});

// Add typing animation CSS
const style = document.createElement('style');
style.textContent = `
    .typing-dots {
        display: inline-flex;
        gap: 4px;
    }
    
    .typing-dots span {
        width: 6px;
        height: 6px;
        background: #667eea;
        border-radius: 50%;
        animation: typing 1.4s infinite ease-in-out;
    }
    
    .typing-dots span:nth-child(1) { animation-delay: -0.32s; }
    .typing-dots span:nth-child(2) { animation-delay: -0.16s; }
    
    @keyframes typing {
        0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
        40% { transform: scale(1); opacity: 1; }
    }
`;
document.head.appendChild(style);
</script>
"""

if __name__ == "__main__":
    print("🦉 OwlVest Chatbot Website Integration")
    print("=" * 50)
    print("\n1. Start the RAG chatbot:")
    print("   python rag_chatbot.py")
    print("\n2. Copy the HTML snippet above to your website")
    print("\n3. The chat widget will appear as a floating button")
    print("\n4. Users can click to open the chat interface")
    print("\n5. All responses use your OwlVest knowledge base!")
    
    print("\n" + "=" * 50)
    print("Example API usage:")
    example_website_integration()
