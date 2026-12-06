
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from uuid import uuid4


# Chunk configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def create_text_chunks(extracted_pages, document_id):
    """
    Convert extracted PDF pages into smaller text chunks.
    Preserve document ID and page number as metadata.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""]
    )

    # Convert extracted pages into LangChain Documents
    documents = []

    for page_data in extracted_pages:

        document = Document(
            page_content=page_data["text"],
            metadata={
                "document_id": document_id,
                "page": page_data["page"]
            }
        )

        documents.append(document)

    # Split documents into chunks
    split_documents = splitter.split_documents(documents)

    # Prepare final chunk output
    chunks = []

    for index, doc in enumerate(split_documents, start=1):

        chunks.append({
            "chunk_id": str(uuid4()),
            "document_id": document_id,
            "chunk_index": index,
            "page": doc.metadata["page"],
            "text": doc.page_content,
            "character_count": len(doc.page_content)
        })

    return chunks
