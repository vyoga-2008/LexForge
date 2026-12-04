import os
DB_PATH = os.getenv("LEXFORGE_DB", "lexforge.db")
MAX_UPLOAD_BYTES = int(os.getenv("LEXFORGE_MAX_UPLOAD", 10 * 1024 * 1024))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")  # not used yet: no LLM stage is wired in
DISCLAIMER = ("This output is a compliance-engineering draft, not formal legal advice. "
              "Every claim must be reviewed by qualified counsel.")
