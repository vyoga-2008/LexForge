import io
import re

class UnsupportedFormat(ValueError): ...
class EmptyDocument(ValueError): ...

_HEAD = re.compile(r"^\s*(Article|Section|§)\s*(\d+[A-Za-z]?)\b[.:\s—-]*", re.M)

def extract_text(filename: str, data: bytes) -> str:
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext == "txt":
        return data.decode("utf-8", errors="replace")
    if ext == "pdf":
        import fitz
        with fitz.open(stream=data, filetype="pdf") as pdf:
            return "\n".join(page.get_text() for page in pdf)
    if ext == "docx":
        import docx
        return "\n".join(p.text for p in docx.Document(io.BytesIO(data)).paragraphs)
    raise UnsupportedFormat(f"Unsupported file type '.{ext}'. Use PDF, DOCX or TXT.")

def split_sections(text: str) -> list[dict]:
    marks = list(_HEAD.finditer(text))
    if not marks:
        raise EmptyDocument("No statutory sections (Article/Section/§ N) were found.")
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out.append({"label": f"{m.group(1)} {m.group(2)}", "text": text[m.start():end].strip()})
    return out
