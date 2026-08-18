'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { RagService } = require('../src/ragService');
const { MemoryVectorStore } = require('../src/vectorStore/MemoryVectorStore');
const { MockHashEmbedder } = require('../src/embedder');
const fixtureDocs = require('./fixtures/docs');

test('RagService retrieves the correct topic chunk for a related question', async () => {
  const rag = new RagService({
    embedder: new MockHashEmbedder(128),
    store: new MemoryVectorStore(),
  });

  for (const doc of fixtureDocs) {
    await rag.ingest(doc);
  }

  const { results } = await rag.query('How does magma cause a volcanic eruption?', 1);

  assert.equal(results.length, 1);
  assert.equal(results[0].metadata.docId, 'volcanoes');
});

test('RagService retrieves the correct topic chunk for a gardening question', async () => {
  const rag = new RagService({
    embedder: new MockHashEmbedder(128),
    store: new MemoryVectorStore(),
  });

  for (const doc of fixtureDocs) {
    await rag.ingest(doc);
  }

  const { results } = await rag.query('What kind of soil and watering do tomatoes need in a garden?', 1);

  assert.equal(results.length, 1);
  assert.equal(results[0].metadata.docId, 'gardening');
});

test('RagService.ingest reports the number of chunks created', async () => {
  const rag = new RagService({
    embedder: new MockHashEmbedder(128),
    store: new MemoryVectorStore(),
  });

  const { chunkCount } = await rag.ingest({
    id: 'multi-section',
    text: '# One\nfirst section text\n## Two\nsecond section text',
  });

  assert.equal(chunkCount, 2);
});
