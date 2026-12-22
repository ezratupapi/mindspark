// Minimal Stripe REST client. No SDK, so there is nothing to install.
const API = process.env.STRIPE_API_BASE || 'https://api.stripe.com';

export async function stripe(path, params) {
  const res = await fetch(`${API}/v1/${path}`, {
    method: params ? 'POST' : 'GET',
    headers: {
      Authorization: `Bearer ${process.env.STRIPE_SECRET_KEY}`,
      ...(params && { 'Content-Type': 'application/x-www-form-urlencoded' }),
    },
    body: params && new URLSearchParams(params).toString(),
    signal: AbortSignal.timeout(10000),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(new Error(data.error?.message || `Stripe ${res.status}`), { status: res.status });
  return data;
}
