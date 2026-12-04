from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from app import config, db
from app.services import (amendments, citations, conflicts, extraction, obligations, repository,
                          report, retrieval, rights)

from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(title="LexForge")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://lexforge-rho.vercel.app"
    ],
    allow_methods=["*"],
    allow_headers=["*"]
)
_conn = None

def conn():
    global _conn
    if _conn is None:
        _conn = db.connect()
    return _conn

class CitationIn(BaseModel):
    doc_id: int; section: str = Field(min_length=1); quote: str = ""
class AnalyzeIn(BaseModel):
    product: str = Field(min_length=1); feature: str = Field(min_length=1)
    jurisdictions: list[str] = Field(min_length=1)
class AmendIn(BaseModel):
    doc_id: int; new_text: str = Field(min_length=1); jurisdictions: list[str] | None = None
class GuardIn(BaseModel):
    resolution: str; jurisdictions: list[str]; notification_hours: int | None = None

@app.post("/documents", status_code=201)
async def upload(file: UploadFile = File(...), jurisdiction: str = Form(...), synthetic: bool = Form(False)):
    data = await file.read()
    if len(data) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File too large.")
    try:
        text = extraction.extract_text(file.filename or "", data)
        return repository.add_document(conn(), file.filename, jurisdiction, text, synthetic)
    except (extraction.UnsupportedFormat, extraction.EmptyDocument) as e:
        raise HTTPException(422, str(e))

@app.get("/documents")
def documents(jurisdiction: str | None = None, limit: int = 50, offset: int = 0):
    return repository.list_documents(conn(), jurisdiction, min(limit, 200), offset)

@app.get("/search")
def search(q: str, jurisdiction: list[str] | None = None, top_k: int = 5):
    return retrieval.search(conn(), q, jurisdiction, top_k)

@app.post("/citations/verify")
def verify(c: CitationIn): return citations.verify(conn(), c.doc_id, c.section, c.quote)

def _run(a: AnalyzeIn):
    docs = repository.latest_documents(conn(), a.jurisdictions)
    if not docs:
        raise HTTPException(422, "No legal documents uploaded for the selected jurisdictions.")
    obs = [o for d in docs for o in obligations.extract(conn(), d)]
    return obs, conflicts.detect(conn(), obs)

@app.post("/analyze")
def analyze(a: AnalyzeIn):
    obs, confs = _run(a)
    return {"obligations": obs, "conflicts": confs, "disclaimer": config.DISCLAIMER}

@app.post("/guard")
def guard(g: GuardIn):
    obs = [o for d in repository.latest_documents(conn(), g.jurisdictions) for o in obligations.extract(conn(), d)]
    v = rights.guard(g.resolution, obs, g.notification_hours)
    return {"accepted": not v, "violations": v}

@app.post("/amendments")
def amend(a: AmendIn):
    try:
        return amendments.apply(conn(), a.doc_id, a.new_text, a.jurisdictions)
    except LookupError as e:
        raise HTTPException(404, str(e))
    except extraction.EmptyDocument as e:
        raise HTTPException(422, str(e))

@app.post("/report", response_class=PlainTextResponse)
def make_report(a: AnalyzeIn):
    obs, confs = _run(a)
    cites = [citations.verify(conn(), o["doc_id"], o["section"], o["quote"]) for o in obs]
    return report.build_markdown({"product": a.product, "feature": a.feature}, obs, confs, cites)
