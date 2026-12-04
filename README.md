# LexForge — Cross-Jurisdictional Regulatory Conflict Resolver
Compliance-engineering draft tool. **Not formal legal advice.**

## Run
Backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --port 8000`
Frontend: `cd frontend && cp .env.example .env && npm install && npm run dev` (http://localhost:5173)

## Test
`cd backend && pytest` · `cd frontend && npm test`

## How it works
Upload statutes (PDF/DOCX/TXT with Article/Section/§ headings) → sections stored per version → obligations extracted →
conflicts detected between provisions → every conflict quote re-verified against the stored original text.
Citations to missing documents/sections or non-verbatim quotes are rejected. The rights guard rejects workarounds
that waive erasure/breach notification or lengthen the shortest mandatory window.

## Honest limitations
- Analysis is deterministic keyword/rule logic. There is no Gemini/LangGraph agent layer; `GEMINI_API_KEY` is unused.
- Retrieval is TF-IDF (no embeddings/ChromaDB). SQLite only. Reports download as Markdown.
- No architecture/policy generator, Tailwind, Playwright E2E, or background jobs yet.
- Rule coverage: erasure vs retention, localisation vs transfer, differing breach windows only.
