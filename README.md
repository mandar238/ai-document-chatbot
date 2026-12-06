# AI Document Chatbot (RAG)

## Project Overview

AI Document Chatbot is a Python-based Retrieval-Augmented Generation (RAG) application. It allows users to upload PDF documents, extract their text, generate vector embeddings, store them in FAISS, and retrieve relevant information through similarity search.

## Technologies Used

- Python
- FastAPI
- Streamlit
- LangChain
- Sentence Transformers
- FAISS
- PyPDF

## Key Features

- PDF document upload
- PDF text extraction
- Automatic text chunking
- Local embedding generation
- FAISS vector database
- Similarity-based document search
- FastAPI backend
- Streamlit frontend
- No OpenAI API key required for local embeddings and retrieval

## Project Structure

```text
ai_document_chatbot_stage1/
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── document_processor.py
│   ├── chunk_processor.py
│   └── vector_store.py
├── frontend/
│   └── app.py
├── uploaded_documents/
├── vector_db/
├── .env
├── .env.example
├── .gitignore
└── requirements.txt
```

## Installation

Create a virtual environment:

```powershell
py -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```env
BACKEND_URL=http://127.0.0.1:8000
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

## Run the Backend

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## Run the Frontend

Open another terminal:

```powershell
python -m streamlit run frontend/app.py
```

Frontend URL:

http://localhost:8501

## RAG Workflow

1. Upload a PDF document.
2. Extract text from the PDF.
3. Divide text into smaller chunks.
4. Generate embeddings using Sentence Transformers.
5. Store embeddings in FAISS.
6. Submit a question.
7. Retrieve the most relevant text chunks.

## Future Enhancements

- Ollama-based local LLM integration
- Conversational chat history
- OCR for scanned PDFs
- Multiple-document search
- User authentication
- Document management

## Author

**Mandar Hendre**

GitHub: https://github.com/mandar238

LinkedIn: https://www.linkedin.com/in/mandar-hendre-b5747436/
