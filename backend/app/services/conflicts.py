from itertools import combinations
from app.services import citations

_RULES = [
    ({"erasure", "retention"}, "high", "Erasure duty vs. mandatory retention duty",
     "Erase all data not covered by the retention duty; segregate and restrict access to the retained records "
     "only for the mandated period, then erase them. Do not suppress the erasure right for other data."),
    ({"localization", "transfer"}, "high", "Data localisation vs. cross-border disclosure/transfer duty",
     "Keep primary storage in-region; serve any lawful disclosure request via a logged, access-controlled "
     "gateway that releases only the data the provision requires."),
]

def detect(conn, obligations) -> list[dict]:
    found, n = [], 0
    for a, b in combinations(obligations, 2):
        if (a["doc_id"], a["section"]) == (b["doc_id"], b["section"]):
            continue
        pair = {a["topic"], b["topic"]}
        for topics, sev, title, res in _RULES:
            if pair == topics:
                n += 1; found.append(_entry(conn, n, a, b, sev, title, res)); break
        else:
            if a["topic"] == b["topic"] == "breach_notification" and a["deadline_hours"] and b["deadline_hours"] \
               and a["deadline_hours"] != b["deadline_hours"]:
                n += 1
                strict = min(a["deadline_hours"], b["deadline_hours"])
                found.append(_entry(conn, n, a, b, "medium", "Differing breach-notification windows",
                    f"Adopt the shortest mandatory window ({strict}h) for all affected jurisdictions."))
    return found

def _entry(conn, n, a, b, sev, title, res):
    ver = [citations.verify(conn, o["doc_id"], o["section"], o["quote"]) for o in (a, b)]
    ok = all(v["status"] == "verified" for v in ver)
    return {"id": f"C-{n:03d}", "title": title, "severity": sev, "regulation_a": _ref(a), "regulation_b": _ref(b),
            "resolution": res, "verification": "verified" if ok else "unresolved"}

def _ref(o): return {k: o[k] for k in ("doc_id", "doc_name", "jurisdiction", "version", "section", "quote", "topic")}
