import streamlit as st
import sys
import os

# Add the parent directory to the Python path to enable imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Now we can import the modules
from utils.supabase_client import create_supabase_client
from utils.embeddings import embedder
from utils.gemini_client import gemini_client
from utils.web_search import web_searcher
# Import backend client for advanced features (optional)
try:
    from api.client import backend_client
    BACKEND_AVAILABLE = True
except ImportError:
    BACKEND_AVAILABLE = False

import numpy as np

# Initialize components
supabase = create_supabase_client()

def store_embedding(document_text: str, embedding: np.ndarray, source: str = "user"):
    """Store document embedding in Supabase."""
    try:
        # Convert embedding to list for JSON serialization
        embedding_list = embedding.tolist()
        
        # Insert into Supabase
        data = supabase.table("document_embeddings").insert({
            "document_text": document_text,
            "embedding": embedding_list,
            "source": source
        }).execute()
        
        return data
    except Exception as e:
        st.error(f"Error storing embedding: {str(e)}")
        return None

def find_similar_documents(query_embedding: np.ndarray, limit: int = 5):
    """Find similar documents using cosine similarity."""
    try:
        # Convert embedding to list
        query_embedding_list = query_embedding.tolist()
        
        # Use the match_documents function for similarity search
        response = supabase.rpc("match_documents", {
            "query_embedding": query_embedding_list,
            "match_threshold": 0.1,
            "match_count": limit
        }).execute()
        
        return response.data
    except Exception as e:
        st.error(f"Error finding similar documents: {str(e)}")
        return []

def store_chat_history(user_message: str, bot_response: str, user_embedding: np.ndarray, bot_embedding: np.ndarray):
    """Store chat history in Supabase."""
    try:
        # Convert embeddings to lists for JSON serialization
        user_embedding_list = user_embedding.tolist()
        bot_embedding_list = bot_embedding.tolist()
        
        # Get user ID from session state or use anonymous
        user_id = st.session_state.get("user_id", "anonymous")
        
        # Insert into Supabase
        data = supabase.table("chat_history").insert({
            "user_id": user_id,
            "message": user_message,
            "response": bot_response,
            "message_embedding": user_embedding_list,
            "response_embedding": bot_embedding_list
        }).execute()
        
        return data
    except Exception as e:
        st.error(f"Error storing chat history: {str(e)}")
        return None

