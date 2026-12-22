import test from 'node:test';
import assert from 'node:assert/strict';
import { claim, fixedSum, parseMoney, referenceRate, addDays, daysBetween, isDate, REFERENCE_RATES } from '../public/calc.js';
import { letter, suggestedStage, blocked } from '../public/letters.js';

const inv = (o = {}) => ({ number: '42', client: 'Acme Ltd', amount: 500000, due: '2026-10-01', type: 'company', contractRate: null, payments: [], ...o });
const me = { name: 'Sam Lee', bank: 'Sort code 00-00-00' };

test('interest is simple, daily, at Bank Rate + 8', () => {
  const c = claim(inv(), '2026-10-31'); // 5000 * 11.75% * 30 / 365 = 48.29
  assert.equal(c.rate, 11.75);
  assert.equal(c.daysLate, 30);
  assert.equal(c.interest, 4829);
  assert.equal(c.compensation, 7000);
  assert.equal(c.total, 511829);
});
test('reference rate is fixed by the day interest starts, not the due date', () => {
  assert.equal(claim(inv({ due: '2025-06-29' }), '2025-08-01').base, 4.75);
  assert.equal(claim(inv({ due: '2025-06-30' }), '2025-08-01').base, 4.25);
  assert.equal(claim(inv({ due: '2023-12-31' }), '2026-01-01').base, 5.25);
  assert.equal(referenceRate('2019-12-31'), null);
  assert.equal(referenceRate('2027-07-01'), null);
});
test('rate table has every half-year in order', () => {
  REFERENCE_RATES.forEach(([d], i) => assert.equal(d, `${2020 + (i >> 1)}-${i % 2 ? '07' : '01'}-01`));
});
test('fixed sum boundaries', () => {
  assert.deepEqual([0, 1, 99999, 100000, 999999, 1000000].map(fixedSum), [0, 4000, 4000, 7000, 7000, 10000]);
});
test('nothing is added on or before the due date', () => {
  for (const d of ['2026-09-01', '2026-10-01']) assert.equal(claim(inv(), d).extra, 0);
  assert.equal(claim(inv(), '2026-10-02').daysLate, 1);
});
test('part payments reduce interest from the day they land', () => {
  const c = claim(inv({ payments: [{ date: '2026-10-11', amount: 200000 }] }), '2026-10-31');
  assert.equal(c.interest, Math.round((500000 * 10 + 300000 * 20) * 11.75 / 36500));
  assert.equal(c.outstanding, 300000);
});
test('payment before the due date lowers the band; future payments are ignored', () => {
  assert.equal(claim(inv({ payments: [{ date: '2026-09-20', amount: 450000 }] }), '2026-10-31').compensation, 4000);
  assert.equal(claim(inv({ payments: [{ date: '2026-12-01', amount: 500000 }] }), '2026-10-31').outstanding, 500000);
});
test('paid late: clock stops at settlement; paid on time: nothing', () => {
  const late = claim(inv({ payments: [{ date: '2026-10-31', amount: 500000 }] }), '2026-12-22');
  assert.deepEqual([late.interest, late.outstanding, late.daysLate, late.daily, late.extra], [4829, 0, 30, 0, 11829]);
  assert.equal(claim(inv({ payments: [{ date: '2026-10-01', amount: 500000 }] }), '2026-12-22').extra, 0);
});
test('consumers get no statutory charges; contract rate replaces the statutory package', () => {
  assert.equal(claim(inv({ type: 'consumer' }), '2026-12-22').extra, 0);
  const c = claim(inv({ contractRate: 4 }), '2026-10-31');
  assert.deepEqual([c.rate, c.compensation, c.interest], [4, 0, 1644]);
});
test('unknown rate is flagged, never guessed', () => {
  const c = claim(inv({ due: '2018-01-01' }), '2026-01-01');
  assert.equal(c.rateMissing, true); assert.equal(c.extra, 0); assert.equal(c.oldDebt, true);
});
test('money and dates', () => {
  assert.deepEqual(['£1,234.5', '10', '0.07', '-5', 'x', '', '1.234'].map(parseMoney), [123450, 1000, 7, null, null, null, null]);
  assert.equal(addDays('2028-02-28', 1), '2028-02-29');
  assert.equal(daysBetween('2026-03-01', '2026-11-01'), 245);
  assert.equal(isDate('2026-02-30'), false);
});
test('stage suggestions', () => {
  const s = d => suggestedStage(claim(inv(), addDays('2026-10-01', d)));
  assert.deepEqual([-3, 6, 7, 14, 30].map(s), ['nudge', 'nudge', 'overdue', 'formal', 'formal']);
  assert.equal(suggestedStage(claim(inv(), '2026-12-01'), [{ stage: 'formal', date: '2026-11-01' }]), 'lba');
  assert.doesNotMatch(letter('lba', inv(), me, '2026-12-01').text, /reminders/);
});
test('letters carry the right figures and deadlines', () => {
  const f = letter('formal', inv(), me, '2026-10-31').text;
  assert.match(f, /£5,118\.29/); assert.match(f, /7 November 2026/); assert.match(f, /£1\.61 a day/);
  assert.match(letter('lba', inv(), me, '2026-10-31').text, /14 November 2026/);
  const sole = letter('lba', inv({ type: 'soletrader' }), me, '2026-10-31').text;
  assert.match(sole, /30 November 2026/); assert.match(sole, /Reply Form/);
  const contract = letter('formal', inv({ contractRate: 4 }), me, '2026-10-31').text;
  assert.doesNotMatch(contract, /1998|Fixed sum/);
});
test('letters that would make a false claim are refused', () => {
  assert.ok(blocked('formal', claim(inv({ type: 'consumer' }), '2026-12-01')));
  assert.throws(() => letter('lba', inv(), me, '2026-09-01'));
  assert.throws(() => letter('paidlate', inv(), me, '2026-12-01'));
  assert.doesNotMatch(letter('overdue', inv({ type: 'consumer' }), me, '2026-12-01').text, /1998/);
});
test('no letter contains undefined or null', () => {
  for (const s of ['nudge', 'overdue', 'formal', 'lba']) assert.doesNotMatch(letter(s, inv(), {}, '2026-12-01').text, /undefined|null|NaN/);
  assert.match(letter('paidlate', inv({ payments: [{ date: '2026-10-31', amount: 500000 }] }), me, '2026-12-01').text, /£118\.29/);
});
