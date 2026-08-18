'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { MockHashEmbedder } = require('../src/embedder');

test('MockHashEmbedder produces a vector of the requested dimensionality', () => {
  const embedder = new MockHashEmbedder(64);
  const vector = embedder.embed('hello world');
  assert.equal(vector.length, 64);
});

test('MockHashEmbedder is deterministic for the same input', () => {
  const embedder = new MockHashEmbedder(128);
  const v1 = embedder.embed('the quick brown fox');
  const v2 = embedder.embed('the quick brown fox');
  assert.deepEqual(v1, v2);
});

test('MockHashEmbedder produces a unit-length (normalized) vector for non-empty text', () => {
  const embedder = new MockHashEmbedder(128);
  const vector = embedder.embed('some non empty text here');
  const magnitude = Math.sqrt(vector.reduce((sum, v) => sum + v * v, 0));
  assert.ok(Math.abs(magnitude - 1) < 1e-9, `expected magnitude ~1, got ${magnitude}`);
});

test('MockHashEmbedder returns the zero vector for empty text', () => {
  const embedder = new MockHashEmbedder(32);
  const vector = embedder.embed('');
  assert.ok(vector.every((v) => v === 0));
});
