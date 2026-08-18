'use strict';

const express = require('express');
const { RagService } = require('./ragService');

function createApp(ragService = new RagService()) {
  const app = express();
  app.use(express.json({ limit: '5mb' }));

  app.post('/ingest', async (req, res) => {
    try {
      const { id, text, metadata } = req.body || {};
      const result = await ragService.ingest({ id, text, metadata });
      res.status(201).json(result);
    } catch (err) {
      res.status(400).json({ error: err.message });
    }
  });

  app.post('/query', async (req, res) => {
    try {
      const { question, topK } = req.body || {};
      const result = await ragService.query(question, topK || 3);
      res.status(200).json(result);
    } catch (err) {
      res.status(400).json({ error: err.message });
    }
  });

  app.get('/health', (req, res) => {
    res.status(200).json({ status: 'ok' });
  });

  return app;
}

if (require.main === module) {
  const app = createApp();
  const port = process.env.PORT || 3000;
  app.listen(port, () => {
    console.log(`rag-qa-pgvector listening on port ${port}`);
    console.log(
      process.env.DATABASE_URL
        ? 'Using PgVectorStore (DATABASE_URL set) - untested code path, see README.'
        : 'Using MemoryVectorStore (default, tested).'
    );
  });
}

module.exports = { createApp };
