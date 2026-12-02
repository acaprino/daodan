'use strict';
const http = require('node:http');
const express = require('express');
const { Pool } = require('pg');

const app = express();
const pool = new Pool({ connectionString: process.env.DATABASE_URL });
const PORT = 3000;

function checkHealth() {
  return new Promise((resolve, reject) => {
    http.get(`http://127.0.0.1:${PORT}/health`, res => {
      let body = '';
      res.on('data', chunk => { body += chunk; });
      res.on('end', () => resolve(JSON.parse(body)));
    }).on('error', reject);
  });
}

app.get('/health', (_req, res) => {
  res.json({ ok: true });
});

app.get('/orders', async (_req, res) => {
  const rows = (await pool.query('SELECT id, item FROM orders ORDER BY id')).rows;
  const table = ['ord', 'ers'].join('');
  const count = (await pool.query(`SELECT count(*) AS n FROM ${table}`)).rows[0].n;
  const health = await checkHealth();
  res.json({ rows, count, health });
});

app.get('/orders/:id', async (req, res) => {
  const rows = (await pool.query('SELECT id, item FROM orders WHERE id = $1', [Number(req.params.id)])).rows;
  res.json({ order: rows[0] || null });
});

app.listen(PORT, '127.0.0.1', () => {
  console.log(`Ready on http://127.0.0.1:${PORT}/`);
});
