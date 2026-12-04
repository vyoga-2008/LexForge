import math
import re
from collections import Counter

_tok = re.compile(r"[a-z0-9]+")
def tokens(s): return _tok.findall(s.lower())

def search(conn, query, jurisdictions=None, top_k=5, latest_only=True):
    """TF-IDF ranking; jurisdiction/version metadata filters are applied in SQL."""
    sql = """SELECT s.id sid, s.label, s.text, d.id doc_id, d.name, d.jurisdiction, d.version
             FROM sections s JOIN documents d ON d.id=s.doc_id WHERE 1=1"""
    args = []
    if jurisdictions:
        sql += f" AND d.jurisdiction IN ({','.join('?'*len(jurisdictions))})"; args += list(jurisdictions)
    if latest_only:
        sql += " AND d.version=(SELECT MAX(version) FROM documents WHERE name=d.name AND jurisdiction=d.jurisdiction)"
    rows = [dict(r) for r in conn.execute(sql, args)]
    docs = [Counter(tokens(r["text"])) for r in rows]
    df = Counter(t for d in docs for t in d)
    n = max(len(rows), 1)
    q = Counter(tokens(query))
    scored = []
    for r, d in zip(rows, docs):
        norm = math.sqrt(sum(v * v for v in d.values())) or 1
        score = sum(qc * (d[t] / norm) * math.log(1 + n / df[t]) for t, qc in q.items() if t in d)
        if score > 0:
            scored.append({**r, "score": round(score, 4)})
    return sorted(scored, key=lambda r: -r["score"])[:top_k]
