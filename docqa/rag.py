import re
import time
from dataclasses import dataclass, field

from langchain_chroma import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

REFUSAL = "I don't know based on the provided documents."

SYSTEM = f"""You answer questions about a company's documents using ONLY the numbered passages below.
Rules:
1. Use only facts written in the passages. Never use outside knowledge, never guess, never estimate.
2. A passage must state the answer directly. Do not combine separate facts to work out an answer
   that no passage states; if that would be needed, refuse as in rule 4.
3. End every sentence with the number of the passage it came from, like [1] or [2][3].
4. If the passages do not contain the answer, reply with exactly this sentence and nothing else:
{REFUSAL}
5. Answer in at most 3 sentences.

Passages:
{{context}}"""

PROMPT = ChatPromptTemplate.from_messages([("system", SYSTEM), ("human", "{question}")])

# The "before" prompt, kept so tools/evaluate.py can measure what the rules above change.
NAIVE_PROMPT = ChatPromptTemplate.from_messages(
    [("system", "Use the following context to answer the question.\n\n{context}"), ("human", "{question}")])


@dataclass
class Answer:
    text: str
    sources: list = field(default_factory=list)      # (number, file, page, score, text)
    refused: bool = False
    retrieve_ms: float = 0.0
    llm_ms: float = 0.0


def open_store(settings, embeddings):
    return Chroma(collection_name=settings.collection, embedding_function=embeddings,
                  persist_directory=settings.db_dir, collection_metadata={"hnsw:space": "cosine"})


def format_context(hits):
    blocks = []
    for n, (doc, _) in enumerate(hits, 1):
        where = doc.metadata["source"] + (f", page {doc.metadata['page']}" if "page" in doc.metadata else "")
        blocks.append(f"[{n}] ({where})\n{doc.page_content}")
    return "\n\n".join(blocks)


def is_refusal(text):
    return text.strip().lower().startswith("i don't know based on the provided documents")


class DocQA:
    def __init__(self, store, llm, top_k=4, min_score=0.58, guarded=True):
        self.store, self.top_k, self.min_score, self.guarded = store, top_k, min_score, guarded
        self.chain = (PROMPT if guarded else NAIVE_PROMPT) | llm | StrOutputParser()

    def retrieve(self, question):
        hits = self.store.similarity_search_with_relevance_scores(question, k=self.top_k)
        return [h for h in hits if h[1] >= self.min_score] if self.guarded else hits

    def ask(self, question) -> Answer:
        start = time.perf_counter()
        hits = self.retrieve(question)
        answer = Answer("", retrieve_ms=(time.perf_counter() - start) * 1000)
        answer.sources = [(n, d.metadata["source"], d.metadata.get("page"), round(s, 3), d.page_content)
                          for n, (d, s) in enumerate(hits, 1)]
        if not hits:                                  # nothing relevant: refuse without asking the model
            answer.text, answer.refused = REFUSAL, True
            return answer

        start = time.perf_counter()
        text = self.chain.invoke({"context": format_context(hits), "question": question}).strip()
        answer.llm_ms = (time.perf_counter() - start) * 1000
        if self.guarded:
            cited = {int(n) for n in re.findall(r"\[(\d+)\]", text)}
            if is_refusal(text) or not cited & set(range(1, len(hits) + 1)):
                text = REFUSAL                         # an answer that cites no passage is not trusted
        answer.text, answer.refused = text, is_refusal(text)
        return answer
