import re
from app.services import repository

TOPICS = {
    "erasure": ["erase", "erasure", "delete", "deletion"],
    "retention": ["retain", "retention", "preserve", "keep records", "kept for"],
    "localization": ["stored within", "remain within", "stored in", "localised", "localized"],
    "transfer": ["transfer", "disclose", "make available", "provide access"],
    "breach_notification": ["breach", "notify the authority", "notification"],
}
_MODAL = re.compile(r"\b(shall not|must not|shall|must)\b", re.I)
_DEADLINE = re.compile(r"within\s+(\d+)\s+(hours?|days?)", re.I)

def _sentences(text): return [s.strip() for s in re.split(r"(?<=[.;])\s+", text) if s.strip()]

def extract(conn, doc) -> list[dict]:
    out = []
    for sec in repository.sections_of(conn, doc["id"]):
        for sent in _sentences(sec["text"]):
            m = _MODAL.search(sent)
            if not m:
                continue
            low = sent.lower()
            dl = _DEADLINE.search(sent)
            hours = int(dl.group(1)) * (24 if dl.group(2).lower().startswith("day") else 1) if dl else None
            for topic, kws in TOPICS.items():
                if any(k in low for k in kws):
                    out.append({"doc_id": doc["id"], "doc_name": doc["name"], "jurisdiction": doc["jurisdiction"],
                                "version": doc["version"], "section": sec["label"], "topic": topic,
                                "prohibition": "not" in m.group(1).lower(), "deadline_hours": hours,
                                "quote": sent})
    return out
