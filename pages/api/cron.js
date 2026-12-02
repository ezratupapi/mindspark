// Sends every follow-up that is due. Call this once an hour or once a day
// (vercel.json, a server cron, or cron-job.org) with ?secret=CRON_SECRET.
import { listQuotes, updateQuote } from '../../lib/store';
import { nextStep, STEPS } from '../../lib/followups';
import { sendSms, sendEmail } from '../../lib/send';

export default async function handler(req, res) {
  const secret = process.env.CRON_SECRET;
  const given = req.query.secret || (req.headers.authorization || '').replace('Bearer ', '');
  if (secret && given !== secret) return res.status(401).json({ error: 'Unauthorized' });

  const now = new Date();
  const results = [];

  for (const q of listQuotes()) {
    const n = nextStep(q);
    if (!n || n.dueAt > now) continue;

    const body = n.step.text(q);
    const r = q.phone
      ? await sendSms(q.phone, body)
      : await sendEmail(q.email, `Your quote from ${q.businessName}`, body);

    const sent = [...q.sent, { step: n.index, at: now.toISOString(), channel: q.phone ? 'sms' : 'email', ok: r.ok, error: r.error }];
    const done = r.ok && n.index === STEPS.length - 1;
    updateQuote(q.id, { sent, ...(done ? { status: 'done' } : {}) });
    results.push({ id: q.id, customer: q.customerName, step: n.index + 1, ...r });
  }

  res.json({ ranAt: now.toISOString(), sent: results.length, results });
}
