import { addDays, claim, isDate, longDate, money, parseMoney, today } from './calc.js';
import { STAGES, blocked, letter, suggestedStage } from './letters.js';
import { buy } from './buy.js';

const $ = id => document.getElementById(id);
const KEY = 'owedplus-v1';
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids.filter(k => k != null)); return n; };
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const notice = msg => { $('notice').textContent = msg; $('notice').hidden = !msg; };

let state = { me: { name: '', address: '', bank: '' }, invoices: [], licence: null };
let storageOk = true, current = null, stage = 'nudge';

// Accepts saved or restored data and keeps only well-formed invoices.
function clean(raw) {
  const str = (v, n = 500) => String(v ?? '').slice(0, n);
  const list = Array.isArray(raw?.invoices) ? raw.invoices : [];
  return {
    me: { name: str(raw?.me?.name), address: str(raw?.me?.address), bank: str(raw?.me?.bank) },
    licence: typeof raw?.licence === 'string' ? raw.licence : null,
    invoices: list.filter(i => i && Number.isInteger(i.amount) && i.amount > 0 && isDate(i.due)).map(i => ({
      id: str(i.id, 40) || uid(), client: str(i.client), contact: str(i.contact), email: str(i.email), address: str(i.address),
      number: str(i.number), work: str(i.work), amount: i.amount, due: i.due, sample: !!i.sample,
      type: ['company', 'soletrader', 'public', 'consumer'].includes(i.type) ? i.type : 'company',
      contractRate: typeof i.contractRate === 'number' && i.contractRate >= 0 ? i.contractRate : null,
      payments: (Array.isArray(i.payments) ? i.payments : []).filter(p => p && Number.isInteger(p.amount) && p.amount > 0 && isDate(p.date)).map(p => ({ amount: p.amount, date: p.date })),
      log: (Array.isArray(i.log) ? i.log : []).filter(l => l && isDate(l.date) && STAGES.some(s => s.id === l.stage)).map(l => ({ stage: l.stage, date: l.date })),
    })),
  };
}
function load() {
  try { const s = localStorage.getItem(KEY); if (s) state = clean(JSON.parse(s)); } catch { storageOk = false; }
}
function save() {
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { storageOk = false; }
  if (!storageOk) notice('This browser is not saving your data. Download a backup before you close the page.');
  draw();
}
const pro = () => !!state.licence;
const real = () => state.invoices.filter(i => !i.sample);

function draw() {
  const now = today();
  const rows = state.invoices.map(i => ({ i, c: claim(i, now) }));
  const sum = f => rows.reduce((t, r) => t + f(r.c), 0);
  $('stats').replaceChildren(...[
    ['Unpaid invoices', money(sum(c => c.outstanding))],
    ['Charges you can add', money(sum(c => c.extra))],
    ['Total to claim', money(sum(c => c.total))],
    ['Growing each day', money(Math.round(sum(c => c.daily)))],
  ].map(([k, v], n) => el('div', {}, k, el('b', {}, n === 2 ? el('mark', { textContent: v }) : v))));

  rows.sort((a, b) => (!!a.c.settledOn - !!b.c.settledOn) || b.c.daysLate - a.c.daysLate);
  $('list').replaceChildren(...rows.map(({ i, c }) => {
    const next = STAGES.find(s => s.id === suggestedStage(c, i.log));
    const last = i.log.at(-1);
    const status = c.settledOn ? (c.daysLate ? `Paid ${c.daysLate} days late` : 'Paid on time')
      : c.daysLate ? `${c.daysLate} ${c.daysLate === 1 ? 'day' : 'days'} late` : `Due ${longDate(i.due)}`;
    const why = c.rateMissing && c.daysLate ? 'Bank Rate not held for this date' : !c.eligible ? 'Consumer: no charges'
      : c.extra ? `${money(c.interest)} interest${c.compensation ? ` + ${money(c.compensation)} fixed` : ''}` : 'No charges';
    return el('div', { className: 'inv' },
      el('div', {}, el('strong', { textContent: i.client }), el('div', { className: 'small', textContent: `Invoice ${i.number}${i.sample ? ' (example)' : ''}. ${last ? `${STAGES.find(s => s.id === last.stage).name} sent ${longDate(last.date)}` : 'Nothing sent yet'}` })),
      el('div', {}, el('strong', { textContent: status }), el('div', { className: 'small', textContent: c.oldDebt && !c.settledOn ? 'Over 5 years old: check time limits' : next ? `Next: ${next.name.toLowerCase()}` : 'Nothing to do' })),
      el('div', { className: 'n' }, el('strong', { textContent: money(c.total) }), el('div', { className: 'small', textContent: why })),
      el('div', { className: 'row' },
        el('button', { textContent: 'Write letter', disabled: !next, onclick: () => openLetter(i, next.id) }),
        el('button', { className: 'ghost', textContent: 'Payments', onclick: () => openPay(i) }),
        el('button', { className: 'ghost', textContent: 'Edit', ariaLabel: `Edit invoice ${i.number}`, onclick: () => openInvoice(i) })));
  }));
  if (!rows.length) $('list').append(el('div', { className: 'soft', style: 'padding:28px' }, el('h2', { textContent: 'Add your first overdue invoice' }), el('p', { textContent: 'You will see what you can claim and which letter to send. It takes about a minute.' }),
    el('div', { className: 'row' }, el('button', { textContent: 'Add invoice', onclick: () => openInvoice() }), el('button', { className: 'ghost', textContent: 'Try an example', onclick: example }))));
  $('pro').textContent = pro() ? 'Pro is active' : 'Pro licence';
}
function example() {
  state.invoices.push({ id: uid(), client: 'Northgate Studio Ltd', contact: 'Accounts team', email: '', address: '', number: '1042', work: 'Brand design', amount: 240000, due: addDays(today(), -45), type: 'company', contractRate: null, payments: [], log: [], sample: true });
  save();
}

