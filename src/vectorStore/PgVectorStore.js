'use strict';

/**
 * PgVectorStore: a pgvector-backed VectorStore implementation.
 *
 * STATUS: This is REAL code - real SQL, real use of the pgvector `<=>`
 * cosine-distance operator, real parameterized queries via the `pg`
 * driver. It is NOT exercised by the test suite in this repo and is
 * NOT required for `npm test` or `npm start` (the default embedder)
 * to work. It is only instantiated by the app when a `DATABASE_URL`
 * environment variable is set (see src/ragService.js).
 *
 * It is written to the best of my knowledge of the pgvector extension's
 * SQL surface, but it has not been run against a live Postgres instance
 * with the pgvector extension installed. Treat it as an honest, real,
 * but UNTESTED implementation. If you point DATABASE_URL at a real
 * Postgres + pgvector database, you may need to adjust column types or
 * index setup for your exact pgvector version.
 *
 * Expected table schema (create it yourself before use):
 *
 *   CREATE EXTENSION IF NOT EXISTS vector;
 *   CREATE TABLE IF NOT EXISTS chunks (
 *     id TEXT PRIMARY KEY,
 *     text TEXT NOT NULL,
 *     metadata JSONB DEFAULT '{}'::jsonb,
 *     embedding VECTOR(128)
 *   );
 *
 * Adjust VECTOR(128) to match your embedder's dimensionality.
 */
class PgVectorStore {
  /**
   * @param {import('pg').Pool} pool a `pg` Pool connected to a Postgres
   *   instance with the pgvector extension enabled.
   * @param {object} [opts]
   * @param {string} [opts.table='chunks']
   */
  constructor(pool, opts = {}) {
    if (!pool) {
      throw new Error('PgVectorStore requires a pg Pool instance');
    }
    this.pool = pool;
    this.table = opts.table || 'chunks';
  }

  async add(records) {
    // Real parameterized INSERT using pgvector's array-literal input
    // format for the `vector` type, e.g. '[0.1,0.2,0.3]'.
    const text = `
      INSERT INTO ${this.table} (id, text, metadata, embedding)
      VALUES ($1, $2, $3, $4)
      ON CONFLICT (id) DO UPDATE
        SET text = EXCLUDED.text,
            metadata = EXCLUDED.metadata,
            embedding = EXCLUDED.embedding
    `;

    for (const record of records) {
      const embeddingLiteral = `[${record.vector.join(',')}]`;
      await this.pool.query(text, [
        record.id,
        record.text,
        JSON.stringify(record.metadata || {}),
        embeddingLiteral,
      ]);
    }
  }

  async query(vector, topK = 3) {
    // `<=>` is pgvector's cosine-distance operator (0 = identical
    // direction, larger = less similar). We convert distance to a
    // similarity score for a result shape consistent with
    // MemoryVectorStore (1 - distance is a common convention for
    // normalized vectors, matching cosine similarity).
    const embeddingLiteral = `[${vector.join(',')}]`;
    const sql = `
      SELECT id, text, metadata, (embedding <=> $1) AS distance
      FROM ${this.table}
      ORDER BY embedding <=> $1
      LIMIT $2
    `;

    const result = await this.pool.query(sql, [embeddingLiteral, topK]);

    return result.rows.map((row) => ({
      id: row.id,
      text: row.text,
      metadata: row.metadata,
      score: 1 - row.distance,
    }));
  }
}

module.exports = { PgVectorStore };
