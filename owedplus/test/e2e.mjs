// Browser run against a fake Stripe. Needs Playwright: node test/e2e.mjs
import { createRequire } from 'node:module';
import http from 'node:http';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const shots = process.env.SHOTS;

let refunded = false, base;
const fake = http.createServer((q, r) => { r.setHeader('Content-Type', 'application/json'); r.end(JSON.stringify(q.method === 'POST' ? { url: `${base}/app.html?licence=cs_test_abcdefghij1234` } : { status: 'complete', payment_status: 'paid', metadata: { product: 'owedplus' }, payment_intent: { latest_charge: { refunded } } })); });
await new Promise(r => fake.listen(0, r));
process.env.STRIPE_API_BASE = `http://localhost:${fake.address().port}`; process.env.STRIPE_SECRET_KEY = 'sk_test_x';
const { server } = await import('../dev-server.js');
await new Promise(r => server.listen(0, r));
base = `http://localhost:${server.address().port}`; process.env.SITE_URL = base;

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1280, height: 860 } });
await ctx.route(/googleapis|gstatic/, r => r.abort());
const p = await ctx.newPage(); const errors = [];
p.on('pageerror', e => errors.push(e.message));
const shot = async n => shots && p.screenshot({ path: `${shots}/${n}.png` });

await p.goto(base); await p.fill('#amount', '5000');
assert.match(await p.textContent('#o-fixed'), /£70\.00/); await shot('landing');
if (shots) await p.screenshot({ path: `${shots}/landing-full.png`, fullPage: true });
await p.fill('#amount', 'abc'); assert.equal(await p.textContent('#o-total'), '–'); await p.fill('#amount', '5000');

await p.goto(base + '/app.html'); await p.click('text=Try an example'); await shot('app');
await p.click('#add'); assert.equal(await p.inputValue('#i-amount'), '5000');
await p.fill('#i-client', '<img src=x onerror=alert(1)> Ltd'); await p.fill('#i-number', 'A-7'); await p.click('text=Save invoice');
assert.equal(await p.locator('.inv').count(), 1); assert.match(await p.textContent('.inv'), /<img/); // example removed, name not run as HTML
await p.click('#add'); assert.ok(await p.isVisible('#pro-off')); await p.click('#d-pro [data-close]'); // free limit
await p.click('text=Write letter'); await p.fill('#m-name', 'Sam Lee'); await p.click('text=Save details');
assert.ok(await p.isVisible('#gate')); assert.equal(await p.inputValue('#text'), '');
await p.click('#stages >> text=Overdue notice'); assert.match(await p.inputValue('#text'), /Sam Lee/);

await p.click('#stages >> text=Letter before action'); await p.click('#gate [data-buy]'); // buy, return, unlock
await p.waitForFunction(() => /Pro is active\./.test(document.getElementById('notice').textContent));
assert.ok(!p.url().includes('licence='));
await p.click('text=Write letter'); await p.click('#stages >> text=Letter before action'); assert.match(await p.inputValue('#text'), /court proceedings/); await shot('letter');
await p.evaluate(() => { window.print = () => {}; }); await p.click('#printb'); await p.emulateMedia({ media: 'print' });
assert.ok(await p.isVisible('#print')); await shot('print'); await p.emulateMedia({ media: null });
await p.click('#sent'); assert.match(await p.textContent('.inv'), /Letter before action sent/);

await p.click('.inv >> text=Payments'); await p.fill('#p-amount', '9999'); await p.click('text=Add payment'); assert.match(await p.textContent('#pay-err'), /Only £5,000/);
await p.fill('#p-amount', '5000'); await p.click('text=Add payment'); await p.click('#d-pay [data-close]');
assert.match(await p.textContent('.inv'), /Paid 45 days late/); await p.click('text=Write letter'); assert.match(await p.inputValue('#text'), /Thank you for paying/); await p.click('#d-letter [data-close]');

const [csv] = await Promise.all([p.waitForEvent('download'), p.click('#csv')]); assert.match(csv.suggestedFilename(), /csv$/);
const [bk] = await Promise.all([p.waitForEvent('download'), p.click('#backup')]); const file = await bk.path();
await p.click('.inv >> text=Edit'); await p.click('#del'); await p.click('#del'); assert.equal(await p.locator('.inv').count(), 0);
await p.setInputFiles('#file', file); await p.waitForSelector('.inv'); assert.match(await p.textContent('#notice'), /Restored 1 invoice/);

refunded = true; await p.reload(); await p.waitForFunction(() => /refunded/.test(document.getElementById('notice').textContent));
assert.equal(await p.textContent('#pro'), 'Pro licence');

await p.setViewportSize({ width: 360, height: 760 });
for (const u of ['', 'app.html', 'late-payment-interest-rates.html', 'late-payment-compensation.html', 'letter-before-action.html', 'terms.html', 'privacy.html']) {
  await p.goto(`${base}/${u}`); assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `sideways scroll on ${u}`); if (!u || u === 'app.html') await shot('phone-' + (u ? 'app' : 'landing'));
  for (const h of await p.$$eval('a[href]', a => a.map(x => x.href))) if (h.startsWith(base)) assert.ok((await ctx.request.get(h)).ok(), h);
}
assert.deepEqual(errors, []);
console.log('e2e passed'); await browser.close(); server.close(); fake.close(); process.exit(0);
