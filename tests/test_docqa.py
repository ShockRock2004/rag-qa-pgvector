import hashlib
import math
from pathlib import Path

import pytest
from langchain_core.embeddings import Embeddings
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from docqa.ingest import ingest, split_file
from docqa.rag import REFUSAL, DocQA, format_context, open_store
from docqa.settings import Settings

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


class WordEmbeddings(Embeddings):
    """Bag of words hashed into 256 numbers: texts that share words get similar vectors."""
    def embed_query(self, text):
        v = [0.0] * 256
        for word in text.lower().split():
            v[int(hashlib.md5(word.strip(".,?").encode()).hexdigest(), 16) % 256] += 1
        n = math.sqrt(sum(x * x for x in v)) or 1
        return [x / n for x in v]

    def embed_documents(self, texts):
        return [self.embed_query(t) for t in texts]


@pytest.fixture
def store(tmp_path):
    s = Settings(db_dir=str(tmp_path / "db"), collection="test")
    return open_store(s, WordEmbeddings())


def test_pdf_chunks_keep_file_and_page():
    chunks = split_file(SAMPLES / "employee_handbook.pdf", 400, 50)
    assert {c.metadata["source"] for c in chunks} == {"employee_handbook.pdf"}
    assert sorted({c.metadata["page"] for c in chunks}) == [1, 2, 3, 4, 5]
    assert all(len(c.page_content) <= 400 for c in chunks)


def test_every_format_loads():
    for name in ["employee_handbook.pdf", "r2_spec.docx", "it_security_faq.md", "firmware_release_notes.txt"]:
        assert split_file(SAMPLES / name, 800, 120), name
    spec = " ".join(c.page_content for c in split_file(SAMPLES / "r2_spec.docx", 800, 120))
    assert "45 kg" in spec                                  # text inside the Word table is read


def test_ingest_is_idempotent_and_replaces_changed_files(store, tmp_path):
    doc = tmp_path / "notes.txt"
    doc.write_text("The office opens at 9.\n\nThe office closes at 6.", encoding="utf-8")
    first = ingest(store, [doc])
    again = ingest(store, [doc])
    assert first["added"] == ["notes.txt"] and again["skipped"] == ["notes.txt"]
    assert len(store.get()["ids"]) == first["chunks"]

    doc.write_text("The office now opens at 10.", encoding="utf-8")
    ingest(store, [doc])
    texts = store.get()["documents"]
    assert texts == ["The office now opens at 10."]       # old chunks are gone, no duplicates


def test_refuses_without_calling_the_model_when_nothing_is_relevant(store, tmp_path):
    (tmp_path / "a.txt").write_text("Parental leave is 26 weeks.", encoding="utf-8")
    ingest(store, [tmp_path / "a.txt"])
    qa = DocQA(store, FakeListChatModel(responses=[]), min_score=0.99)   # the fake fails if called
    answer = qa.ask("Who is the chief executive?")
    assert answer.refused and answer.text == REFUSAL and answer.sources == []


def test_answer_must_cite_a_passage(store, tmp_path):
    (tmp_path / "a.txt").write_text("Parental leave is 26 weeks.", encoding="utf-8")
    ingest(store, [tmp_path / "a.txt"])
    cited = DocQA(store, FakeListChatModel(responses=["It is 26 weeks [1]."]), min_score=0.1)
    assert cited.ask("How long is parental leave?").text == "It is 26 weeks [1]."
    uncited = DocQA(store, FakeListChatModel(responses=["It is 52 weeks."]), min_score=0.1)
    assert uncited.ask("How long is parental leave?").text == REFUSAL
    wrong = DocQA(store, FakeListChatModel(responses=["It is 52 weeks [7]."]), min_score=0.1)
    assert wrong.ask("How long is parental leave?").refused


def test_context_is_numbered_with_file_and_page():
    chunks = split_file(SAMPLES / "employee_handbook.pdf", 800, 120)[:2]
    text = format_context([(c, 0.9) for c in chunks])
    assert text.startswith("[1] (employee_handbook.pdf, page 1)") and "\n\n[2] (" in text
