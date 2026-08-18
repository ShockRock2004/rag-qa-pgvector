'use strict';

/**
 * Real cosine similarity between two equal-length numeric vectors.
 * Returns a value in [-1, 1] (1 = identical direction, 0 = orthogonal,
 * -1 = opposite direction). Returns 0 if either vector has zero magnitude.
 */
function cosineSimilarity(a, b) {
  if (!Array.isArray(a) || !Array.isArray(b)) {
    throw new TypeError('cosineSimilarity requires two arrays');
  }
  if (a.length !== b.length) {
    throw new RangeError('cosineSimilarity requires vectors of equal length');
  }

  let dot = 0;
  let magA = 0;
  let magB = 0;

  for (let i = 0; i < a.length; i++) {
    dot += a[i] * b[i];
    magA += a[i] * a[i];
    magB += b[i] * b[i];
  }

  const denom = Math.sqrt(magA) * Math.sqrt(magB);
  if (denom === 0) return 0;

  return dot / denom;
}

module.exports = { cosineSimilarity };
