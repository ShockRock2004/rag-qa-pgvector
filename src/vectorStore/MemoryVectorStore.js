'use strict';

const { cosineSimilarity } = require('./cosine');

/**
 * VectorStore interface (duck-typed): any implementation must expose
 *   async add(records: {id, text, vector, metadata}[]): void
 *   async query(vector: number[], topK: number): Promise<{id, text, score, metadata}[]>
 *
 * MemoryVectorStore: the default, real, tested implementation.
 * Stores records in a plain in-process array and performs a real
 * cosine-similarity ranked search over them. No external services.
 */
class MemoryVectorStore {
  constructor() {
    this.records = [];
  }

  async add(records) {
    for (const record of records) {
      if (!record.vector || !Array.isArray(record.vector)) {
        throw new TypeError('Each record must have a numeric vector array');
      }
      this.records.push({
        id: record.id,
        text: record.text,
        vector: record.vector,
        metadata: record.metadata || {},
      });
    }
  }

  async query(vector, topK = 3) {
    const scored = this.records.map((record) => ({
      id: record.id,
      text: record.text,
      metadata: record.metadata,
      score: cosineSimilarity(vector, record.vector),
    }));

    scored.sort((a, b) => b.score - a.score);

    return scored.slice(0, topK);
  }

  async clear() {
    this.records = [];
  }

  size() {
    return this.records.length;
  }
}

module.exports = { MemoryVectorStore };