// Invoices
function openInvoice(i) {
  if (!i && !pro() && real().length >= 1) return openPro('The free version tracks one invoice. Pro is unlimited. £29, once.');
  current = i || null;
  $('f-inv').reset(); $('inv-err').textContent = '';
  $('inv-h').textContent = i ? `Invoice ${i.number}` : 'Add an invoice';
  $('del').hidden = !i;
  let calc = {};
  if (!i) try { calc = JSON.parse(localStorage.getItem('owedplus-calc')) || {}; } catch {}
  for (const k of ['client', 'contact', 'email', 'number', 'work', 'address']) $('i-' + k).value = i?.[k] || '';
  $('i-type').value = i?.type || 'company';
  $('i-amount').value = i ? (i.amount / 100).toFixed(2) : calc.amount || '';
  $('i-due').value = i?.due || (isDate(calc.due) ? calc.due : '');
  $('i-rate').value = i?.contractRate ?? '';
  $('d-inv').showModal();
}
$('f-inv').onsubmit = e => {
  e.preventDefault();
  const amount = parseMoney($('i-amount').value), rate = $('i-rate').value.replace('%', '').trim();
  const fail = m => { $('inv-err').textContent = m; };
  if (!amount) return fail('Enter the total as a number, such as 1,250.00.');
  if (!isDate($('i-due').value)) return fail('Enter the date payment was due.');
  if (rate && (!/^\d{1,2}(\.\d{1,2})?$/.test(rate))) return fail('Enter the contract rate as a number, such as 5. Leave it blank if there is none.');
  const data = { amount, due: $('i-due').value, type: $('i-type').value, contractRate: rate ? +rate : null, sample: false };
  for (const k of ['client', 'contact', 'email', 'number', 'work', 'address']) data[k] = $('i-' + k).value.trim();
  if (!data.client || !data.number) return fail('Enter the client and the invoice number.');
  if (current) Object.assign(current, data, { sample: current.sample });
  else { state.invoices = real(); state.invoices.push({ id: uid(), payments: [], log: [], ...data }); }
  $('d-inv').close(); save();
};
let armed;
$('del').onclick = () => {
  if (armed !== current.id) { armed = current.id; $('del').textContent = 'Delete for good?'; return; }
  state.invoices = state.invoices.filter(x => x !== current); $('d-inv').close(); save();
};
$('d-inv').onclose = () => { armed = null; $('del').textContent = 'Delete'; };

