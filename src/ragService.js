'use strict';

const { randomUUID } = require('crypto');
const { chunkDocument } = require('./chunker');
const { MockHashEmbedder } = require('./embedder');
const { MemoryVectorStore } = require('./vectorStore/MemoryVectorStore');

/**
 * RagService ties together chunking, embedding, and vector storage.
 *
 * By default it uses:
 *   - MockHashEmbedder (deterministic, no API key, no network)
 *   - MemoryVectorStore (real cosine-similarity search, in-process)
 *
 * If a DATABASE_URL environment variable is set, it will instead lazily
 * construct a PgVectorStore backed by a `pg` Pool pointed at that URL.
 * That path is real code but is NOT covered by this repo's test suite -
 * see src/vectorStore/PgVectorStore.js for details.
 */
class RagService {
  constructor(opts = {}) {
    this.embedder = opts.embedder || new MockHashEmbedder(128);
    this.store = opts.store || createDefaultStore();
  }

  async ingest(doc) {
    const { id: docId = randomUUID(), text, metadata = {} } = doc;

    if (!text || typeof text !== 'string') {
      throw new TypeError('ingest requires a non-empty "text" string field');
    }

    const chunks = chunkDocument(text);
    const records = chunks.map((chunkText, index) => ({
      id: `${docId}::${index}`,
      text: chunkText,
      vector: this.embedder.embed(chunkText),
      metadata: { ...metadata, docId, chunkIndex: index },
    }));

    if (records.length > 0) {
      await this.store.add(records);
    }

    return { docId, chunkCount: records.length };
  }

  async query(question, topK = 3) {
    if (!question || typeof question !== 'string') {
      throw new TypeError('query requires a non-empty "question" string field');
    }

    const vector = this.embedder.embed(question);
    const results = await this.store.query(vector, topK);

    return { question, results };
  }
}

function createDefaultStore() {
  if (process.env.DATABASE_URL) {
    // Only require pg / construct a real Pool when explicitly configured.
    // This path is real but untested here (see PgVectorStore.js).
    const { Pool } = require('pg');
    const { PgVectorStore } = require('./vectorStore/PgVectorStore');
    const pool = new Pool({ connectionString: process.env.DATABASE_URL });
    return new PgVectorStore(pool);
  }

  return new MemoryVectorStore();
}

module.exports = { RagService, createDefaultStore };
