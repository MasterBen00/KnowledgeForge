from app.services.ingestion import ingestion_service


def test_chunk_text_creates_indexable_chunks():
    text = "a" * 2500

    chunks = ingestion_service.chunk_text(text, chunk_size=1000, overlap=100)

    assert len(chunks) >= 1
    assert all(chunks)
    assert "".join(chunks).replace(" ", "")


def test_empty_text_gets_indexable_placeholder():
    assert ingestion_service.chunk_text("") == ["No extractable text was found in this document."]
