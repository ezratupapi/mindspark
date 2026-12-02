// Sends every follow-up that is due. Call this once a day (cron-job.org or a
// server cron) with ?secret=CRON_SECRET.
import { listQuotes, updateQuote } from '../../lib/store';
import { nextStep, STEPS, emailText } from '../../lib/followups';
import { pickChannel, sendSms, sendEmail } from '../../lib/send';

export default async function handler(req, res) {
  const secret = process.env.CRON_SECRET;
  const given = req.query.secret || (req.headers.authorization || '').replace('Bearer ', '');
  if (secret && given !== secret) return res.status(401).json({ error: 'Unauthorized' });

  const now = new Date();
  const results = [];
  const skipped = [];

  for (const q of listQuotes()) {
    const n = nextStep(q);
    if (!n || n.dueAt > now) continue;

    const channel = pickChannel(q);
    if (!channel) {
      skipped.push({ id: q.id, customer: q.customerName, reason: 'Phone only and SMS is not set up. Add an email.' });
      continue;
    }

    const r =
      channel === 'sms'
        ? await sendSms(q.phone, n.step.text(q))
        : await sendEmail({
            to: q.email,
            fromName: q.businessName,
            replyTo: q.businessEmail,
            subject: `Your ${q.job} quote from ${q.businessName}`,
            text: emailText(n.step, q),
          });

    const sent = [...q.sent, { step: n.index, at: now.toISOString(), channel, ok: r.ok, error: r.error }];
    const done = r.ok && n.index === STEPS.length - 1;
    updateQuote(q.id, { sent, ...(done ? { status: 'done' } : {}) });
    results.push({ id: q.id, customer: q.customerName, step: n.index + 1, channel, ...r });
  }

  res.json({ ranAt: now.toISOString(), sent: results.length, results, skipped });
}
