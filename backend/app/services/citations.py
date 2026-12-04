import re
from app.services import repository

def _norm(s): return re.sub(r"\s+", " ", s).strip().lower()

def verify(conn, doc_id, section, quote) -> dict:
    """Checks document exists, section exists, and quote appears verbatim in that section."""
    base = {"doc_id": doc_id, "section": section}
    if not repository.get_document(conn, doc_id):
        return {**base, "status": "rejected", "reason": "Cited document does not exist."}
    sec = repository.get_section(conn, doc_id, section)
    if not sec:
        return {**base, "status": "rejected", "reason": f"Section '{section}' not found in document."}
    if not quote or not quote.strip():
        return {**base, "status": "unresolved", "reason": "No supporting quotation supplied."}
    if _norm(quote) not in _norm(sec["text"]):
        return {**base, "status": "rejected", "reason": "Quotation does not appear in the cited section."}
    return {**base, "status": "verified", "reason": "Quotation matched original text."}
