'use strict';

/**
 * Embedder interface (duck-typed): any embedder must expose
 *   embed(text: string): number[]
 * returning a fixed-length numeric vector.
 */

/**
 * MockHashEmbedder: a deterministic, dependency-free local embedder.
 *
 * It tokenizes text into lowercase word tokens, hashes each token into
 * one of N buckets (a simple string hash, not cryptographic), and
 * accumulates a bag-of-words count vector. The vector is then L2
 * normalized so cosine similarity behaves sensibly.
 *
 * This is NOT a semantic embedding model - it has no notion of meaning
 * beyond shared/hashed vocabulary. It is intentionally simple so that
 * tests are fully deterministic and require no API key, network access,
 * or ML runtime. Documents that share vocabulary will score as similar;
 * documents about unrelated topics with disjoint vocabulary will not.
 */
class MockHashEmbedder {
  constructor(dimensions = 128) {
    this.dimensions = dimensions;
  }

  embed(text) {
    const vector = new Array(this.dimensions).fill(0);
    const tokens = tokenize(text);

    for (const token of tokens) {
      const bucket = hashString(token) % this.dimensions;
      vector[bucket] += 1;
    }

    return normalize(vector);
  }
}

// A small stopword list so extremely common function words don't dominate
// the bag-of-words vector and drown out topical/content words. This is a
// deliberately short, hand-picked list - not a linguistic resource.
const STOPWORDS = new Set([
  'a', 'an', 'the', 'is', 'are', 'was', 'were', 'be', 'been', 'to', 'of',
  'and', 'or', 'in', 'on', 'for', 'with', 'as', 'by', 'at', 'from', 'it',
  'this', 'that', 'these', 'those', 'how', 'what', 'when', 'where', 'why',
  'does', 'do', 'did', 'can', 'you', 'your', 'i', 'we', 'they', 'he', 'she',
]);

function tokenize(text) {
  const words = String(text)
    .toLowerCase()
    .replace(/[^a-z0-9\s]/g, ' ')
    .split(/\s+/)
    .filter(Boolean)
    .filter((word) => !STOPWORDS.has(word));

  // Very light plural normalization (e.g. "eruptions" -> "eruption",
  // "volcanoes" partially normalized) so simple singular/plural variants
  // of the same content word contribute to the same hash bucket.
  return words.map((word) => (word.length > 4 && word.endsWith('s') ? word.slice(0, -1) : word));
}

// Simple deterministic string hash (djb2 variant). Not for security use.
function hashString(str) {
  let hash = 5381;
  for (let i = 0; i < str.length; i++) {
    hash = (hash * 33) ^ str.charCodeAt(i);
  }
  // Force unsigned.
  return Math.abs(hash);
}

function normalize(vector) {
  const magnitude = Math.sqrt(vector.reduce((sum, v) => sum + v * v, 0));
  if (magnitude === 0) return vector;
  return vector.map((v) => v / magnitude);
}

/**
 * OpenAIEmbedder (STUB - NOT USED BY DEFAULT, NOT TESTED HERE).
 *
 * This is a thin wrapper around the OpenAI embeddings REST API. It is
 * provided for completeness behind the same Embedder interface, but it
 * requires a real OPENAI_API_KEY and network access. No test in this
 * repo exercises this class - it is honestly documented as untested.
 */
class OpenAIEmbedder {
  constructor(apiKey = process.env.OPENAI_API_KEY, model = 'text-embedding-3-small') {
    if (!apiKey) {
      throw new Error('OpenAIEmbedder requires an OPENAI_API_KEY (not set).');
    }
    this.apiKey = apiKey;
    this.model = model;
  }

  async embed(text) {
    const res = await fetch('https://api.openai.com/v1/embeddings', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${this.apiKey}`,
      },
      body: JSON.stringify({ input: text, model: this.model }),
    });

    if (!res.ok) {
      const body = await res.text();
      throw new Error(`OpenAI embeddings request failed: ${res.status} ${body}`);
    }

    const data = await res.json();
    return data.data[0].embedding;
  }
}

module.exports = { MockHashEmbedder, OpenAIEmbedder, tokenize, hashString, normalize };
