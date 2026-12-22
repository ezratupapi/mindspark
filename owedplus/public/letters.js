import { addDays, claim, longDate, money, STATUTORY_MARGIN } from './calc.js';

export const STAGES = [
  { id: 'nudge', name: 'Friendly nudge', when: 'Up to a week late', pro: false },
  { id: 'overdue', name: 'Overdue notice', when: 'One to two weeks late', pro: false },
  { id: 'formal', name: 'Formal claim', when: 'Two weeks late', pro: true },
  { id: 'lba', name: 'Letter before action', when: 'A month late, after an earlier demand', pro: true },
  { id: 'paidlate', name: 'Paid late claim', when: 'After they finally pay', pro: true },
];

// The final letter is only suggested once an earlier demand has been sent.
export function suggestedStage(c, log = []) {
  if (c.settledOn) return c.extra > 0 ? 'paidlate' : null;
  if (c.daysLate < 7) return 'nudge';
  if (c.daysLate < 14) return 'overdue';
  if (!c.eligible || c.rateMissing) return 'overdue';
  const warned = log.some(l => l.stage === 'overdue' || l.stage === 'formal' || l.stage === 'lba');
  return c.daysLate >= 30 && warned ? 'lba' : 'formal';
}

// Why a letter can't be produced for this invoice, or null if it can.
export function blocked(stage, c) {
  if (stage === 'paidlate') {
    if (!c.settledOn) return 'This letter is for invoices that have been paid in full, but late.';
    if (c.extra <= 0) return 'There are no late payment charges to claim on this invoice.';
    return null;
  }
  if (c.settledOn) return 'This invoice has been paid in full.';
  if (stage === 'nudge') return null;
  if (c.daysLate < 1) return 'This invoice is not overdue yet.';
  if (stage === 'overdue') return null;
  if (!c.eligible) return 'Statutory charges only apply between businesses. For a consumer client, use the first two letters.';
  if (c.rateMissing) return 'We do not hold the Bank Rate for this due date, so the interest cannot be worked out.';
  return null;
}

const pct = n => `${+n.toFixed(2)}%`;

export function letter(stage, invoice, me, asOf) {
  const c = claim(invoice, asOf);
  const why = blocked(stage, c);
  if (why) throw new Error(why);
  const ref = `invoice ${invoice.number}`;
  const pay = me.bank ? `Payment details:\n${me.bank}` : 'Please use the payment details on the invoice.';
  const basis = c.contractual
    ? `Interest at ${pct(c.rate)} a year under our contract`
    : `Statutory interest at ${pct(c.rate)} a year (Bank Rate of ${pct(c.base)} plus ${STATUTORY_MARGIN}%)`;
  const law = c.contractual ? 'our contract' : 'the Late Payment of Commercial Debts (Interest) Act 1998';
  const perDay = c.daily >= 0.5 ? ` Interest continues to build at ${money(Math.round(c.daily))} a day until you pay.` : '';
  const sums = [
    !c.settledOn && `Unpaid balance: ${money(c.outstanding)}`,
    `${basis}, ${c.daysLate} ${c.daysLate === 1 ? 'day' : 'days'} late: ${money(c.interest)}`,
    c.compensation && `Fixed sum for debt recovery: ${money(c.compensation)}`,
    `Total: ${money(c.settledOn ? c.extra : c.total)}`,
  ].filter(Boolean).join('\n');
  const paid = invoice.amount - c.outstanding;
  const history = `The invoice was for ${money(invoice.amount)} and payment was due by ${longDate(invoice.due)}.` +
    (paid > 0 && !c.settledOn ? ` You have paid ${money(paid)} so far.` : '');

  let subject, body;
  if (stage === 'nudge') {
    subject = `Invoice ${invoice.number}: ${money(c.outstanding)}`;
    body = c.daysLate > 0
      ? `I hope you are well. Payment of ${money(c.outstanding)} for ${ref} was due on ${longDate(invoice.due)}, and I can't see it in my account yet.\n\nCould you check it is in your next payment run and let me know the date? If it is already on its way, please ignore this.\n\n${pay}`
      : `I hope you are well. This is a quick note that ${money(c.outstanding)} for ${ref} is due on ${longDate(invoice.due)}.\n\nIf you need a purchase order number or anything else to process it, please tell me now and I will send it straight away.\n\n${pay}`;
  } else if (stage === 'overdue') {
    subject = `Overdue: invoice ${invoice.number}, ${money(c.outstanding)}`;
    const warn = c.eligible && !c.rateMissing
      ? `\n\nI would rather not add charges, but I am entitled to claim interest${c.contractual ? '' : ' and a fixed recovery sum'} under ${law}. If payment has not arrived by that date, I will add them.` : '';
    body = `${history} It is now ${c.daysLate} ${c.daysLate === 1 ? 'day' : 'days'} overdue and ${money(c.outstanding)} is still unpaid.\n\nPlease pay by ${longDate(addDays(asOf, 7))}. If there is a problem with the invoice, tell me what it is by the same date so we can sort it out.${warn}\n\n${pay}`;
  } else if (stage === 'formal') {
    subject = `Late payment claim: invoice ${invoice.number}, ${money(c.total)} now due`;
    body = `${history} It remains unpaid after ${c.daysLate} days.\n\nI am now claiming late payment charges under ${law}. The amount due today is:\n\n${sums}\n\nPlease pay the total by ${longDate(addDays(asOf, 7))}.${perDay}\n\nIf you dispute any part of this, please explain why in writing by that date and pay the part you accept.\n\n${pay}`;
  } else if (stage === 'lba') {
    const individual = invoice.type === 'soletrader';
    const window = individual ? 30 : 14;
    subject = `${individual ? 'Letter of claim' : 'Letter before action'}: invoice ${invoice.number}, ${money(c.total)}`;
    body = `${history} The invoice was for: ${invoice.work || 'the goods or services described in it'}. ${invoice.log?.length ? 'Despite my reminders, it' : 'It'} remains unpaid after ${c.daysLate} days.\n\nThe amount due today under ${law} is:\n\n${sums}\n\n${perDay.trim()}\n\nIf I do not receive full payment or a substantive reply by ${longDate(addDays(asOf, window))}, I intend to start court proceedings without further notice. I would then also claim court fees and any other costs the court allows.\n\nI would prefer to settle this without going to court. If you dispute the debt, please set out your reasons and send any documents you rely on by that date. I am willing to consider mediation or a reasonable payment plan.\n\nI enclose a copy of the invoice${individual ? ', the Information Sheet and Reply Form, and the Financial Statement form from the Pre-Action Protocol for Debt Claims. Please use the Reply Form to respond' : ''}.\n\n${pay}`;
  } else {
    subject = `Late payment charges: invoice ${invoice.number}, ${money(c.extra)}`;
    body = `Thank you for paying ${ref}. Payment was due by ${longDate(invoice.due)} and was completed on ${longDate(c.settledOn)}, ${c.daysLate} ${c.daysLate === 1 ? 'day' : 'days'} late.\n\nUnder ${law} I am claiming the charges for that delay:\n\n${sums}\n\nPlease pay this by ${longDate(addDays(asOf, 14))}.\n\n${pay}`;
  }
  const text = [
    me.name, me.address, '', longDate(asOf), '', invoice.client, invoice.address, '',
    subject, '', `Dear ${invoice.contact || invoice.client},`, '', body.replace(/\n{3,}/g, '\n\n'), '', 'Yours sincerely,', '', me.name || 'Your name',
  ].filter(x => x !== undefined && x !== null).join('\n').replace(/\n{3,}/g, '\n\n').trim();
  return { subject, text, claim: c };
}
