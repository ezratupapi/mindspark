import { listQuotes, createQuote } from '../../../lib/store';
import { nextStep } from '../../../lib/followups';

export default function handler(req, res) {
  if (req.method === 'GET') {
    const quotes = listQuotes().map((q) => {
      const n = nextStep(q);
      return { ...q, nextFollowUp: n ? n.dueAt.toISOString() : null };
    });
    return res.json({ quotes });
  }

  if (req.method === 'POST') {
    const { businessName, businessEmail, customerName, phone, email, job, amount, quoteSentAt } = req.body || {};
    if (!businessName || !customerName || !job || (!phone && !email)) {
      return res.status(400).json({ error: 'Need business, customer, job, and a phone or email.' });
    }
    const quote = createQuote({
      businessName: businessName.trim(),
      businessEmail: businessEmail?.trim() || '',
      customerName: customerName.trim(),
      phone: phone?.trim() || '',
      email: email?.trim() || '',
      job: job.trim(),
      amount: Number(amount) || 0,
      quoteSentAt: quoteSentAt ? new Date(quoteSentAt).toISOString() : new Date().toISOString(),
    });
    return res.status(201).json({ quote });
  }

  res.status(405).json({ error: 'Method not allowed' });
}