// Payments
function openPay(i) {
  current = i; $('f-pay').reset(); $('pay-err').textContent = '';
  $('pay-h').textContent = `Payments for invoice ${i.number}`;
  const left = i.amount - i.payments.reduce((t, p) => t + p.amount, 0);
  $('p-amount').value = left > 0 ? (left / 100).toFixed(2) : ''; $('p-date').value = today();
  $('pays').replaceChildren(...(i.payments.length ? i.payments.map(p => el('div', { className: 'row', style: 'padding:6px 0' }, `${money(p.amount)} on ${longDate(p.date)}`,
    el('button', { type: 'button', className: 'ghost', textContent: 'Remove', onclick: () => { i.payments = i.payments.filter(x => x !== p); save(); openPay(i); } }))) : [el('p', { textContent: 'Nothing received yet.' })]));
  if (!$('d-pay').open) $('d-pay').showModal();
}
$('f-pay').onsubmit = e => {
  e.preventDefault();
  const amount = parseMoney($('p-amount').value), date = $('p-date').value;
  const left = current.amount - current.payments.reduce((t, p) => t + p.amount, 0);
  if (!amount) return void ($('pay-err').textContent = 'Enter an amount, such as 500.00.');
  if (!isDate(date) || date > today()) return void ($('pay-err').textContent = 'Enter the date the money arrived. It cannot be in the future.');
  if (amount > left) return void ($('pay-err').textContent = `Only ${money(left)} is left to pay on this invoice.`);
  current.payments.push({ amount, date }); save(); openPay(current);
};

// Letters
function openLetter(i, s) {
  current = i;
  if (!state.me.name) { openMe(() => openLetter(i, s)); return; }
  stage = s; drawLetter(); if (!$('d-letter').open) $('d-letter').showModal();
}
function drawLetter() {
  const c = claim(current, today()), s = STAGES.find(x => x.id === stage), why = blocked(stage, c);
  $('let-h').textContent = s.name;
  $('stages').replaceChildren(...STAGES.map(x => el('button', { className: x.id === stage ? '' : 'ghost', ariaPressed: String(x.id === stage), textContent: x.name + (x.pro && !pro() ? ' (Pro)' : ''), onclick: () => { stage = x.id; drawLetter(); } })));
  const locked = s.pro && !pro();
  $('let-note').textContent = why || (stage === suggestedStage(c, current.log) ? 'Suggested for this invoice today.' : `Usually sent: ${s.when.toLowerCase()}.`);
  $('editor').hidden = !!why || locked; $('gate').hidden = !!why || !locked; $('sendrow').hidden = !!why || locked;
  $('let-err').textContent = '';
  $('let-tip').textContent = stage !== 'lba' ? '' : current.type === 'soletrader'
    ? 'Before sending: attach the invoice, and the Information Sheet, Reply Form and Financial Statement from the Pre-Action Protocol for Debt Claims (justice.gov.uk). This applies in England and Wales. For a partnership, check which rules apply.'
    : 'Before sending: attach the invoice, and check the company name and registered office on Companies House. Only send this if you are ready to go to court.';
  if (!why && !locked) $('text').value = letter(stage, current, state.me, today()).text;
}
const flash = (b, t) => { const o = b.dataset.t || (b.dataset.t = b.textContent); b.textContent = t; setTimeout(() => { b.textContent = o; }, 1800); };
async function copy(text, b, err) {
  try { await navigator.clipboard.writeText(text); flash(b, 'Copied'); } catch { err.textContent = 'Copying is blocked here. Select the text and copy it yourself.'; }
}
$('copy').onclick = () => copy($('text').value, $('copy'), $('let-err'));
$('mail').onclick = () => {
  const { subject } = letter(stage, current, state.me, today());
  const text = $('text').value, at = text.indexOf('\nDear ');
  location.href = `mailto:${encodeURIComponent(current.email).replace('%40', '@')}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent((at < 0 ? text : text.slice(at + 1)).replace(/\n/g, '\r\n'))}`;
};
$('printb').onclick = () => { $('print').textContent = $('text').value; window.print(); };
$('sent').onclick = () => { current.log.push({ stage, date: today() }); save(); $('d-letter').close(); };

// Your details
let after;
function openMe(then) { after = then; for (const k of ['name', 'address', 'bank']) $('m-' + k).value = state.me[k]; $('d-me').showModal(); }
$('details').onclick = () => openMe();
$('f-me').onsubmit = e => { e.preventDefault(); for (const k of ['name', 'address', 'bank']) state.me[k] = $('m-' + k).value.trim(); const f = after; $('d-me').close(); save(); f?.(); };

