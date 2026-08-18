'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { chunkDocument } = require('../src/chunker');

const HEADING_DOC = `# Introduction
This project is about testing chunking logic.
It has a short intro.

## Background
Some background text goes here.
More background details on a second line.

## Usage
Here is how you use it.
`;

test('chunkDocument splits a heading-based doc into the correct number of chunks', () => {
  const chunks = chunkDocument(HEADING_DOC);
  assert.equal(chunks.length, 3);
});

test('chunkDocument keeps heading text with its body in the same chunk', () => {
  const chunks = chunkDocument(HEADING_DOC);
  assert.match(chunks[0], /^# Introduction/);
  assert.match(chunks[0], /short intro/);

  assert.match(chunks[1], /^## Background/);
  assert.match(chunks[1], /background text/);

  assert.match(chunks[2], /^## Usage/);
  assert.match(chunks[2], /how you use it/);
});

test('chunkDocument falls back to fixed-size chunking for headless text', () => {
  const words = new Array(200).fill('word').join(' ');
  const chunks = chunkDocument(words, { fixedChunkSize: 100 });

  assert.ok(chunks.length > 1, 'expected more than one fallback chunk');
  for (const chunk of chunks) {
    assert.ok(chunk.length <= 105, `chunk exceeded expected size bound: ${chunk.length}`);
  }
});

test('chunkDocument returns empty array for empty input', () => {
  assert.deepEqual(chunkDocument(''), []);
  assert.deepEqual(chunkDocument('   '), []);
});

test('chunkDocument handles headless short text as a single fallback chunk', () => {
  const chunks = chunkDocument('just a short sentence with no headings at all');
  assert.equal(chunks.length, 1);
  assert.match(chunks[0], /short sentence/);
});
