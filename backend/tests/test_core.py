import pytest
from fastapi.testclient import TestClient
from app import db, main
from app.services import extraction, repository, retrieval, obligations, conflicts, citations, rights, amendments

# SYNTHETIC TEST TEXT - not real legislation.
EU = """Article 1 Erasure
The controller shall erase personal data without undue delay on request.
Article 2 Breach
The controller must notify the authority of a breach within 72 hours."""
XX = """Section 1 Retention
The operator shall retain transaction records for seven years.
Section 2 Localisation
Personal data shall be stored within the territory.
Section 3 Breach
The operator must notify the authority of a breach within 24 hours."""
YY = "Section 9 Access\nThe operator shall make available data to the regulator on request."

@pytest.fixture
def c():
    conn = db.connect(":memory:")
    repository.add_document(conn, "EU-synth", "EU", EU, True)
    repository.add_document(conn, "XX-synth", "XX", XX, True)
    repository.add_document(conn, "YY-synth", "YY", YY, True)
    return conn

def all_obs(c): return [o for d in repository.latest_documents(c) for o in obligations.extract(c, d)]

def test_split_sections_and_empty():
    assert [s["label"] for s in extraction.split_sections(EU)] == ["Article 1", "Article 2"]
    with pytest.raises(extraction.EmptyDocument): extraction.split_sections("no headings here")

def test_unsupported_format():
    with pytest.raises(extraction.UnsupportedFormat): extraction.extract_text("a.exe", b"x")

def test_docx_extraction_roundtrip():
    import docx, io
    d = docx.Document(); d.add_paragraph("Article 1 Test"); d.add_paragraph("The controller shall erase data.")
    buf = io.BytesIO(); d.save(buf)
    assert "shall erase" in extraction.extract_text("x.docx", buf.getvalue())

def test_pdf_extraction_roundtrip():
    import fitz
    p = fitz.open(); p.new_page().insert_text((72, 72), "Article 1 Test"); data = p.tobytes()
    assert "Article 1" in extraction.extract_text("x.pdf", data)

def test_retrieval_filters_jurisdiction(c):
    r = retrieval.search(c, "breach notification hours", ["XX"])
    assert r and all(x["jurisdiction"] == "XX" for x in r) and r[0]["label"] == "Section 3"

def test_obligations_deadline_hours(c):
    b = [o for o in all_obs(c) if o["topic"] == "breach_notification"]
    assert sorted(o["deadline_hours"] for o in b) == [24, 72]

def test_conflicts_detected_with_verified_evidence(c):
    cs = conflicts.detect(c, all_obs(c))
    titles = {x["title"] for x in cs}
    assert "Erasure duty vs. mandatory retention duty" in titles
    assert "Data localisation vs. cross-border disclosure/transfer duty" in titles
    assert "Differing breach-notification windows" in titles
    assert all(x["verification"] == "verified" for x in cs)

def test_citation_rejections(c):
    assert citations.verify(c, 1, "Article 1", "shall erase personal data")["status"] == "verified"
    assert citations.verify(c, 999, "Article 1", "x")["status"] == "rejected"
    assert citations.verify(c, 1, "Article 99", "x")["status"] == "rejected"
    assert citations.verify(c, 1, "Article 1", "fabricated quote")["status"] == "rejected"
    assert citations.verify(c, 1, "Article 1", "")["status"] == "unresolved"

def test_rights_guard(c):
    obs = all_obs(c)
    assert rights.guard("Disable erasure for archived users", obs)
    assert rights.guard("Segregate retained records", obs, 48)
    assert rights.guard("Segregate retained records", obs, 24) == []

def test_amendment_preserves_original_and_reevaluates(c):
    new = XX.replace("seven years", "ten years").replace("24 hours", "12 hours")
    r = amendments.apply(c, 2, new)
    assert r["original_preserved"] and r["new_version"] == 2
    assert repository.get_document(c, 2)["version"] == 1
    assert r["obligations_added"] and r["obligations_removed"]
    assert any("ten years" in x["text"] for x in r["changes"])

def test_amendment_missing_doc(c):
    with pytest.raises(LookupError): amendments.apply(c, 999, XX)

@pytest.fixture
def api(c, monkeypatch):
    monkeypatch.setattr(main, "_conn", c)
    return TestClient(main.app)

def test_api_upload_invalid_format(api):
    r = api.post("/documents", files={"file": ("a.exe", b"x")}, data={"jurisdiction": "EU"})
    assert r.status_code == 422

def test_api_upload_and_search(api):
    r = api.post("/documents", files={"file": ("n.txt", YY.encode())}, data={"jurisdiction": "ZZ", "synthetic": "true"})
    assert r.status_code == 201 and r.json()["sections"] == 1
    assert api.get("/search", params={"q": "regulator access", "jurisdiction": "ZZ"}).json()

def test_api_analyze_validation_and_missing_docs(api):
    assert api.post("/analyze", json={"product": "", "feature": "f", "jurisdictions": ["EU"]}).status_code == 422
    assert api.post("/analyze", json={"product": "p", "feature": "f", "jurisdictions": ["NONE"]}).status_code == 422

def test_api_report_contains_disclaimer_and_conflicts(api):
    r = api.post("/report", json={"product": "App", "feature": "Chat", "jurisdictions": ["EU", "XX", "YY"]})
    assert r.status_code == 200 and "not formal legal advice" in r.text and "C-001" in r.text

def test_api_guard_rejects_weakening(api):
    r = api.post("/guard", json={"resolution": "Skip deletion for premium users", "jurisdictions": ["EU"]})
    assert r.json()["accepted"] is False
