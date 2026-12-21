"""Builders for valid and deliberately broken PDF/DOCX files used by upload tests."""
import io
import zipfile
from typing import Optional


def make_pdf(text: str = "Road work report", target_size: Optional[int] = None) -> bytes:
    """A minimal valid one-page PDF, optionally padded (via a comment) to exactly ``target_size`` bytes."""

    def build(pad: int) -> bytes:
        header = b"%PDF-1.4\n"
        comment = (b"%" + b"x" * (pad - 2) + b"\n") if pad >= 2 else b""
        stream = f"BT /F1 12 Tf 20 100 Td ({text}) Tj ET".encode()
        objects = [
            b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
            b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Contents 4 0 R >>\nendobj\n",
            b"4 0 obj\n<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream\nendobj\n",
        ]
        body = header + comment
        offsets = []
        for obj in objects:
            offsets.append(len(body))
            body += obj
        xref_offset = len(body)
        xref = b"xref\n0 5\n0000000000 65535 f \n"
        for offset in offsets:
            xref += f"{offset:010d} 00000 n \n".encode()
        trailer = (
            b"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n" + str(xref_offset).encode() + b"\n%%EOF\n"
        )
        return body + xref + trailer

    data = build(0)
    if target_size is None:
        return data
    pad = target_size - len(data)
    for _ in range(4):
        data = build(pad)
        if len(data) == target_size:
            return data
        pad += target_size - len(data)  # startxref may gain/lose a digit
    raise AssertionError(f"could not build a {target_size}-byte PDF (got {len(data)})")


def make_docx(text: str = "Road work report") -> bytes:
    from docx import Document

    document = Document()
    document.add_paragraph(text)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def rewrite_zip(data: bytes, replacements: Optional[dict] = None, extra: Optional[dict] = None, drop=()) -> bytes:
    """Copy a ZIP, replacing/adding/dropping entries (used to craft near-miss DOCX files)."""
    replacements = replacements or {}
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as source, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as target:
        for info in source.infolist():
            if info.filename in drop:
                continue
            target.writestr(info.filename, replacements.get(info.filename, source.read(info.filename)))
        for name, content in (extra or {}).items():
            target.writestr(name, content)
    return out.getvalue()
