import json
from pathlib import Path
from typing import Dict
import pymupdf as fitz  # PyMuPDF for PDF text extraction       

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"


def _load_department_data(dept_name: str) -> Dict[str, str]:
    """Loads department knowledge from <dept_name>.json or <dept_name>.pdf inside knowledge/."""
    json_path = KNOWLEDGE_DIR / f"{dept_name}.json"
    pdf_path = KNOWLEDGE_DIR / f"{dept_name}.pdf"

    if json_path.exists():
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)

    if pdf_path.exists():
        chunks: Dict[str, str] = {}
        with fitz.open(pdf_path) as doc:
            for idx, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                if text:
                    chunks[f"page_{idx}"] = text
        return chunks

    return {}


def _search_kb(dept_name: str, query: str) -> str:
    """Searches local JSON/PDF department records and returns matching entries."""
    kb = _load_department_data(dept_name)
    if not kb:
        return f"No local knowledge file found for '{dept_name}'."

    q_words = [w for w in query.lower().split() if len(w) > 2]
    matches = [
        content
        for key, content in kb.items()
        if any(word in key.lower() or word in content.lower() for word in q_words)
    ]

    if matches:
        return "\n\n".join(matches[:3])

    return (
        f"No exact match found in the {dept_name} department records for '{query}'. "
        "Please advise the student to contact the department office directly."
    )


# --- Department Lookup Tools for AutoGen Agents ---

def query_admin_records(topic: str) -> str:
    """Look up official college administration info on tuition fees, bonafide certificates, ID cards, and office hours."""
    return _search_kb("admin", topic)


def query_it_support(issue: str) -> str:
    """Look up campus IT support info on Wi-Fi access, password resets, student software licenses, and computer lab hours."""
    return _search_kb("it", issue)


def query_admissions(inquiry: str) -> str:
    """Look up college admissions info on application deadlines, eligibility criteria, scholarships, and required documents."""
    return _search_kb("admission", inquiry)


def query_career_services(inquiry: str) -> str:
    """Look up career cell info on campus placements, internships, resume reviews, mock interviews, and recruiters."""
    return _search_kb("career", inquiry)


def query_learning_hub(inquiry: str) -> str:
    """Look up academic support info on Central Library hours, book borrowing, peer tutoring, LMS access, and past exam papers."""
    return _search_kb("learning_hub", inquiry)


def query_sports_complex(inquiry: str) -> str:
    """Look up campus sports info on courts, gym registration, complex timings, and university team trials."""
    return _search_kb("sports", inquiry)