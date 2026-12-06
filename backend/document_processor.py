
from pypdf import PdfReader
from io import BytesIO


def extract_text_from_pdf(file_content: bytes):
    """
    Extract text from PDF file content.
    """

    try:
        pdf_file = BytesIO(file_content)

        reader = PdfReader(pdf_file)

        extracted_pages = []

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text() or ""

            if text.strip():
                extracted_pages.append({
                    "page": page_number,
                    "text": text
                })

        if not extracted_pages:
            raise ValueError(
                "No readable text found in the PDF. "
                "The document may be scanned or image-based."
            )

        return extracted_pages

    except Exception as e:
        raise ValueError(f"PDF extraction failed: {str(e)}")
