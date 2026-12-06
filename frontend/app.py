
import os
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv


# Configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
)


st.set_page_config(
    page_title="AI Document Chatbot",
    page_icon="🤖",
    layout="wide"
)


st.title("🤖 AI Document Chatbot")

st.write(
    "Upload your PDF, create embeddings "
    "and search documents using FAISS."
)

st.divider()


# Initialize session state
if "document_id" not in st.session_state:
    st.session_state.document_id = None

if "document_name" not in st.session_state:
    st.session_state.document_name = None


# PDF upload section
st.subheader("1. Upload PDF Document")

uploaded_file = st.file_uploader(
    "Choose your PDF",
    type=["pdf"]
)


if uploaded_file is not None:

    if st.button("Upload and Generate Embeddings"):

        with st.spinner(
            "Extracting text, generating embeddings and saving FAISS index..."
        ):

            try:

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                }

                response = requests.post(
                    f"{BACKEND_URL}/upload-pdf",
                    files=files,
                    timeout=300
                )

                response.raise_for_status()

                result = response.json()

                st.session_state.document_id = result["document_id"]
                st.session_state.document_name = result["filename"]

                st.success(result["message"])

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "PDF Pages",
                    result["pages"]
                )

                col2.metric(
                    "Text Chunks",
                    result["chunk_count"]
                )

                col3.metric(
                    "FAISS Vectors",
                    result["total_vectors"]
                )

                st.caption(
                    f"Document ID: {result['document_id']}"
                )

            except requests.exceptions.HTTPError:

                try:
                    error_message = response.json()["detail"]
                except (ValueError, KeyError):
                    error_message = response.text

                st.error(f"Upload failed: {error_message}")

            except requests.exceptions.RequestException as e:

                st.error(f"Backend connection error: {e}")


# Display current document
if st.session_state.document_id:

    st.divider()

    st.subheader("2. Document Information")

    st.success(
        f"Active document: {st.session_state.document_name}"
    )

    st.caption(
        f"Document ID: {st.session_state.document_id}"
    )

    st.divider()

    # Semantic search
    st.subheader("3. Search Your Document")

    query = st.text_input(
        "Enter your question",
        placeholder="Example: What is artificial intelligence?"
    )

    number_of_results = st.slider(
        "Number of search results",
        min_value=1,
        max_value=10,
        value=4
    )

    if st.button("Search Document"):

        if not query.strip():

            st.warning("Please enter a question.")

        else:

            with st.spinner("Searching FAISS vector database..."):

                try:

                    payload = {
                        "document_id": st.session_state.document_id,
                        "query": query,
                        "k": number_of_results
                    }

                    response = requests.post(
                        f"{BACKEND_URL}/search",
                        json=payload,
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.success(
                        f"Found {result['total_results']} relevant chunks."
                    )

                    for index, item in enumerate(
                        result["results"],
                        start=1
                    ):

                        with st.expander(
                            f"Result {index} - Page {item['page']}"
                        ):

                            st.write(item["text"])

                            st.caption(
                                f"Chunk ID: {item['chunk_id']}"
                            )

                            st.caption(
                                f"L2 Distance: {item['distance']:.4f}"
                            )

                except requests.exceptions.HTTPError:

                    try:
                        error_message = response.json()["detail"]
                    except (ValueError, KeyError):
                        error_message = response.text

                    st.error(f"Search failed: {error_message}")

                except requests.exceptions.RequestException as e:

                    st.error(f"Backend connection error: {e}")


st.divider()


# Backend status
st.subheader("Backend Status")

if st.button("Check Backend"):

    try:

        response = requests.get(
            f"{BACKEND_URL}/health",
            timeout=5
        )

        response.raise_for_status()

        st.success("Backend is running!")

    except requests.exceptions.RequestException as e:

        st.error(f"Backend connection failed: {e}")
