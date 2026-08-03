import io
import logging
from typing import Union, BinaryIO

logger = logging.getLogger(__name__)

def extract_text_from_pdf(pdf_source: Union[bytes, BinaryIO, str]) -> str:
    """
    Extracts text from PDF bytes or file path using PyPDF with fallback to pdfplumber or text decode.
    """
    extracted_text = ""
    
    # Handle string path
    if isinstance(pdf_source, str):
        try:
            with open(pdf_source, "rb") as f:
                content = f.read()
            pdf_source = content
        except Exception as e:
            logger.warning(f"Could not open file path {pdf_source}: {e}")
            return pdf_source  # return raw string assuming it might already be text

    # Handle BytesIO
    if isinstance(pdf_source, bytes):
        pdf_file = io.BytesIO(pdf_source)
    else:
        pdf_file = pdf_source

    # Try PyPDF
    try:
        import pypdf
        reader = pypdf.PdfReader(pdf_file)
        pages = []
        for page in reader.pages:
            t = page.extract_text()
            if t:
                pages.append(t)
        extracted_text = "\n".join(pages)
    except Exception as e:
        logger.warning(f"pypdf extraction failed: {e}")

    # Fallback to pdfplumber if empty
    if not extracted_text.strip():
        try:
            import pdfplumber
            if isinstance(pdf_source, bytes):
                pdf_file.seek(0)
            with pdfplumber.open(pdf_file) as pdf:
                pages = [p.extract_text() for p in pdf.pages if p.extract_text()]
                extracted_text = "\n".join(pages)
        except Exception as e:
            logger.warning(f"pdfplumber extraction failed: {e}")

    # Final fallback if bytes passed was UTF-8 plain text
    if not extracted_text.strip() and isinstance(pdf_source, bytes):
        try:
            extracted_text = pdf_source.decode("utf-8", errors="ignore")
        except Exception:
            pass

    return extracted_text.strip()
