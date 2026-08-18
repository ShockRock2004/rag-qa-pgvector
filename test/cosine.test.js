'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { cosineSimilarity } = require('../src/vectorStore/cosine');

test('cosineSimilarity of identical vectors is 1', () => {
  const a = [1, 2, 3];
  const b = [1, 2, 3];
  assert.equal(cosineSimilarity(a, b), 1);
});

test('cosineSimilarity of orthogonal vectors is 0', () => {
  const a = [1, 0];
  const b = [0, 1];
  assert.equal(cosineSimilarity(a, b), 0);
});

test('cosineSimilarity of opposite vectors is -1', () => {
  const a = [1, 2, 3];
  const b = [-1, -2, -3];
  assert.equal(cosineSimilarity(a, b), -1);
});

test('cosineSimilarity matches known hand-computed value', () => {
  // a = [1, 2, 0], b = [2, 0, 1]
  // dot = 1*2 + 2*0 + 0*1 = 2
  // |a| = sqrt(1+4+0) = sqrt(5), |b| = sqrt(4+0+1) = sqrt(5)
  // cos = 2 / (sqrt(5)*sqrt(5)) = 2/5 = 0.4
  const a = [1, 2, 0];
  const b = [2, 0, 1];
  const result = cosineSimilarity(a, b);
  assert.ok(Math.abs(result - 0.4) < 1e-9, `expected ~0.4, got ${result}`);
});

test('cosineSimilarity returns 0 for zero-magnitude vector', () => {
  const a = [0, 0, 0];
  const b = [1, 2, 3];
  assert.equal(cosineSimilarity(a, b), 0);
});

test('cosineSimilarity throws on mismatched lengths', () => {
  assert.throws(() => cosineSimilarity([1, 2], [1, 2, 3]), RangeError);
});
