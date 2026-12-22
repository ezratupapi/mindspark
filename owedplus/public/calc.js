// UK statutory late payment maths. Money is integer pence, dates are 'YYYY-MM-DD'.
// Late Payment of Commercial Debts (Interest) Act 1998: simple interest at
// Bank Rate + 8%, using the Bank Rate in force on the 31 December or 30 June
// before interest starts. That rate then stays fixed for the life of the debt.

export const STATUTORY_MARGIN = 8;

// [first day of the half-year in which interest starts, Bank Rate on the reference date]
// ADD A ROW EVERY 1 JANUARY AND 1 JULY.
export const REFERENCE_RATES = [
  ['2020-01-01', 0.75], ['2020-07-01', 0.1],
  ['2021-01-01', 0.1], ['2021-07-01', 0.1],
  ['2022-01-01', 0.25], ['2022-07-01', 1.25],
  ['2023-01-01', 3.5], ['2023-07-01', 5],
  ['2024-01-01', 5.25], ['2024-07-01', 5.25],
  ['2025-01-01', 4.75], ['2025-07-01', 4.25],
  ['2026-01-01', 3.75], ['2026-07-01', 3.75],
  ['2027-01-01', 4],
];
export const RATES_VALID_TO = '2027-06-30';

const DAY = 86400000;
const toMs = d => {
  const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(d || '');
  if (!m) return NaN;
  const t = Date.UTC(+m[1], +m[2] - 1, +m[3]);
  return new Date(t).toISOString().slice(0, 10) === d ? t : NaN;
};
export const isDate = d => !Number.isNaN(toMs(d));
export const addDays = (d, n) => new Date(toMs(d) + n * DAY).toISOString().slice(0, 10);
export const daysBetween = (a, b) => Math.round((toMs(b) - toMs(a)) / DAY);
export const today = (now = new Date()) =>
  `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;

export function parseMoney(text) {
  const s = String(text ?? '').replace(/[£,\s]/g, '');
  if (!/^\d{1,9}(\.\d{1,2})?$/.test(s)) return null;
  const [pounds, pence = ''] = s.split('.');
  return +pounds * 100 + +pence.padEnd(2, '0');
}
export const money = p => (p < 0 ? '-£' : '£') + (Math.abs(p) / 100).toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
export const longDate = d => new Date(toMs(d)).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });

// Bank Rate that applies to a debt whose interest starts on `start`; null when not held.
export function referenceRate(start) {
  if (start < REFERENCE_RATES[0][0] || start > RATES_VALID_TO) return null;
  return REFERENCE_RATES.findLast(([from]) => from <= start)[1];
}

export function fixedSum(debt) {
  if (debt <= 0) return 0;
  if (debt < 100000) return 4000;
  return debt < 1000000 ? 7000 : 10000;
}

/**
 * @param invoice {amount, due, type, contractRate, payments:[{date, amount}]}
 *   type: company | soletrader | public | consumer
 *   contractRate: the contract's own late payment rate (% a year). It replaces
 *   the statutory rate and the fixed sum.
 */
export function claim(invoice, asOf) {
  const { amount, due, type = 'company', contractRate = null } = invoice;
  const payments = (invoice.payments || [])
    .filter(p => p.date <= asOf)
    .sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));
  const start = addDays(due, 1);
  const contractual = contractRate !== null;
  const eligible = contractual || type !== 'consumer';
  const base = contractual ? null : referenceRate(start);
  const rate = contractual ? contractRate : base === null ? null : base + STATUTORY_MARGIN;

  let balance = amount;
  let i = 0;
  while (i < payments.length && payments[i].date <= due) balance -= payments[i++].amount;
  const lateDebt = Math.max(0, balance);

  // Sum of balance x days, broken at each payment. A day counts on the balance it opened with.
  let from = due, balanceDays = 0, settledOn = balance <= 0 ? due : null;
  for (; i < payments.length; i++) {
    balanceDays += Math.max(0, balance) * daysBetween(from, payments[i].date);
    from = payments[i].date;
    balance -= payments[i].amount;
    if (balance <= 0 && !settledOn) settledOn = from;
  }
  if (asOf > from) balanceDays += Math.max(0, balance) * daysBetween(from, asOf);

  const daysLate = lateDebt > 0 ? Math.max(0, daysBetween(due, settledOn || asOf)) : 0;
  const outstanding = Math.max(0, balance);
  const usable = eligible && rate !== null && daysLate > 0;
  const interest = usable ? Math.round((balanceDays * rate) / 36500) : 0;
  const compensation = usable && !contractual ? fixedSum(lateDebt) : 0;
  return {
    outstanding, daysLate, rate, base, interest, compensation, eligible, contractual, settledOn, lateDebt,
    daily: usable && !settledOn ? (outstanding * rate) / 36500 : 0, // pence, unrounded
    extra: interest + compensation,
    total: outstanding + interest + compensation,
    rateMissing: eligible && rate === null,
    oldDebt: daysBetween(due, asOf) > 5 * 365,
  };
}
