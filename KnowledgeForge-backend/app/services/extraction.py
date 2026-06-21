import csv
import io
import json
import zipfile
from pathlib import Path

from bs4 import BeautifulSoup
from docx import Document as DocxDocument
from langdetect import LangDetectException, detect
from pypdf import PdfReader


class ExtractionResult:
    def __init__(self, text: str, language: str | None, metadata: dict) -> None:
        self.text = text
        self.language = language
        self.metadata = metadata


class TextExtractionService:
    CODE_SUFFIXES = {
        ".py",
        ".ts",
        ".tsx",
        ".js",
        ".jsx",
        ".vue",
        ".go",
        ".rs",
        ".java",
        ".cs",
        ".php",
        ".rb",
        ".sql",
        ".yml",
        ".yaml",
        ".toml",
    }
    TEXT_SUFFIXES = {".txt", ".md", ".markdown", ".json", ".csv", ".html", ".htm"} | CODE_SUFFIXES

    def extract(self, path: Path, file_name: str) -> ExtractionResult:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            text, metadata = self._pdf(path)
        elif suffix == ".docx":
            text, metadata = self._docx(path)
        elif suffix == ".csv":
            text, metadata = self._csv(path)
        elif suffix == ".json":
            text, metadata = self._json(path)
        elif suffix in {".html", ".htm"}:
            text, metadata = self._html(path)
        elif suffix == ".zip":
            text, metadata = self._zip(path)
        elif suffix in self.TEXT_SUFFIXES:
            text = path.read_text(encoding="utf-8", errors="replace")
            metadata = {"parser": "plain_text", "file_name": file_name}
        else:
            raise ValueError(f"Unsupported extractor for {suffix}")

        cleaned = "\n".join(line.rstrip() for line in text.splitlines() if line.strip())
        return ExtractionResult(text=cleaned, language=self.detect_language(cleaned), metadata=metadata)

    def detect_language(self, text: str) -> str | None:
        sample = text[:5000]
        if not sample.strip():
            return None
        try:
            return detect(sample)
        except LangDetectException:
            return None

    def _pdf(self, path: Path) -> tuple[str, dict]:
        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages), {"parser": "pypdf", "pages": len(reader.pages)}

    def _docx(self, path: Path) -> tuple[str, dict]:
        document = DocxDocument(str(path))
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        table_lines = []
        for table in document.tables:
            for row in table.rows:
                table_lines.append(" | ".join(cell.text.strip() for cell in row.cells))
        return "\n".join(paragraphs + table_lines), {
            "parser": "python-docx",
            "paragraphs": len(paragraphs),
            "tables": len(document.tables),
        }

    def _csv(self, path: Path) -> tuple[str, dict]:
        rows = []
        with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
            reader = csv.reader(handle)
            for row in reader:
                rows.append(" | ".join(row))
        return "\n".join(rows), {"parser": "csv", "rows": len(rows)}

    def _json(self, path: Path) -> tuple[str, dict]:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        return json.dumps(data, indent=2, ensure_ascii=False), {"parser": "json"}

    def _html(self, path: Path) -> tuple[str, dict]:
        soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="replace"), "html.parser")
        for node in soup(["script", "style"]):
            node.extract()
        return soup.get_text("\n"), {"parser": "beautifulsoup4"}

    def _zip(self, path: Path) -> tuple[str, dict]:
        files: list[str] = []
        chunks: list[str] = []
        with zipfile.ZipFile(path) as archive:
            for member in archive.infolist():
                if member.is_dir() or member.file_size > 2_000_000:
                    continue
                suffix = Path(member.filename).suffix.lower()
                if suffix not in self.TEXT_SUFFIXES:
                    continue
                with archive.open(member) as handle:
                    content = io.TextIOWrapper(handle, encoding="utf-8", errors="replace").read()
                files.append(member.filename)
                chunks.append(f"\n--- {member.filename} ---\n{content}")
        return "\n".join(chunks), {"parser": "zip", "files": files, "file_count": len(files)}


text_extraction_service = TextExtractionService()
