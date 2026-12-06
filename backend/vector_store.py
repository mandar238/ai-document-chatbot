
from pathlib import Path

from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import (
    HuggingFaceEmbeddings
)

from backend.config import (
    OPENAI_API_KEY,
    OPENAI_EMBEDDING_MODEL,
)


# Vector database directory
BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_DB_DIR = BASE_DIR / "vector_db"

VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)


def get_embeddings():
    """
    Initialize Hugging Face embedding model.
    """

    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )


def create_vector_store(chunks, document_id):
    """
    Convert text chunks into embeddings
    and store them in FAISS.
    """

    if not chunks:
        raise ValueError("No chunks available for embedding.")

    embeddings = get_embeddings()

    documents = []

    for chunk in chunks:

        document = Document(
            page_content=chunk["text"],
            metadata={
                "document_id": document_id,
                "chunk_id": chunk["chunk_id"],
                "chunk_index": chunk["chunk_index"],
                "page": chunk["page"]
            }
        )

        documents.append(document)

    # Generate embeddings and create FAISS index
    vector_store = FAISS.from_documents(
        documents=documents,
        embedding=embeddings
    )

    # Save FAISS index
    save_path = VECTOR_DB_DIR / document_id

    vector_store.save_local(str(save_path))

    return {
        "document_id": document_id,
        "total_vectors": len(documents),
        "index_path": str(save_path)
    }


def load_vector_store(document_id):
    """
    Load an existing FAISS index.
    """

    save_path = VECTOR_DB_DIR / document_id

    if not save_path.exists():
        raise FileNotFoundError(
            "FAISS index not found for this document."
        )

    embeddings = get_embeddings()

    vector_store = FAISS.load_local(
        str(save_path),
        embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store


def search_similar_chunks(document_id, query, k=4):
    """
    Search FAISS for relevant document chunks.
    """

    vector_store = load_vector_store(document_id)

    results = vector_store.similarity_search_with_score(
        query,
        k=k
    )

    search_results = []

    for document, distance in results:

        search_results.append({
            "text": document.page_content,
            "page": document.metadata.get("page"),
            "chunk_id": document.metadata.get("chunk_id"),
            "chunk_index": document.metadata.get("chunk_index"),
            "distance": float(distance)
        })

    return search_results
