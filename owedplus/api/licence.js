import { stripe } from './_stripe.js';

// The licence key is the Stripe Checkout session ID, so there is no database to run.
export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });
  const key = String(req.query.key || '');
  if (!/^cs_(live|test)_[A-Za-z0-9]{10,200}$/.test(key)) return res.status(400).json({ error: 'That does not look like a licence key. It starts with cs_.' });
  if (!process.env.STRIPE_SECRET_KEY) return res.status(503).json({ error: 'Payments are not set up yet.' });
  try {
    const s = await stripe(`checkout/sessions/${key}?expand[]=payment_intent.latest_charge`);
    if (s.metadata?.product !== 'owedplus') return res.status(404).json({ error: 'No purchase was found for that key.' });
    if (s.payment_intent?.latest_charge?.refunded) return res.status(403).json({ error: 'This purchase was refunded.' });
    // no_payment_required covers a 100% discount code.
    if (!['paid', 'no_payment_required'].includes(s.payment_status) || s.status !== 'complete') return res.status(402).json({ error: 'The payment has not completed yet. Try again in a few minutes.' });
    return res.status(200).json({ valid: true });
  } catch (e) {
    if (e.status === 404) return res.status(404).json({ error: 'No purchase was found for that key.' });
    console.error('licence', e.message);
    return res.status(502).json({ error: 'Your licence could not be checked. Try again in a minute.' });
  }
}
