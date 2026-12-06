
from pathlib import Path
from uuid import uuid4, UUID

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

from backend.document_processor import extract_text_from_pdf
from backend.chunk_processor import create_text_chunks

from backend.vector_store import (
    create_vector_store,
    search_similar_chunks
)


app = FastAPI(
    title="AI Document Chatbot API",
    description="PDF processing, embeddings and FAISS search",
    version="1.0.0"
)


BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "uploaded_documents"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024


class SearchRequest(BaseModel):

    document_id: str

    query: str = Field(min_length=1, max_length=2000)

    k: int = Field(default=4, ge=1, le=10)


def validate_document_id(document_id):

    try:
        return str(UUID(document_id))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID."
        )


@app.get("/")
def home():

    return {
        "message": "Welcome to AI Document Chatbot API",
        "status": "Running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "AI Document Chatbot"
    }


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    try:

        if Path(file.filename or "").suffix.lower() != ".pdf":

            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        file_content = await file.read()

        if not file_content:

            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if len(file_content) > MAX_FILE_SIZE:

            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 10 MB."
            )

        if not file_content.startswith(b"%PDF-"):

            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        document_id = str(uuid4())

        saved_filename = f"{document_id}.pdf"

        file_path = UPLOAD_DIR / saved_filename

        # Step 1: Extract PDF text
        extracted_pages = extract_text_from_pdf(file_content)

        # Step 2: Create text chunks
        chunks = create_text_chunks(
            extracted_pages,
            document_id
        )

        # Step 3: Generate embeddings and save FAISS index
        vector_result = create_vector_store(
            chunks,
            document_id
        )

        # Step 4: Save original PDF after successful indexing
        file_path.write_bytes(file_content)

        full_text = "\n\n".join(
            f"Page {page['page']}:\n{page['text']}"
            for page in extracted_pages
        )

        return {
            "success": True,
            "document_id": document_id,
            "filename": file.filename,
            "pages": len(extracted_pages),
            "character_count": len(full_text),
            "chunk_count": len(chunks),
            "total_vectors": vector_result["total_vectors"],
            "vector_database": "FAISS",
            "extracted_text": full_text,
            "message": "PDF processed and stored in FAISS successfully."
        }

    except HTTPException:
        raise

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )

    finally:

        await file.close()


@app.post("/search")
def search_documents(request: SearchRequest):

    document_id = validate_document_id(
        request.document_id
    )

    try:

        results = search_similar_chunks(
            document_id=document_id,
            query=request.query,
            k=request.k
        )

        return {
            "success": True,
            "query": request.query,
            "total_results": len(results),
            "results": results
        }

    except FileNotFoundError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )
