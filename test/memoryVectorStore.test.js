'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { MemoryVectorStore } = require('../src/vectorStore/MemoryVectorStore');

test('MemoryVectorStore.query ranks stored vectors by cosine similarity, highest first', async () => {
  const store = new MemoryVectorStore();

  await store.add([
    { id: 'a', text: 'vector A', vector: [1, 0, 0] },
    { id: 'b', text: 'vector B', vector: [0, 1, 0] },
    { id: 'c', text: 'vector C', vector: [0.9, 0.1, 0] },
  ]);

  const results = await store.query([1, 0, 0], 3);

  assert.equal(results.length, 3);
  assert.equal(results[0].id, 'a');
  assert.equal(results[1].id, 'c');
  assert.equal(results[2].id, 'b');
  assert.ok(results[0].score >= results[1].score);
  assert.ok(results[1].score >= results[2].score);
});

test('MemoryVectorStore.query respects topK', async () => {
  const store = new MemoryVectorStore();
  await store.add([
    { id: 'a', vector: [1, 0], text: 'a' },
    { id: 'b', vector: [0, 1], text: 'b' },
    { id: 'c', vector: [1, 1], text: 'c' },
  ]);

  const results = await store.query([1, 0], 2);
  assert.equal(results.length, 2);
});
