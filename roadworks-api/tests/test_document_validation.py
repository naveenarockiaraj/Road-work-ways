"""Document validation and filename sanitising (no database or network access)."""
import zipfile

import pytest

from app.core.exceptions import UnsupportedMediaTypeException
from app.services.document_validation import (
    DOCX_CONTENT_TYPE,
    PDF_CONTENT_TYPE,
    InvalidDocumentError,
    resolve_extension,
    sanitize_filename,
    validate_document,
)
from tests.document_factory import make_docx, make_pdf, rewrite_zip


def _write(tmp_path, name, data):
    path = tmp_path / name
    path.write_bytes(data)
    return path


# --- filenames -------------------------------------------------------------------------

@pytest.mark.parametrize(
    "raw, expected",
    [
        ("report.pdf", "report.pdf"),
        ("../../etc/passwd.pdf", "passwd.pdf"),
        ("..\\..\\windows\\system32\\evil.docx", "evil.docx"),
        ("C:\\temp\\plan.pdf", "plan.pdf"),
        ('we"ird<na>me?.pdf', "we_ird_na_me_.pdf"),
        ("name\r\nX-Injected: yes.pdf", "nameX-Injected_ yes.pdf"),
        ("null\x00byte.pdf", "nullbyte.pdf"),
        ("rtl\u202etxt.exe.pdf", "rtltxt.exe.pdf"),
        ("  .hidden.pdf  ", "hidden.pdf"),
        ("trailing dots...", "trailing dots"),
        ("", ""),
        (None, ""),
    ],
)
def test_sanitize_filename(raw, expected):
    result = sanitize_filename(raw)
    assert result == expected
    assert "/" not in result and "\\" not in result and "\x00" not in result


def test_sanitize_filename_truncates_but_keeps_extension():
    result = sanitize_filename("a" * 500 + ".pdf")
    assert len(result) <= 200
    assert result.endswith(".pdf")


def test_sanitize_filename_keeps_unicode_letters():
    assert sanitize_filename("रिपोर्ट 2026.pdf") == "रिपोर्ट 2026.pdf"


@pytest.mark.parametrize("name, ext", [("a.pdf", ".pdf"), ("A.PDF", ".pdf"), ("b.DocX", ".docx"), ("x.y.pdf", ".pdf")])
def test_allowed_extensions_are_case_insensitive(name, ext):
    assert resolve_extension(name) == ext


@pytest.mark.parametrize("name", ["a.exe", "a.pdf.exe", "a.doc", "a.txt", "a", ".pdf", "a.", ""])
def test_unsupported_or_missing_extensions_are_rejected(name):
    with pytest.raises(UnsupportedMediaTypeException):
        resolve_extension(name)


# --- PDF -------------------------------------------------------------------------------

def test_valid_pdf_is_accepted(tmp_path):
    result = validate_document(_write(tmp_path, "a.part", make_pdf()), ".pdf")
    assert result.content_type == PDF_CONTENT_TYPE


@pytest.mark.parametrize(
    "data",
    [
        b"This is plain text, not a PDF",
        b"\x89PNG\r\n\x1a\n" + b"0" * 100,
        b"  %PDF-1.4\n" + make_pdf()[9:],  # leading whitespace before the signature
        make_pdf()[:-200],  # truncated: no %%EOF
        make_pdf().replace(b"/Kids [3 0 R]", b"/Kids [9 0 R]"),  # dangling page tree
        b"%PDF-1.4\n%%EOF\n",  # signature and trailer only
    ],
    ids=["text", "png", "leading-space", "truncated", "broken-page-tree", "empty-shell"],
)
def test_invalid_pdf_is_rejected(tmp_path, data):
    with pytest.raises(InvalidDocumentError):
        validate_document(_write(tmp_path, "a.part", data), ".pdf")


def test_encrypted_pdf_is_rejected(tmp_path):
    from pypdf import PdfReader, PdfWriter
    import io

    writer = PdfWriter()
    for page in PdfReader(io.BytesIO(make_pdf())).pages:
        writer.add_page(page)
    writer.encrypt("secret")
    buffer = io.BytesIO()
    writer.write(buffer)
    with pytest.raises(InvalidDocumentError) as exc:
        validate_document(_write(tmp_path, "a.part", buffer.getvalue()), ".pdf")
    assert exc.value.error_code == "ENCRYPTED_DOCUMENT"


