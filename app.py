import os
import streamlit as st
from streamlit_chat import message
from gtts import gTTS
import base64
from io import BytesIO
from PIL import Image

def image_to_base64(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode('utf-8')

# Load and encode avatars
USER_AVATAR = f"data:image/jpeg;base64,{image_to_base64('PHOTO.jpg')}"
BOT_AVATAR = f"data:image/jpeg;base64,{image_to_base64('openai-logo.jpg')}"
import requests
from bs4 import BeautifulSoup
import PyPDF2
import docx2txt
from pptx import Presentation
import tempfile
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
from streamlit_option_menu import option_menu
from streamlit_extras.stylable_container import stylable_container

# Page configuration
st.set_page_config(
    page_title="Knowledge Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 5px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.3s;
    }
    
    /* Chat message styling */
    .chat-container {
        margin: 15px 0;
    }
    .user-message {
        display: flex;
        justify-content: flex-end;
        margin-bottom: 15px;
    }
    .bot-message {
        display: flex;
        margin-bottom: 15px;
    }
    .message-bubble {
        max-width: 70%;
        padding: 10px 15px;
        border-radius: 18px;
        line-height: 1.4;
    }
    .user-bubble {
        background: #e3f2fd;
        margin-left: 10px;
    }
    .bot-bubble {
        background: #f0f2f6;
        margin-right: 10px;
    }
    .avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        object-fit: cover;
    }
    }
    .stButton>button:hover {
        background-color: #45a049;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    .stTextInput>div>div>input {
        border-radius: 20px;
        padding: 10px 15px;
    }
    .stFileUploader>div>div {
        border: 2px dashed #4CAF50;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre;
        background-color: #f0f2f6;
        border-radius: 10px 10px 0 0;
        gap: 1px;
        padding: 0 20px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #4CAF50;
        color: white;
    }
    .summary-box {
        background-color: #e8f5e9;
        border-left: 5px solid #4CAF50;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .audio-player {
        width: 100%;
        margin: 1rem 0;
    }
    """, unsafe_allow_html=True)

# Initialize session state
if 'generated' not in st.session_state:
    st.session_state['generated'] = []
if 'past' not in st.session_state:
    st.session_state['past'] = []
if 'documents' not in st.session_state:
    st.session_state['documents'] = []
if 'websites' not in st.session_state:
    st.session_state['websites'] = []

# Function to extract text from different file types
def extract_text_from_file(file):
    text = ""
    file_extension = file.name.split('.')[-1].lower()
    
    try:
        if file_extension == 'pdf':
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() or ""
                
        elif file_extension == 'docx':
            text = docx2txt.process(file)
            
        elif file_extension in ['pptx', 'ppt']:
            prs = Presentation(file)
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
                        
        elif file_extension in ['jpg', 'jpeg', 'png']:
            # For images, we'll just store the filename for now
            # In a real RAG system, you'd use OCR or a vision model here
            text = f"[Image: {file.name}]"
            
    except Exception as e:
        st.error(f"Error processing {file.name}: {str(e)}")
        return None
        
    return text

# Function to extract text from website
def extract_text_from_url(url):
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.extract()
        text = soup.get_text(separator=' ', strip=True)
        return text
    except Exception as e:
        st.error(f"Error processing URL {url}: {str(e)}")
        return None

# Function to generate knowledge graph
def generate_knowledge_graph(texts):
    # Simple keyword extraction and relationship mapping
    # In a real implementation, you'd use NLP techniques
    G = nx.Graph()
    
    # Add nodes and edges based on co-occurrence
    for i, text in enumerate(texts):
        # Simple tokenization (in reality, use NLP for better results)
        words = [word.lower() for word in text.split() if len(word) > 3][:20]  # Limit words for demo
        
        # Add nodes
        for word in words:
            if word not in G:
                G.add_node(word, title=word, group=1)
        
        # Add edges between co-occurring words
        for j in range(len(words)):
            for k in range(j+1, len(words)):
                if G.has_edge(words[j], words[k]):
                    G[words[j]][words[k]]['weight'] += 1
                else:
                    G.add_edge(words[j], words[k], weight=1)
    
    # Create PyVis network
    nt = Network(height="500px", width="100%", bgcolor="#ffffff", font_color="black")
    
    # Add nodes and edges to PyVis
    for node in G.nodes():
        nt.add_node(node, title=node, group=1)
    
    for edge in G.edges():
        nt.add_edge(edge[0], edge[1], value=G[edge[0]][edge[1]]['weight'])
    
    # Save to HTML
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.html')
    nt.save_graph(temp_file.name)
    
    # Read the HTML file
    with open(temp_file.name, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Clean up
    os.unlink(temp_file.name)
    
    return html_content

# Function to convert text to speech
def text_to_speech(text):
    try:
        tts = gTTS(text=text, lang='en')
        fp = BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        return fp
    except Exception as e:
        st.error(f"Error generating speech: {str(e)}")
        return None

def get_mock_response(user_input):
    """Generate a mock response based on user input."""
    import random
    from datetime import datetime
    
    # Sample responses
    responses = {
        "hello": "Hello! I'm your knowledge assistant. I can help you analyze your documents and answer questions about them.",
        "hi": "Hi there! How can I assist you with your documents today?",
        "summary": "Based on the documents you've provided, here's a summary of the key points:\n\n1. The documents discuss various topics related to knowledge management and information retrieval.\n2. Key concepts include RAG (Retrieval-Augmented Generation) and knowledge graphs.\n3. The importance of document processing and analysis is highlighted throughout the materials.\n\nWould you like me to elaborate on any of these points?",
        "rag": "RAG (Retrieval-Augmented Generation) is a powerful AI technique that combines the benefits of retrieval-based and generative models. It works by first retrieving relevant documents or information and then using a language model to generate a response based on that information.\n\nKey benefits include:\n- More accurate and up-to-date responses\n- Ability to cite sources\n- Reduced hallucination compared to pure generation models",
        "knowledge graph": "A knowledge graph is a knowledge base that uses a graph-structured data model to integrate information. In the context of document analysis, it can be used to:\n\n1. Identify entities (people, places, things)\n2. Extract relationships between entities\n3. Visualize connections in your documents\n\nYou can explore the knowledge graph visualization by clicking the 'Open Knowledge Graph' button in the sidebar.",
        "how are you": "I'm just a computer program, so I don't have feelings, but I'm functioning perfectly! How can I assist you with your documents today?",
        "help": "I can help you with:\n\n- Answering questions about your documents\n- Generating summaries of your content\n- Creating knowledge graphs from your documents\n- Extracting key information\n\nJust upload your documents and ask me anything!",
        "thank": "You're welcome! Let me know if you need any more assistance with your documents.",
        "bye": "Goodbye! Feel free to come back if you have more questions about your documents.",
    }
    
    # Default response if no specific match is found
    default_responses = [
        "I've analyzed your documents and found some relevant information. Would you like me to summarize the key points?",
        "That's an interesting question about your documents. Based on my analysis, I can provide some insights.",
        "I can help you explore that topic further in your documents. Would you like me to search for specific information?",
        "The documents you've uploaded contain relevant information about this topic. Let me know if you'd like me to elaborate.",
        "I've processed your documents and can provide information on that subject. What specific aspect would you like to know more about?"
    ]
    
    # Check for specific keywords in the user input
    user_input_lower = user_input.lower()
    
    # Check for exact matches first
    for key in responses:
        if user_input_lower == key:
            return responses[key]
    
    # Check for partial matches
    for key in responses:
        if key in user_input_lower and len(key) > 3:  # Only check for keywords with more than 3 characters
            return responses[key]
    
    # If no specific match, return a random default response
    return random.choice(default_responses)

# Main App
def main():
    st.title("🤖 Knowledge Assistant")
    st.markdown("---")
    
    # Sidebar for document and website management
    with st.sidebar:
        st.header("📚 Knowledge Sources")
        
        # Document uploader
        uploaded_files = st.file_uploader(
            "Upload documents (PDF, DOCX, PPTX, Images)",
            type=['pdf', 'docx', 'pptx', 'jpg', 'jpeg', 'png'],
            accept_multiple_files=True
        )
        
        # Website input
        with st.form("website_form"):
            website_url = st.text_input("Add a website URL:", placeholder="https://example.com")
            add_website = st.form_submit_button("Add Website")
            
            if add_website and website_url:
                if website_url not in st.session_state.websites:
                    st.session_state.websites.append(website_url)
                    st.success(f"Added website: {website_url}")
                else:
                    st.warning("This website has already been added.")
        
        # Display added documents and websites
        st.subheader("📂 Added Sources")
        
        if uploaded_files:
            st.write("**Documents:**")
            for file in uploaded_files:
                st.caption(f"📄 {file.name}")
        
        if st.session_state.websites:
            st.write("**Websites:**")
            for url in st.session_state.websites:
                st.caption(f"🌐 {url}")
        
        # Add a button to open the knowledge graph HTML
        st.markdown("---")
        st.subheader("🧠 Knowledge Graph")
        if st.button("Open Knowledge Graph", use_container_width=True):
            import webbrowser
            import os
            # Get the absolute path to the HTML file
            html_path = os.path.abspath("knowledge_graph.html")
            # Open in default browser
            webbrowser.open(f'file://{html_path}')
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Chat interface
        st.subheader("💬 Chat with your documents")
        
        # Chat input
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_area("Ask a question about your documents:", height=100, 
                                   placeholder="Type your question here...", key="user_input")
            submit_button = st.form_submit_button("Send")
        
        # Process form submission
        if submit_button and user_input:
            # Add user message to chat history
            st.session_state.past.append(user_input)
            
            # Generate mock response
            with st.spinner("Analyzing your question..."):
                response = get_mock_response(user_input)
                st.session_state.generated.append(response)
        
        # Display chat history (newest conversations at the top)
        if st.session_state['generated']:
            # Get the total number of message pairs
            num_pairs = len(st.session_state['generated'])
            
            # Display message pairs in reverse order (newest first)
            for i in reversed(range(num_pairs)):
                # Create a container for each conversation pair
                with st.container():
                    # User message with custom avatar
                    st.markdown(f"""
                    <div style="display: flex; margin-bottom: 15px; justify-content: flex-end;">
                        <div style="background: #e3f2fd; padding: 10px 15px; border-radius: 18px; max-width: 80%;">
                            {st.session_state['past'][i]}
                        </div>
                        <img src="{USER_AVATAR}" style="width: 40px; height: 40px; border-radius: 50%; margin-left: 10px; object-fit: cover;">
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Bot response with custom avatar
                    bot_response = st.session_state["generated"][i]
                    st.markdown(f"""
                    <div style="display: flex; margin-bottom: 15px;">
                        <img src="{BOT_AVATAR}" style="width: 40px; height: 40px; border-radius: 50%; margin-right: 10px; object-fit: cover;">
                        <div style="background: #f0f2f6; padding: 10px 15px; border-radius: 18px; max-width: 80%;">
                            {bot_response}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Generate and add audio player for the bot response
                    audio = text_to_speech(bot_response)
                    if audio:
                        audio_base64 = base64.b64encode(audio.read()).decode('utf-8')
                        audio_html = f"""
                        <div style="margin: 5px 0 15px 55px;">
                            <audio controls style="width: 100%; max-width: 400px; height: 36px;">
                                <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
                                Your browser does not support the audio element.
                            </audio>
                            <a href="data:audio/mp3;base64,{audio_base64}" 
                               download="response_{i}.mp3" 
                               style="margin-left: 10px; color: #4CAF50; text-decoration: none;"
                               title="Download Audio">
                                ⬇️
                            </a>
                        </div>
                        """
                        st.markdown(audio_html, unsafe_allow_html=True)
                    
                    # Add some spacing between conversation pairs
                    st.markdown("<div style='margin: 15px 0;'></div>", unsafe_allow_html=True)
    
    with col2:
        st.subheader("🔍 Actions")
        
        # Summarize button
        if st.button("📝 Summarize Documents", use_container_width=True):
            all_texts = []
            
            # Process uploaded files
            if uploaded_files:
                for file in uploaded_files:
                    text = extract_text_from_file(file)
                    if text:
                        all_texts.append(text)
            
            # Process websites
            if st.session_state.websites:
                for url in st.session_state.websites:
                    text = extract_text_from_url(url)
                    if text:
                        all_texts.append(text)
            
            if all_texts:
                # In a real implementation, you would use your RAG model here
                # For demo, we'll just show a simple summary
                combined_text = " ".join(all_texts)
                words = combined_text.split()
                summary = " ".join(words[:200]) + "..."  # Simple first 200 words as summary
                
                st.session_state['summary'] = summary
                
                # Display summary
                with st.expander("📄 Summary", expanded=True):
                    st.markdown(f"<div class='summary-box'>{summary}</div>", unsafe_allow_html=True)
                    
                    # Audio player
                    audio = text_to_speech(summary)
                    if audio:
                        audio_base64 = base64.b64encode(audio.read()).decode('utf-8')
                        audio_html = f"""
                        <audio controls class="audio-player">
                            <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
                            Your browser does not support the audio element.
                        </audio>
                        """
                        st.markdown(audio_html, unsafe_allow_html=True)
                        
                        # Download audio button
                        st.download_button(
                            label="Download Audio",
                            data=audio,
                            file_name="summary.mp3",
                            mime="audio/mp3"
                        )
                
                # Generate knowledge graph button
                if st.button("🌐 Generate Knowledge Graph", use_container_width=True):
                    with st.spinner("Generating knowledge graph..."):
                        graph_html = generate_knowledge_graph(all_texts)
                        
                        # Save to a temporary HTML file and open in a new tab
                        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.html', mode='w', encoding='utf-8')
                        temp_file.write(graph_html)
                        temp_file.close()
                        
                        # Open in a new tab
                        st.markdown(f"""
                        <a href="{temp_file.name}" target="_blank">
                            <button style="width: 100%; padding: 0.5rem; background-color: #4CAF50; color: white; border: none; border-radius: 5px; cursor: pointer;">
                                Open Knowledge Graph in New Tab
                            </button>
                        </a>
                        """, unsafe_allow_html=True)
            else:
                st.warning("Please upload documents or add websites first.")

if __name__ == "__main__":
    main()
