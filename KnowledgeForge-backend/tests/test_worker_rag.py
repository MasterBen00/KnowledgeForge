from pathlib import Path

from app.services.extraction import text_extraction_service
from app.services.providers import deterministic_embedding


def test_code_file_extraction_and_embedding(tmp_path: Path):
    path = tmp_path / "service.py"
    path.write_text("def answer():\n    return 'KnowledgeForge'\n", encoding="utf-8")

    result = text_extraction_service.extract(path, "service.py")
    vector = deterministic_embedding(result.text)

    assert "KnowledgeForge" in result.text
    assert len(vector) == 1536
    assert sum(abs(value) for value in vector) > 0
