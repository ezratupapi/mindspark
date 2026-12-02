// Sends follow-ups by email (Resend) or SMS (Twilio) using plain HTTPS calls.
//
// Email works from anywhere, so it is the default channel. SMS is only used
// once Twilio keys are set (that needs a US company for US texting).
// With no keys at all, everything runs in DRY RUN mode and is only logged.

export const smsReady = () =>
  Boolean(process.env.TWILIO_ACCOUNT_SID && process.env.TWILIO_AUTH_TOKEN && process.env.TWILIO_FROM);

const emailReady = () => Boolean(process.env.RESEND_API_KEY && process.env.EMAIL_FROM);
const dryRun = () => !smsReady() && !emailReady();

// Which channel to use for a quote, or null if it can't be reached yet.
export function pickChannel(q) {
  if (q.phone && smsReady()) return 'sms';
  if (q.email) return 'email';
  if (q.phone && dryRun()) return 'sms'; // local testing: log the text
  return null;
}

export async function sendSms(to, body) {
  if (!smsReady()) {
    console.log(`[DRY RUN sms] to=${to}: ${body}`);
    return { ok: true, dryRun: true };
  }
  const { TWILIO_ACCOUNT_SID: sid, TWILIO_AUTH_TOKEN: token, TWILIO_FROM: from } = process.env;
  const res = await fetch(`https://api.twilio.com/2010-04-01/Accounts/${sid}/Messages.json`, {
    method: 'POST',
    headers: {
      Authorization: 'Basic ' + Buffer.from(`${sid}:${token}`).toString('base64'),
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: new URLSearchParams({ To: to, From: from, Body: body }),
  });
  if (!res.ok) return { ok: false, error: `Twilio ${res.status}: ${await res.text()}` };
  return { ok: true };
}

// The email shows the contractor's business name as the sender, and replies go
// straight to the contractor's own inbox (replyTo).
export async function sendEmail({ to, fromName, replyTo, subject, text }) {
  const name = String(fromName || 'QuoteChaser').replace(/[<>"\r\n]/g, '');
  if (!emailReady()) {
    console.log(`[DRY RUN email] from="${name}" to=${to} replyTo=${replyTo || '-'} subject="${subject}": ${text}`);
    return { ok: true, dryRun: true };
  }
  const payload = { from: `${name} <${process.env.EMAIL_FROM}>`, to, subject, text };
  if (replyTo) payload.reply_to = replyTo;
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) return { ok: false, error: `Resend ${res.status}: ${await res.text()}` };
  return { ok: true };
}
