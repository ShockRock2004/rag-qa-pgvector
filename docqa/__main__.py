import argparse

from langchain_ollama import ChatOllama

from .embeddings import InstructorEmbeddings
from .ingest import ingest
from .rag import DocQA, open_store
from .settings import load_settings


def build(settings):
    store = open_store(settings, InstructorEmbeddings(settings.embed_model, settings.embed_device))
    llm = ChatOllama(model=settings.llm_model, base_url=settings.ollama_url, temperature=0,
                     num_ctx=4096, keep_alive=-1)
    return store, llm


def show(answer):
    print(f"\n{answer.text}\n")
    for n, source, page, score, _ in answer.sources:
        print(f"  [{n}] {source}" + (f" p.{page}" if page else "") + f"  (score {score})")
    print(f"  retrieve {answer.retrieve_ms:.0f} ms, llm {answer.llm_ms:.0f} ms\n")


def main():
    parser = argparse.ArgumentParser(prog="python -m docqa")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ingest", help="add files or folders").add_argument("paths", nargs="+")
    sub.add_parser("ask", help="ask one question").add_argument("question")
    sub.add_parser("chat", help="ask questions until an empty line")
    args = parser.parse_args()

    s = load_settings()
    store, llm = build(s)
    if args.cmd == "ingest":
        report = ingest(store, args.paths, s.chunk_size, s.chunk_overlap)
        print(f"added {report['added']} ({report['chunks']} chunks), unchanged {report['skipped']}")
        return
    qa = DocQA(store, llm, s.top_k, s.min_score)
    if args.cmd == "ask":
        show(qa.ask(args.question))
    else:
        while question := input("question> ").strip():
            show(qa.ask(question))


if __name__ == "__main__":
    main()
