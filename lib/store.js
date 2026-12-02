// Tiny JSON-file store. Good enough for your first ~20 clients on a server with
// a persistent disk (Railway, Render, a VPS). Swap for Postgres before scaling.
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';

const FILE = process.env.DATA_FILE || path.join(process.cwd(), 'data', 'db.json');

function load() {
  try {
    return JSON.parse(fs.readFileSync(FILE, 'utf8'));
  } catch {
    return { quotes: [] };
  }
}

function save(db) {
  fs.mkdirSync(path.dirname(FILE), { recursive: true });
  const tmp = `${FILE}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(db, null, 2));
  fs.renameSync(tmp, FILE);
}

export function listQuotes() {
  return load().quotes.sort((a, b) => b.createdAt.localeCompare(a.createdAt));
}

export function createQuote(fields) {
  const db = load();
  const quote = {
    id: crypto.randomUUID(),
    status: 'open', // open | won | lost | done
    sent: [], // follow-up steps already sent: [{ step, at, channel, ok, error }]
    createdAt: new Date().toISOString(),
    ...fields,
  };
  db.quotes.push(quote);
  save(db);
  return quote;
}

export function updateQuote(id, patch) {
  const db = load();
  const q = db.quotes.find((x) => x.id === id);
  if (!q) return null;
  Object.assign(q, patch);
  save(db);
  return q;
}