def main():
    st.set_page_config(
        page_title="AdamAI Chatbot",
        page_icon="🤖",
        layout="wide"
    )
    
    # Apply white and blue theme
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700&family=Exo+2:wght@300;400;500&display=swap');
        
        body {
            font-family: 'Exo 2', sans-serif;
            background-color: #ffffff;
            color: #000000;
            margin: 0;
            padding: 0;
        }
        
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Orbitron', sans-serif;
            color: #0066cc;
            font-weight: 600;
            margin-top: 0;
            margin-bottom: 0;
        }
        
        .stApp {
            background-color: #ffffff;
            margin: 0;
            padding: 0;
        }
        
        header.stHeader {
            background-color: #ffffff !important;
        }
        
        .futuristic-header {
            background: #f0f8ff;
            border: 1px solid #0066cc;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0, 102, 204, 0.2);
            padding: 8px;
            margin-bottom: 5px;
            text-align: center;
        }
        
        .futuristic-card {
            background: #f8f9fa;
            border: 1px solid #0066cc;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0, 102, 204, 0.1);
            padding: 10px;
            margin-bottom: 5px;
        }
        
        .chat-container {
            background: #ffffff;
            border: 1px solid #0066cc;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0, 102, 204, 0.1);
            padding: 8px;
            height: 1vh;
            overflow-y: auto;
        }
        
        .chat-message {
            border: 1px solid #0066cc;
            border-radius: 6px;
            padding: 6px;
            margin: 3px 0;
            animation: fadeIn 0.2s ease-in;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(3px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .user-message {
            background: #e6f2ff;
            margin-left: 2%;
            border-left: 2px solid #0066cc;
            box-shadow: 0 0 3px rgba(0, 102, 204, 0.1);
        }
        
        .bot-message {
            background: #f0f8ff;
            margin-right: 2%;
            border-left: 2px solid #003366;
            box-shadow: 0 0 3px rgba(0, 51, 102, 0.1);
        }
        
        .input-container {
            background: #f8f9fa;
            border: 1px solid #0066cc;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0, 102, 204, 0.1);
            padding: 8px;
            width: 100%;
            margin-top: 5px;
            margin-bottom: 5px;
        }
        
        .stTextInput > div > div > input {
            background: #ffffff;
            border: 1px solid #0066cc;
            border-radius: 4px;
            color: #000000;
            padding: 8px;
            box-shadow: inset 0 0 3px rgba(0, 102, 204, 0.1);
            height: auto;
        }
        
        .stButton > button {
            background: #0066cc;
            border: 1px solid #0066cc;
            border-radius: 4px;
            color: #ffffff;
            font-family: 'Orbitron', sans-serif;
            font-weight: 600;
            padding: 8px 16px;
            height: auto;
        }
        
        .stButton > button:hover {
            background: #0052a3;
            border: 1px solid #0052a3;
            box-shadow: 0 0 8px rgba(0, 102, 204, 0.3);
        }
        
        p, li {
            color: #000000;
            margin-top: 0;
            margin-bottom: 0;
        }
        
        .typing-indicator {
            color: #666666;
            font-style: italic;
        }
        
        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background-color: #f8f9fa;
            border-right: 1px solid #0066cc;
        }
        
        section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] h1,
        section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] h2,
        section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] h3 {
            color: #0066cc;
        }
        
        section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] p,
        section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] li {
            color: #000000;
        }
        
        /* Interactive elements */
        .chat-message:hover {
            box-shadow: 0 0 5px rgba(0, 102, 204, 0.2);
        }
        
        /* Remove default Streamlit padding */
        .block-container {
            padding-top: 0.5rem;
            padding-bottom: 0.5rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        
        /* Adjust form spacing */
        [data-testid="stForm"] {
            margin: 0;
            padding: 0;
        }
        
        /* Adjust chat message container */
        [data-testid="stChatMessage"] {
            margin: 0;
            padding: 0;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown("<div class='futuristic-header'><h1>🤖 AdamAI Chatbot</h1><p>Powered by Jina Embeddings, Gemini, and Supabase</p></div>", unsafe_allow_html=True)
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Add Adam's greeting if this is the first time
    if not st.session_state.messages:
        adam_greeting = """Hello! I'm Adam, your AI assistant. I'm here to help you with any questions or tasks you might have. 
I can help you with a wide range of topics, from answering questions to assisting with research, 
creative writing, problem-solving, and much more. 

Some of my key capabilities include:
- Accessing and retrieving information from documents
- Performing web searches to find current information
- Providing detailed explanations on complex topics
- Assisting with creative writing and brainstorming
- Helping with technical questions and problem-solving

Feel free to ask me anything, and I'll do my best to assist you! What would you like to talk about today?"""
        
        st.session_state.messages.append({"role": "assistant", "content": adam_greeting})
    
    # Create chat container
    chat_container = st.container()
    with chat_container:
        st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
        
        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(f"<div class='chat-message {message['role']}-message'>{message['content']}</div>", unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # User input at the bottom
    st.markdown("<div class='input-container'>", unsafe_allow_html=True)
    
    # Create a form for the chat input
    with st.form(key='chat_form', clear_on_submit=True):
        user_input = st.text_input("Ask me anything...", key="user_input", label_visibility="collapsed")
        submit_button = st.form_submit_button("Send")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Process user input
    if submit_button and user_input:
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Display user message
        with chat_container:
            with st.chat_message("user"):
                st.markdown(f"<div class='chat-message user-message'>{user_input}</div>", unsafe_allow_html=True)
            
            # Display typing indicator
            with st.chat_message("assistant"):
                typing_indicator = st.empty()
                typing_indicator.markdown("<div class='chat-message bot-message typing-indicator'>Thinking...</div>", unsafe_allow_html=True)
        
        # Generate response
        with st.spinner(""):
            # Prepare messages for chat history
            # Include previous conversation in the messages sent to the model
            chat_messages = []
            for msg in st.session_state.messages[:-1]:  # Exclude the current user message
                chat_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            # Add the current user message
            chat_messages.append({
                "role": "user",
                "content": user_input
            })
            
            # Get embedding for the query
            query_embedding = embedder.get_embedding(user_input)
            
            # Find similar documents
            similar_docs = find_similar_documents(query_embedding)
            
            # Get context from similar documents
            context = ""
            if similar_docs:
                context = "Relevant information:\n"
                for doc in similar_docs:
                    context += f"- {doc['document_text']}\n"
            
            # Get web search context
            search_context = web_searcher.get_search_context(user_input)
            context += f"\n{search_context}"
            
            # Add context to the first message if there's any
            if context:
                if chat_messages:
                    chat_messages[0]["content"] = f"{context}\n\n{chat_messages[0]['content']}"
                else:
                    chat_messages.append({"role": "user", "content": f"{context}\n\n{user_input}"})
            
            # Generate response using Gemini with chat history
            response = gemini_client.chat(chat_messages)
            
            # Get embedding for the response
            response_embedding = embedder.get_embedding(response)
            
            # Store the interaction
            st.session_state.messages.append({"role": "assistant", "content": response})
            
            # Update the UI with the response
            with chat_container:
                with st.chat_message("assistant"):
                    typing_indicator.empty()  # Remove typing indicator
                    st.markdown(f"<div class='chat-message bot-message'>{response}</div>", unsafe_allow_html=True)
            
            # Store the query and its embedding
            store_embedding(user_input, query_embedding, "user_query")
            
            # Store chat history
            store_chat_history(user_input, response, query_embedding, response_embedding)

if __name__ == "__main__":
    main()