// Pro
function openPro(why) {
  $('pro-why').textContent = why || 'Unlimited invoices, all five letters and spreadsheet export. £29, once.';
  $('pro-off').hidden = pro(); $('pro-on').hidden = !pro(); $('mykey').textContent = state.licence || ''; $('pro-err').textContent = '';
  if (!$('d-pro').open) $('d-pro').showModal();
}
$('pro').onclick = () => openPro();
$('copykey').onclick = () => copy(state.licence, $('copykey'), $('pro-err'));
for (const b of document.querySelectorAll('[data-buy]')) b.onclick = () => buy(b, b.closest('dialog').querySelector('.err'));
async function unlock(key) {
  try {
    const res = await fetch('/api/licence?key=' + encodeURIComponent(key));
    const data = await res.json().catch(() => ({}));
    if (!res.ok || !data.valid) return { status: res.status, error: data.error || 'Your licence could not be checked. Try again in a minute.' };
    state.licence = key; save(); return {};
  } catch { return { error: 'No connection. Your licence could not be checked.' }; }
}
$('f-key').onsubmit = async e => { e.preventDefault(); const r = await unlock($('key').value.trim()); if (r.error) $('pro-err').textContent = r.error; else openPro(); };

// Backup, restore, export
function download(name, text, type) {
  const a = el('a', { href: URL.createObjectURL(new Blob([text], { type })), download: name });
  a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
$('backup').onclick = () => download(`owedplus-backup-${today()}.json`, JSON.stringify({ ...state, licence: undefined }, null, 2), 'application/json');
$('restore').onclick = () => $('file').click();
$('file').onchange = async () => {
  const f = $('file').files[0]; $('file').value = ''; if (!f) return;
  try {
    const raw = JSON.parse(await f.text()); if (!Array.isArray(raw.invoices)) throw 0;
    const next = clean(raw), ids = new Set(next.invoices.map(i => i.id));
    // Merge, so a restore never throws away invoices added since the backup.
    state.invoices = [...real().filter(i => !ids.has(i.id)), ...next.invoices];
    if (next.me.name) state.me = next.me;
    save(); notice(`Restored ${next.invoices.length} ${next.invoices.length === 1 ? 'invoice' : 'invoices'}.`);
  } catch { notice('That file is not an OwedPlus backup. Nothing was changed.'); }
};
$('csv').onclick = () => {
  if (!pro()) return openPro('Spreadsheet export is part of Pro. £29, once.');
  const cell = v => { v = String(v); if (/^[=+\-@\t\r]/.test(v)) v = "'" + v; return `"${v.replace(/"/g, '""')}"`; };
  const p = n => (n / 100).toFixed(2);
  const lines = [['Client', 'Invoice', 'Invoice total', 'Due', 'Days late', 'Unpaid', 'Rate %', 'Interest', 'Fixed sum', 'Total to claim', 'Paid in full on'],
    ...state.invoices.map(i => { const c = claim(i, today()); return [i.client, i.number, p(i.amount), i.due, c.daysLate, p(c.outstanding), c.rate ?? '', p(c.interest), p(c.compensation), p(c.total), c.settledOn || '']; })];
  download(`owedplus-${today()}.csv`, '\ufeff' + lines.map(r => r.map(cell).join(',')).join('\r\n'), 'text/csv');
};

$('add').onclick = () => openInvoice();
for (const b of document.querySelectorAll('[data-close]')) b.onclick = () => b.closest('dialog').close();

load(); draw();
const fresh = new URLSearchParams(location.search).get('licence');
if (fresh) {
  notice('Checking your payment.');
  const r = await unlock(fresh);
  if (r.error) { notice(`${r.error} Your licence key is ${fresh}. Keep it, then enter it under Pro licence.`); }
  else { history.replaceState(null, '', location.pathname); notice('Thank you. Pro is active. Your licence key is under "Pro is active", so save a copy.'); }
} else if (pro()) {
  // Quietly drop refunded or unknown licences; keep Pro when offline or if the check fails.
  const r = await unlock(state.licence);
  if (r.status === 403 || r.status === 404 && r.error.startsWith('No purchase')) { state.licence = null; save(); notice(r.error); }
}
