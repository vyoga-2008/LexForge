from app.services.extraction import split_sections

def add_document(conn, name, jurisdiction, text, synthetic=False) -> dict:
    """Store a new version; earlier versions are never overwritten."""
    sections = split_sections(text)
    row = conn.execute("SELECT MAX(version) v FROM documents WHERE name=? AND jurisdiction=?",
                       (name, jurisdiction)).fetchone()
    version = (row["v"] or 0) + 1
    cur = conn.execute("INSERT INTO documents(name,jurisdiction,version,synthetic) VALUES(?,?,?,?)",
                       (name, jurisdiction, version, int(synthetic)))
    doc_id = cur.lastrowid
    conn.executemany("INSERT INTO sections(doc_id,label,text) VALUES(?,?,?)",
                     [(doc_id, s["label"], s["text"]) for s in sections])
    conn.commit()
    return {"id": doc_id, "name": name, "jurisdiction": jurisdiction, "version": version,
            "synthetic": synthetic, "sections": len(sections)}

def list_documents(conn, jurisdiction=None, limit=50, offset=0):
    q, args = "SELECT * FROM documents", []
    if jurisdiction:
        q += " WHERE jurisdiction=?"; args.append(jurisdiction)
    q += " ORDER BY name, version DESC LIMIT ? OFFSET ?"
    return [dict(r) for r in conn.execute(q, (*args, limit, offset))]

def latest_documents(conn, jurisdictions=None):
    rows = conn.execute("""SELECT d.* FROM documents d WHERE version =
        (SELECT MAX(version) FROM documents WHERE name=d.name AND jurisdiction=d.jurisdiction)""")
    return [dict(r) for r in rows if not jurisdictions or r["jurisdiction"] in jurisdictions]

def get_section(conn, doc_id, label):
    r = conn.execute("SELECT * FROM sections WHERE doc_id=? AND label=?", (doc_id, label)).fetchone()
    return dict(r) if r else None

def sections_of(conn, doc_id):
    return [dict(r) for r in conn.execute("SELECT * FROM sections WHERE doc_id=?", (doc_id,))]

def get_document(conn, doc_id):
    r = conn.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
    return dict(r) if r else None
