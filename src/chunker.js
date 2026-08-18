'use strict';

/**
 * Real chunking logic.
 *
 * Primary strategy: split markdown-style documents on heading lines
 * (^#, ^##, ^###, ...). Each heading starts a new chunk that includes
 * the heading text plus all body lines until the next heading (or EOF).
 *
 * Fallback strategy: if a document has no heading lines at all, split it
 * into fixed-size chunks (by character count, on whitespace boundaries
 * where possible) so headless plain text still gets chunked coherently.
 */

const HEADING_RE = /^(#{1,6})\s+(.*)$/;

/**
 * @param {string} text raw document text
 * @param {object} [opts]
 * @param {number} [opts.fixedChunkSize=400] max chars per fallback chunk
 * @returns {string[]} array of chunk strings (trimmed, non-empty)
 */
function chunkDocument(text, opts = {}) {
  const fixedChunkSize = opts.fixedChunkSize || 400;

  if (typeof text !== 'string' || text.trim().length === 0) {
    return [];
  }

  const lines = text.split(/\r?\n/);
  const hasHeadings = lines.some((line) => HEADING_RE.test(line));

  if (hasHeadings) {
    return chunkByHeadings(lines);
  }

  return chunkFixedSize(text, fixedChunkSize);
}

function chunkByHeadings(lines) {
  const chunks = [];
  let current = [];

  for (const line of lines) {
    if (HEADING_RE.test(line)) {
      if (current.length > 0) {
        const joined = current.join('\n').trim();
        if (joined.length > 0) chunks.push(joined);
      }
      current = [line];
    } else {
      current.push(line);
    }
  }

  if (current.length > 0) {
    const joined = current.join('\n').trim();
    if (joined.length > 0) chunks.push(joined);
  }

  return chunks;
}

function chunkFixedSize(text, size) {
  const words = text.split(/\s+/).filter(Boolean);
  const chunks = [];
  let current = [];
  let currentLen = 0;

  for (const word of words) {
    const addedLen = word.length + (current.length > 0 ? 1 : 0);
    if (currentLen + addedLen > size && current.length > 0) {
      chunks.push(current.join(' '));
      current = [];
      currentLen = 0;
    }
    current.push(word);
    currentLen += addedLen;
  }

  if (current.length > 0) {
    chunks.push(current.join(' '));
  }

  return chunks;
}

module.exports = { chunkDocument, chunkByHeadings, chunkFixedSize };
