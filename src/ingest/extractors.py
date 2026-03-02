from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader


@dataclass
class TextChunk:
    source_file: str
    page_or_sheet: str
    text: str
    extraction_method: str


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".xlsm", ".xltx", ".xltm"}


def _extract_pdf(path: Path, enable_ocr: bool = False) -> List[TextChunk]:
    chunks: List[TextChunk] = []
    reader = PdfReader(str(path))
    for idx, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            chunks.append(
                TextChunk(
                    source_file=path.name,
                    page_or_sheet=f"page {idx}",
                    text=text,
                    extraction_method="pdf_text",
                )
            )

    if chunks or not enable_ocr:
        return chunks

    # OCR fallback for scanned PDFs when no readable text is found.
    try:
        from pdf2image import convert_from_path
        import pytesseract

        images = convert_from_path(str(path))
        for idx, image in enumerate(images, start=1):
            ocr_text = (pytesseract.image_to_string(image) or "").strip()
            if ocr_text:
                chunks.append(
                    TextChunk(
                        source_file=path.name,
                        page_or_sheet=f"page {idx}",
                        text=ocr_text,
                        extraction_method="pdf_ocr",
                    )
                )
    except Exception as exc:  # Best-effort OCR path.
        chunks.append(
            TextChunk(
                source_file=path.name,
                page_or_sheet="n/a",
                text=f"OCR attempted but failed: {exc}",
                extraction_method="pdf_ocr_error",
            )
        )

    return chunks


def _extract_docx(path: Path) -> List[TextChunk]:
    doc = Document(str(path))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
    text = "\n".join(paragraphs)
    if not text:
        return []
    return [
        TextChunk(
            source_file=path.name,
            page_or_sheet="doc body",
            text=text,
            extraction_method="docx_text",
        )
    ]


def _extract_xlsx(path: Path) -> List[TextChunk]:
    wb = load_workbook(filename=str(path), data_only=True)
    chunks: List[TextChunk] = []
    for ws in wb.worksheets:
        rows_text = []
        for row in ws.iter_rows(values_only=True):
            values = [str(v).strip() for v in row if v is not None and str(v).strip()]
            if values:
                rows_text.append(" | ".join(values))
        if rows_text:
            chunks.append(
                TextChunk(
                    source_file=path.name,
                    page_or_sheet=f"sheet {ws.title}",
                    text="\n".join(rows_text),
                    extraction_method="xlsx_text",
                )
            )
    return chunks


def extract_text_chunks(path: Path, enable_ocr: bool = False) -> List[TextChunk]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return _extract_pdf(path, enable_ocr=enable_ocr)
    if ext == ".docx":
        return _extract_docx(path)
    if ext in {".xlsx", ".xlsm", ".xltx", ".xltm"}:
        return _extract_xlsx(path)
    return []


def collect_inputs(base_path: Path, function_name: str) -> List[Path]:
    targets = [
        base_path / "VDR" / function_name / "Buyer",
        base_path / "VDR" / function_name / "Seller",
        base_path / "Profiles" / "Buyer",
        base_path / "Profiles" / "Seller",
        base_path / "Runbook" / "Charter",
    ]

    files: List[Path] = []
    for folder in targets:
        if not folder.exists() or not folder.is_dir():
            continue
        for child in sorted(folder.iterdir()):
            if child.is_file() and child.suffix.lower() in SUPPORTED_EXTENSIONS:
                files.append(child)
    return files
