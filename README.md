# DocQA

Ask questions about your own documents and get answers that come only from them.
DocQA reads PDF, Word, Markdown and text files, finds the passages that answer a
question, and has a local language model answer from those passages with citations.
When the documents do not hold the answer it says so instead of guessing.
Everything runs on one laptop, so no document leaves the machine.

| Part | What it uses |
|---|---|
| Parsing and chunking | LangChain loaders and `RecursiveCharacterTextSplitter` (800 characters, 120 overlap) |
| Embeddings | `hkunlp/instructor-xl` (768 numbers per chunk, bfloat16 on the CPU) |
| Vector database | Chroma, cosine distance, saved on disk |
| Language model | Gemma 3 4B through Ollama, temperature 0 |

Three checks keep answers grounded:
1. **Minimum score.** If no chunk scores at least 0.58, it refuses without calling the model.
2. **Prompt rules.** Answer only from the numbered passages, cite them, never combine facts
   into a new claim, and otherwise reply exactly `I don't know based on the provided documents.`
3. **Citation check.** An answer that cites no real passage is replaced with that refusal.

Ingest is idempotent: each chunk ID holds a hash of its file, so re-ingesting skips
unchanged files and replaces changed ones without duplicates.

## Measured

`tools/evaluate.py` on the sample documents in `samples/` (a made-up company, so the model
cannot answer from memory): 30 answerable questions and 12 that the documents cannot answer.
RTX 3050 laptop GPU (4 GB), 26 November 2026.

| | Guarded (this repo) | Naive baseline |
|---|---|---|
| Right file and answer in the top 4 chunks | 30/30 | 30/30 |
| Correct answers | 29/30 | 30/30 |
| Answerable questions refused | 1/30 | 0/30 |
| Unanswerable questions answered anyway | 1/12 | 2/12 |
| Time per answered question, mean / p95 | 4.8 s / 5.2 s | 4.2 s / 5.1 s |

Read by hand, the baseline made one false claim: asked for the meal allowance on international
trips, it gave the domestic allowance. The guarded version refused that question and made no
false claim. Both versions answered "maximum speed in towing mode" with two true facts instead
of refusing. The cost of the checks is one wrong refusal and about 0.6 s per answer.
The baseline is a plain "use the following context" prompt with no score or citation check.
Most of the time is on the CPU: embedding a question takes about 1.5 s, and Gemma runs half on
the CPU because the 4 GB GPU is shared with the desktop.

## Run

Needs Python 3.12 and [Ollama](https://ollama.com).

```
python -m venv .venv
.venv\Scripts\activate                 # Linux: source .venv/bin/activate
pip install -r requirements.txt
ollama pull gemma3:4b
python tools/convert_model.py          # downloads instructor-xl, saves a 2.5 GB bfloat16 copy
python -m docqa ingest samples         # or any folder of .pdf .docx .md .txt
python -m docqa ask "How many unused leave days can be carried forward?"
python -m docqa chat
```

Settings can be changed with environment variables, for example `DOCQA_TOP_K=6`.

## Test

```
pytest                                  # no models needed, about 5 s
python tools/evaluate.py                # the table above, guarded
python tools/evaluate.py --naive        # the baseline
```
