from app.services.extraction import text_extraction_service


def test_plain_text_extraction(tmp_path):
    path = tmp_path / "notes.md"
    path.write_text("# Hello\n\nKnowledgeForge stores useful context.", encoding="utf-8")

    result = text_extraction_service.extract(path, "notes.md")

    assert "KnowledgeForge stores useful context." in result.text
    assert result.metadata["parser"] == "plain_text"
