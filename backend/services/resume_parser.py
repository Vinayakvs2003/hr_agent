import io
import pdfplumber
from docx import Document


class ResumeParser:
    """Parses resume files (PDF/DOCX) into plain text."""

    @staticmethod
    async def parse(file_bytes: bytes, filename: str) -> str:
        ext = filename.lower().split(".")[-1]
        if ext == "pdf":
            return ResumeParser._parse_pdf(file_bytes)
        elif ext in ("docx", "doc"):
            return ResumeParser._parse_docx(file_bytes)
        else:
            return file_bytes.decode("utf-8", errors="ignore")

    @staticmethod
    def _parse_pdf(file_bytes: bytes) -> str:
        text_parts = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        return "\n".join(text_parts)

    @staticmethod
    def _parse_docx(file_bytes: bytes) -> str:
        doc = Document(io.BytesIO(file_bytes))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