# --- DOCX ------------------------------------------------------------------------------

def test_valid_docx_is_accepted(tmp_path):
    result = validate_document(_write(tmp_path, "a.part", make_docx()), ".docx")
    assert result.content_type == DOCX_CONTENT_TYPE


def test_extension_and_content_mismatch_is_rejected(tmp_path):
    with pytest.raises(InvalidDocumentError):
        validate_document(_write(tmp_path, "a.part", make_pdf()), ".docx")
    with pytest.raises(InvalidDocumentError):
        validate_document(_write(tmp_path, "b.part", make_docx()), ".pdf")


def _plain_zip(tmp_path, entries):
    path = tmp_path / "z.part"
    with zipfile.ZipFile(path, "w") as archive:
        for name, content in entries.items():
            archive.writestr(name, content)
    return path


def test_arbitrary_zip_is_not_accepted_as_docx(tmp_path):
    with pytest.raises(InvalidDocumentError, match="missing"):
        validate_document(_plain_zip(tmp_path, {"notes.txt": b"hello"}), ".docx")


def test_truncated_docx_is_rejected(tmp_path):
    data = make_docx()
    with pytest.raises(InvalidDocumentError):
        validate_document(_write(tmp_path, "a.part", data[: len(data) // 2]), ".docx")


def test_garbage_with_zip_signature_is_rejected(tmp_path):
    with pytest.raises(InvalidDocumentError):
        validate_document(_write(tmp_path, "a.part", b"PK\x03\x04" + b"\x00" * 200), ".docx")


def test_macro_enabled_word_document_is_rejected(tmp_path):
    data = make_docx()
    import zipfile as zf, io

    content_types = zf.ZipFile(io.BytesIO(data)).read("[Content_Types].xml")
    patched = content_types.replace(
        b"wordprocessingml.document.main+xml", b"ms-word.document.macroEnabled.main+xml"
    )
    with pytest.raises(InvalidDocumentError, match="standard Word"):
        validate_document(
            _write(tmp_path, "a.part", rewrite_zip(data, {"[Content_Types].xml": patched})), ".docx"
        )


def test_docx_with_vba_project_is_rejected(tmp_path):
    data = rewrite_zip(make_docx(), extra={"word/vbaProject.bin": b"macro"})
    with pytest.raises(InvalidDocumentError, match="Macro"):
        validate_document(_write(tmp_path, "a.part", data), ".docx")


def test_docx_with_xml_entity_declarations_is_rejected(tmp_path):
    bomb = b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa">]><Types>&a;</Types>'
    data = rewrite_zip(make_docx(), {"[Content_Types].xml": bomb})
    with pytest.raises(InvalidDocumentError, match="forbidden XML"):
        validate_document(_write(tmp_path, "a.part", data), ".docx")


def test_docx_with_unsafe_entry_path_is_rejected(tmp_path):
    data = rewrite_zip(make_docx(), extra={"../evil.txt": b"x"})
    with pytest.raises(InvalidDocumentError, match="unsafe"):
        validate_document(_write(tmp_path, "a.part", data), ".docx")


def test_docx_decompression_bomb_is_rejected(tmp_path):
    data = rewrite_zip(make_docx(), extra={"word/media/bomb.bin": b"\x00" * (8 * 1024 * 1024)})
    with pytest.raises(InvalidDocumentError, match="compression ratio"):
        validate_document(_write(tmp_path, "a.part", data), ".docx")


def test_docx_with_too_many_entries_is_rejected(tmp_path, monkeypatch):
    from app.services import document_validation

    monkeypatch.setattr(document_validation, "MAX_ZIP_ENTRIES", 3)
    with pytest.raises(InvalidDocumentError, match="too many entries"):
        validate_document(_write(tmp_path, "a.part", make_docx()), ".docx")


def test_validation_does_not_write_outside_the_file(tmp_path):
    path = _write(tmp_path, "a.part", rewrite_zip(make_docx(), extra={"../escape.txt": b"x"}))
    with pytest.raises(InvalidDocumentError):
        validate_document(path, ".docx")
    assert sorted(p.name for p in tmp_path.parent.iterdir() if p.name == "escape.txt") == []
    assert [p.name for p in tmp_path.iterdir()] == ["a.part"]
