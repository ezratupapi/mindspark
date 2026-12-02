import { updateQuote } from '../../../lib/store';

const STATUSES = ['open', 'won', 'lost'];

export default function handler(req, res) {
  if (req.method !== 'PATCH') return res.status(405).json({ error: 'Method not allowed' });
  const { status } = req.body || {};
  if (!STATUSES.includes(status)) return res.status(400).json({ error: 'Bad status' });
  const patch = { status };
  if (status === 'won') patch.wonAt = new Date().toISOString();
  const quote = updateQuote(req.query.id, patch);
  if (!quote) return res.status(404).json({ error: 'Not found' });
  res.json({ quote });
}
