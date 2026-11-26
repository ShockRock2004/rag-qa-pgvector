import hashlib
from pathlib import Path

from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

LOADERS = {
    ".pdf": PyPDFLoader,                                  # one Document per page, keeps page numbers
    ".docx": Docx2txtLoader,
    ".txt": lambda p: TextLoader(p, encoding="utf-8"),
    ".md": lambda p: TextLoader(p, encoding="utf-8"),
}


def find_files(paths):
    for path in map(Path, paths):
        files = sorted(path.rglob("*")) if path.is_dir() else [path]
        yield from (f for f in files if f.suffix.lower() in LOADERS)


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def split_file(path: Path, chunk_size: int, chunk_overlap: int):
    """Parse one file and cut it into overlapping chunks that remember where they came from."""
    pages = LOADERS[path.suffix.lower()](str(path)).load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = splitter.split_documents(pages)
    digest = file_hash(path)
    for i, chunk in enumerate(chunks):
        page = chunk.metadata.get("page")
        chunk.metadata = {"source": path.name, "file_hash": digest, "chunk": i}
        if page is not None:
            chunk.metadata["page"] = int(page) + 1        # PyPDF counts from 0
    return chunks


def ingest(store, paths, chunk_size=800, chunk_overlap=120):
    """Add files to the store. Re-running is safe: unchanged files are skipped,
    and a changed file's old chunks are deleted before its new ones are added."""
    report = {"added": [], "skipped": [], "chunks": 0}
    for path in find_files(paths):
        digest = file_hash(path)
        old = store.get(where={"source": path.name}, include=["metadatas"])
        if old["ids"] and old["metadatas"][0].get("file_hash") == digest:
            report["skipped"].append(path.name)
            continue
        if old["ids"]:
            store.delete(ids=old["ids"])
        chunks = split_file(path, chunk_size, chunk_overlap)
        store.add_documents(chunks, ids=[f"{path.name}:{digest}:{c.metadata['chunk']}" for c in chunks])
        report["added"].append(path.name)
        report["chunks"] += len(chunks)
    return report
