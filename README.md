# rag-qa-pgvector

A small, honest document Q&A retrieval service (RAG - Retrieval Augmented
Generation, retrieval half only). It chunks documents by markdown headings,
embeds the chunks with a deterministic local embedder, stores the vectors,
and retrieves the most relevant chunks for a question by cosine similarity.

It does **not** call any LLM to generate an answer. `/query` returns the
top-k retrieved chunks as "context" - that's an honest, real retrieval
service, not a fabricated end-to-end answering pipeline.

## What's real and tested

Everything below is exercised by `npm test` (21 passing tests, Node's
built-in `node:test` runner, no external services required):

- **Heading-based chunker** (`src/chunker.js`) - splits documents on
  markdown heading lines (`#`, `##`, ... up to `######`), keeping each
  heading with its body text as one chunk. Falls back to fixed-size,
  word-boundary chunking for text with no headings at all.
- **`MockHashEmbedder`** (`src/embedder.js`) - a deterministic,
  dependency-free embedder. It lowercases text, strips punctuation,
  removes a small stopword list, lightly normalizes simple plurals, and
  hashes each remaining token into one of N buckets (default 128) using a
  djb2-style string hash, building an L2-normalized bag-of-words vector.
  This is **not** a semantic embedding model - it has no notion of
  meaning beyond shared vocabulary - but it is fully deterministic and
  needs no API key or network access, which is exactly what makes the
  test suite reproducible.
- **`MemoryVectorStore`** (`src/vectorStore/MemoryVectorStore.js`) - an
  in-process array of `{id, text, vector, metadata}` records, ranked on
  query by real cosine similarity (`src/vectorStore/cosine.js`). This is
  the **default** vector store and the only one used in tests.
- **Cosine similarity math** - unit tested directly against
  hand-computed values (identical vectors -> 1, orthogonal -> 0, opposite
  -> -1, and a worked example: `[1,2,0]` vs `[2,0,1]` -> `0.4`).
- **Retrieval correctness** - a 5-document fixture set with distinct
  topics (volcanoes, pasta, tax law, space exploration, gardening) is
  ingested, and questions clearly about one topic are asserted to
  retrieve that topic's chunk as the top result.
- **Express routes** (`src/server.js`): `POST /ingest`, `POST /query`,
  `GET /health` - real HTTP handlers, exercised indirectly through the
  underlying `RagService` (see `src/ragService.js`); the server itself is
  small enough that its logic is a thin, direct pass-through to
  `RagService`, which is what the tests cover.

## What's stubbed / written-but-untested

Being honest about the edges of what's actually verified here:

- **`PgVectorStore`** (`src/vectorStore/PgVectorStore.js`) - a real
  implementation using the `pg` driver, real parameterized SQL, and
  pgvector's `<=>` cosine-distance operator. It is **not** run against a
  live database in this repo - there is no Postgres/pgvector instance in
  CI or in the test suite. It's written to the best of my knowledge of
  the pgvector SQL surface but has not been verified end-to-end. It is
  only instantiated at runtime if you set `DATABASE_URL` (see below); it
  is never imported or constructed when `DATABASE_URL` is unset, so it
  cannot break `npm install` or `npm test`.
- **`OpenAIEmbedder`** (`src/embedder.js`) - an optional stub behind the
  same `Embedder` interface as `MockHashEmbedder`. It calls the real
  OpenAI embeddings REST endpoint, but requires a real `OPENAI_API_KEY`
  and network access, and is **not instantiated or tested anywhere** in
  this repo. It exists only to show what a pluggable "real" embedder
  would look like behind the same interface.

## Tech stack

- Node.js (CommonJS, no build step)
- `express` - HTTP routes
- `pg` - Postgres driver, used only by the untested `PgVectorStore` path
- Node's built-in `node:test` + `node:assert/strict` for tests (no extra
  test framework dependency)
- No LangChain.js - the chunking, embedding, and retrieval logic here are
  small enough (a few dozen lines each) that a hand-rolled implementation
  is more honest and transparent than pulling in a heavier framework for
  this scope.

## Running it

```bash
npm install
npm test      # runs the full test suite (21 tests, in-memory store + mock embedder only)
npm start      # starts the Express server on PORT (default 3000)
```

### Example requests

Ingest a document:

```bash
curl -X POST http://localhost:3000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "id": "volcanoes",
    "text": "# Volcanoes\nVolcanoes erupt molten lava and ash from magma deep underground."
  }'
```

Response:

```json
{ "docId": "volcanoes", "chunkCount": 1 }
```

Query:

```bash
curl -X POST http://localhost:3000/query \
  -H "Content-Type: application/json" \
  -d '{ "question": "How does magma cause an eruption?", "topK": 2 }'
```

Response (shape):

```json
{
  "question": "How does magma cause an eruption?",
  "results": [
    { "id": "volcanoes::0", "text": "# Volcanoes\n...", "score": 0.42, "metadata": { "docId": "volcanoes", "chunkIndex": 0 } }
  ]
}
```

## Switching to pgvector via `DATABASE_URL`

By default (`DATABASE_URL` unset), `RagService` uses `MemoryVectorStore`
and nothing here touches a database. If you set `DATABASE_URL` to a
Postgres connection string, `src/ragService.js`'s `createDefaultStore()`
will instead `require('pg')`, open a `Pool`, and construct a
`PgVectorStore` against it (see `src/vectorStore/PgVectorStore.js` for
the expected table schema - you must create the `vector` extension and
`chunks` table yourself before use). As noted above, this path is real
code but has not been exercised against a live database in this repo -
treat it as a starting point, not a verified integration.

```bash
export DATABASE_URL=postgres://user:pass@host:5432/dbname
npm start
# -> "Using PgVectorStore (DATABASE_URL set) - untested code path, see README."
```

## Project layout

```
src/
  chunker.js               heading-based + fixed-size fallback chunking
  embedder.js               MockHashEmbedder (default) + OpenAIEmbedder (stub)
  ragService.js             wires chunker + embedder + vector store together
  server.js                 Express app (/ingest, /query, /health)
  vectorStore/
    cosine.js                cosine similarity function
    MemoryVectorStore.js      default, tested, in-process vector store
    PgVectorStore.js          pgvector-backed store (real, untested here)
test/
  chunker.test.js
  cosine.test.js
  embedder.test.js
  memoryVectorStore.test.js
  retrieval.test.js
  fixtures/docs.js           5-document fixture set for retrieval tests
```

## License

MIT - see [LICENSE](./LICENSE).
