import streamlit as st
import requests
import time
from typing import List, Dict, Tuple
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure page
st.set_page_config(
    page_title="🤖 Intelligent Knowledge-Base Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .chat-container {
        max-height: 600px;
        overflow-y: auto;
        padding: 20px;
        border: 1px solid #ddd;
        border-radius: 10px;
        background-color: #f9f9f9;
    }
    .user-message {
        background-color: #007bff;
        color: white;
        padding: 10px 15px;
        border-radius: 10px;
        margin: 5px 0;
        text-align: right;
        max-width: 70%;
        margin-left: auto;
    }
    .bot-message {
        background-color: #e9ecef;
        color: black;
        padding: 10px 15px;
        border-radius: 10px;
        margin: 5px 0;
        max-width: 70%;
    }
    .stTextInput > div > div > input {
        border-radius: 20px;
    }
    .stButton > button {
        border-radius: 20px;
        background-color: #007bff;
        color: white;
        border: none;
        padding: 10px 20px;
    }
    .stButton > button:hover {
        background-color: #0056b3;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# API configuration
API_BASE_URL = "http://localhost:8000"

def check_api_health() -> bool:
    """Check if the FastAPI backend is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def send_message(message: str, chat_history: List[Tuple[str, str]]) -> Dict:
    """Send message to the chatbot API"""
    try:
        payload = {
            "message": message,
            "chat_history": chat_history
        }
        response = requests.post(
            f"{API_BASE_URL}/chat",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error communicating with chatbot API: {str(e)}")
        return {"answer": "Sorry, I'm having trouble connecting to the server. Please check if the API is running."}
    except Exception as e:
        st.error(f"Unexpected error: {str(e)}")
        return {"answer": "Sorry, an unexpected error occurred."}

def upload_document(file) -> Dict:
    """Upload document to the knowledge base"""
    try:
        files = {"file": file}
        response = requests.post(
            f"{API_BASE_URL}/upload",
            files=files,
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error uploading document: {str(e)}")
        return {"status": "error", "message": "Upload failed"}
    except Exception as e:
        st.error(f"Unexpected error: {str(e)}")
        return {"status": "error", "message": "Upload failed"}

def rebuild_vectorstore():
    """Rebuild the vector database"""
    try:
        response = requests.post(f"{API_BASE_URL}/rebuild-vectorstore", timeout=60)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error rebuilding vectorstore: {str(e)}")
        return {"status": "error"}
    except Exception as e:
        st.error(f"Unexpected error: {str(e)}")
        return {"status": "error"}

def main():
    # Title and description
    st.title("🤖 Intelligent Knowledge-Base Chatbot")
    st.markdown("*Powered by LangChain, OpenAI, and FAISS*")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")

        # API Status
        api_status = check_api_health()
        if api_status:
            st.success("🟢 API Status: Connected")
        else:
            st.error("🔴 API Status: Disconnected")
            st.info("Make sure the FastAPI server is running on port 8000")

        st.divider()

        # Document Management
        st.header("📁 Document Management")

        # File uploader
        uploaded_file = st.file_uploader(
            "Upload Document",
            type=["txt", "md", "pdf"],
            help="Upload text, markdown, or PDF files to add to the knowledge base"
        )

        if uploaded_file is not None:
            if st.button("📤 Upload Document"):
                with st.spinner("Uploading and indexing document..."):
                    result = upload_document(uploaded_file)
                    if result.get("status") == "success":
                        st.success(result.get("message", "Document uploaded successfully!"))
                        st.rerun()
                    else:
                        st.error(result.get("message", "Upload failed"))

        # Rebuild vectorstore button
        if st.button("🔄 Rebuild Knowledge Base"):
            with st.spinner("Rebuilding vector database..."):
                result = rebuild_vectorstore()
                if result.get("status") == "success":
                    st.success("Knowledge base rebuilt successfully!")
                else:
                    st.error("Failed to rebuild knowledge base")

        st.divider()

        # Chat controls
        st.header("💬 Chat Controls")
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.success("Chat history cleared!")

        # Model info
        st.header("ℹ️ Information")
        st.markdown("""
        **Tech Stack:**
        - LangChain for RAG
        - OpenAI GPT-3.5-turbo
        - FAISS vector database
        - FastAPI backend
        - Streamlit frontend

        **Features:**
        - Document ingestion
        - Context-aware responses
        - Chat memory
        - Source attribution
        """)

    # Main chat interface
    st.header("💬 Chat with Your Knowledge Base")

    # Display chat messages
    chat_container = st.container()

    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(f'<div class="user-message">{message["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="bot-message">{message["content"]}</div>', unsafe_allow_html=True)

    # Chat input
    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_input(
            "Type your message here...",
            placeholder="Ask me anything about your documents...",
            key="user_input"
        )
        submit_button = st.form_submit_button("Send 📤")

    if submit_button and user_input.strip():
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Show typing indicator
        with st.spinner("🤖 Thinking..."):
            # Get bot response
            response = send_message(user_input, st.session_state.chat_history)

        # Add bot response to chat
        bot_response = response.get("answer", "Sorry, I couldn't generate a response.")
        st.session_state.messages.append({"role": "assistant", "content": bot_response})

        # Update chat history
        st.session_state.chat_history.append((user_input, bot_response))

        # Rerun to update the chat display
        st.rerun()

    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; font-size: 12px;'>
        Intelligent Knowledge-Base Chatbot | Built with ❤️ using LangChain & Streamlit
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
