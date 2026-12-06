# AI Document Chatbot (RAG) — Stage 1

Stage 1 includes the project structure, configuration loading, a FastAPI
health-check API, and a Streamlit frontend that checks the backend connection.

## Requirements

- Python 3.11 or 3.12 recommended
- An OpenAI API key for later stages (Stage 1 does not call OpenAI yet)

## Setup on Windows PowerShell

```powershell
# Open this folder in VS Code, then run:
python -m venv venv
.\venv\Scripts\Activate.ps1

# If PowerShell blocks activation, run this for the current terminal only:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

# Create your local environment file:
Copy-Item .env.example .env
# Edit .env and add your OpenAI API key when ready.
```

## Run the backend

From the project root, in Terminal 1:

```powershell
python -m uvicorn backend.main:app --reload
```

Open:
- http://127.0.0.1:8000/
- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/docs

## Run the frontend

From the project root, in Terminal 2:

```powershell
streamlit run frontend/app.py
```

Open http://localhost:8501 and click **Check Backend Connection**.

## Project structure

```text
ai_document_chatbot_stage1/
├── backend/
│   ├── __init__.py
│   ├── config.py
│   └── main.py
├── frontend/
│   └── app.py
├── uploaded_documents/
├── vector_db/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

The `uploaded_documents` and `vector_db` folders are placeholders for later stages.
The real `.env` file is intentionally not included; copy `.env.example` to `.env`
and keep your API key private.
