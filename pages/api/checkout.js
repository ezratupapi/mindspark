import Stripe from 'stripe';

// Two ways to take payment:
// 1. CHECKOUT_URL: a hosted payment link from Polar, Lemon Squeezy or PayPal.
//    Works without a US company. Set the $149/month + 14-day trial there.
// 2. STRIPE_SECRET_KEY: Stripe Checkout, once you have a US company.
export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });

  if (process.env.CHECKOUT_URL) return res.json({ url: process.env.CHECKOUT_URL });

  if (!process.env.STRIPE_SECRET_KEY) {
    return res.status(503).json({ error: 'Payments are not set up yet. Set CHECKOUT_URL or STRIPE_SECRET_KEY.' });
  }

  const stripe = new Stripe(process.env.STRIPE_SECRET_KEY);
  const origin = req.headers.origin || `https://${req.headers.host}`;

  try {
    const session = await stripe.checkout.sessions.create({
      mode: 'subscription',
      line_items: [
        {
          price_data: {
            currency: 'usd',
            product_data: { name: 'QuoteChaser: automatic quote follow-up' },
            unit_amount: 14900,
            recurring: { interval: 'month' },
          },
          quantity: 1,
        },
      ],
      subscription_data: { trial_period_days: 14 },
      success_url: `${origin}/success`,
      cancel_url: `${origin}/`,
    });
    res.json({ url: session.url });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}
