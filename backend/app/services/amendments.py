import difflib
from app.services import repository, obligations as ob, conflicts

def compare(old_text: str, new_text: str) -> list[dict]:
    diff = difflib.unified_diff(old_text.splitlines(), new_text.splitlines(), lineterm="", n=0)
    return [{"change": "added" if l[0] == "+" else "removed", "text": l[1:].strip()}
            for l in diff if l[0] in "+-" and not l.startswith(("+++", "---")) and l[1:].strip()]

def _all_obs(conn, jurisdictions):
    return [o for d in repository.latest_documents(conn, jurisdictions) for o in ob.extract(conn, d)]

def apply(conn, doc_id: int, new_full_text: str, jurisdictions=None) -> dict:
    old = repository.get_document(conn, doc_id)
    if not old:
        raise LookupError("Original document not found.")
    old_text = "\n".join(s["text"] for s in repository.sections_of(conn, doc_id))
    old_obs = ob.extract(conn, old)
    old_conf = conflicts.detect(conn, _all_obs(conn, jurisdictions))
    new = repository.add_document(conn, old["name"], old["jurisdiction"], new_full_text, bool(old["synthetic"]))
    new_obs = ob.extract(conn, repository.get_document(conn, new["id"]))
    new_conf = conflicts.detect(conn, _all_obs(conn, jurisdictions))
    key = lambda o: (o["section"], o["topic"], o["quote"])
    old_keys, new_keys = {key(o) for o in old_obs}, {key(o) for o in new_obs}
    sig = lambda c: (c["title"], c["regulation_a"]["quote"], c["regulation_b"]["quote"])
    old_sigs = {sig(x) for x in old_conf}
    return {"original_version": old["version"], "new_version": new["version"], "original_preserved": True,
            "changes": compare(old_text, "\n".join(s["text"] for s in repository.sections_of(conn, new["id"]))),
            "obligations_added": [o for o in new_obs if key(o) not in old_keys],
            "obligations_removed": [o for o in old_obs if key(o) not in new_keys],
            "conflicts_before": len(old_conf), "conflicts_after": len(new_conf),
            "new_conflicts": [c for c in new_conf if sig(c) not in old_sigs]}
