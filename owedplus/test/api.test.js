import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';

const KEY = 'cs_test_abcdefghij1234';
let last, reply = { status: 200, body: {} };
const fake = http.createServer((q, r) => {
  let b = ''; q.on('data', d => (b += d)).on('end', () => {
    last = { url: q.url, auth: q.headers.authorization, params: new URLSearchParams(b) };
    r.statusCode = reply.status; r.end(JSON.stringify(reply.body));
  });
});
await new Promise(r => fake.listen(0, r));
process.env.STRIPE_API_BASE = `http://localhost:${fake.address().port}`;
const checkout = (await import('../api/checkout.js')).default;
const licence = (await import('../api/licence.js')).default;
test.after(() => fake.close());
console.error = () => {};

async function call(fn, req) {
  const out = {};
  const res = { setHeader() {}, status(c) { out.status = c; return res; }, json(o) { out.body = o; } };
  await fn({ query: {}, ...req }, res); return out;
}
const session = o => ({ status: 200, body: { status: 'complete', payment_status: 'paid', metadata: { product: 'owedplus' }, payment_intent: { latest_charge: { refunded: false } }, ...o } });

test('without keys, both say payments are not set up', async () => {
  assert.equal((await call(checkout, { method: 'POST' })).status, 503);
  assert.equal((await call(licence, { method: 'GET', query: { key: KEY } })).status, 503);
});
test('checkout charges £29 and returns to the app', async () => {
  process.env.STRIPE_SECRET_KEY = 'sk_test_x'; process.env.SITE_URL = 'https://example.test/';
  reply = { status: 200, body: { url: 'https://checkout.stripe.com/x' } };
  assert.equal((await call(checkout, { method: 'POST' })).body.url, 'https://checkout.stripe.com/x');
  assert.equal(last.params.get('line_items[0][price_data][unit_amount]'), '2900');
  assert.equal(last.params.get('success_url'), 'https://example.test/app.html?licence={CHECKOUT_SESSION_ID}');
  assert.equal(last.auth, 'Bearer sk_test_x');
  assert.equal((await call(checkout, { method: 'GET' })).status, 405);
});
test('licence accepts only completed, paid, unrefunded OwedPlus purchases', async () => {
  const check = async (o, key = KEY) => { reply = o; return (await call(licence, { method: 'GET', query: { key } })).status; };
  assert.equal(await check(session()), 200);
  assert.equal(await check(session({ payment_status: 'no_payment_required', payment_intent: null })), 200);
  assert.equal(await check(session({ payment_status: 'unpaid' })), 402);
  assert.equal(await check(session({ metadata: {} })), 404);
  assert.equal(await check(session({ payment_intent: { latest_charge: { refunded: true } } })), 403);
  assert.equal(await check({ status: 404, body: {} }), 404);
  assert.equal(await check({ status: 500, body: {} }), 502);
  assert.equal(await check(session(), '../customers'), 400);
});
