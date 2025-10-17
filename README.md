# Knowledge Assistant - RAG Application UI

A professional Streamlit-based user interface for a RAG (Retrieval-Augmented Generation) application that allows users to interact with documents, websites, and generate knowledge graphs.

## Features

- 📝 Document upload (PDF, DOCX, PPTX, Images)
- 🌐 Website content extraction
- 💬 Chat interface for querying documents
- 📄 Automatic summarization of uploaded content
- 🔊 Text-to-speech for summaries
- 🌐 Interactive knowledge graph generation
- 🎨 Modern, responsive UI with professional styling

## Installation

1. Clone this repository
2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```
2. Open your browser and navigate to `http://localhost:8501`
3. Upload documents or add website URLs in the sidebar
4. Use the chat interface to ask questions about your documents
5. Generate summaries and explore the knowledge graph

## Project Structure

- `app.py` - Main Streamlit application
- `requirements.txt` - Python dependencies
- `README.md` - This file

## Customization

You can customize the application by:

1. Modifying the UI in `app.py`
2. Adding new file type handlers in the `extract_text_from_file` function
3. Integrating with your RAG backend by replacing the placeholder summarization logic

## Dependencies

- Streamlit
- PyPDF2
- python-pptx
- docx2txt
- gTTS
- beautifulsoup4
- networkx
- pyvis

## License

This project is open source and available under the MIT License.
