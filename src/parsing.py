import io
import re
from typing import List
import PyPDF2

BULLET_PATTERNS = [
    r"^\s*[-•]\s+",
    r"^\s*\*\s+",
    r"^\s*\d+\.\s+",
]

def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
    parts = []
    for page in pdf_reader.pages:
        parts.append((page.extract_text() or "").strip())
    return "\n".join([p for p in parts if p]).strip()

def looks_like_bullet(line: str) -> bool:
    return any(re.match(p, line) for p in BULLET_PATTERNS)

def extract_bullets(text: str, limit: int = 12) -> List[str]:
    bullets: List[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if looks_like_bullet(line):
            cleaned = re.sub(r"^\s*([-•]|\*|\d+\.)\s+", "", line).strip()
            if len(cleaned) >= 20:
                bullets.append(cleaned)
        if len(bullets) >= limit:
            break
    return bullets
