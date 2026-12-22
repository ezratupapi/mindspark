import { stripe } from './_stripe.js';

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });
  const host = process.env.SITE_URL || (process.env.VERCEL_PROJECT_PRODUCTION_URL && `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}`);
  if (!process.env.STRIPE_SECRET_KEY || !host) return res.status(503).json({ error: 'Payments are not set up yet.' });
  const site = host.replace(/\/$/, '');
  try {
    const session = await stripe('checkout/sessions', {
      mode: 'payment',
      'line_items[0][quantity]': '1',
      'line_items[0][price_data][currency]': 'gbp',
      'line_items[0][price_data][unit_amount]': '2900', // Also shown on the pages: change both.
      'line_items[0][price_data][product_data][name]': 'OwedPlus Pro (one-off payment)',
      'metadata[product]': 'owedplus',
      allow_promotion_codes: 'true',
      success_url: `${site}/app.html?licence={CHECKOUT_SESSION_ID}`,
      cancel_url: `${site}/#pricing`,
    });
    return res.status(200).json({ url: session.url });
  } catch (e) {
    console.error('checkout', e.message);
    return res.status(502).json({ error: 'The payment page could not be opened. You have not been charged.' });
  }
}
