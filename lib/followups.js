// The follow-up sequence. Days are counted from when the quote was sent.
export const STEPS = [
  {
    day: 2,
    text: (q) =>
      `Hi ${q.customerName}, it's ${q.businessName}. Just checking you got the quote for ${q.job}. Any questions? Happy to walk you through it. Reply STOP to opt out.`,
  },
  {
    day: 5,
    text: (q) =>
      `Hi ${q.customerName}, ${q.businessName} here. Our schedule is filling up. Want me to hold a spot for your ${q.job}?`,
  },
  {
    day: 10,
    text: (q) =>
      `Hi ${q.customerName}, last check-in from ${q.businessName} on your ${q.job} quote. If now's not the right time, no worries, just reply and let us know.`,
  },
];

// Email version of a step: no SMS opt-out line, signed by the business.
export function emailText(step, q) {
  return `${step.text(q).replace(' Reply STOP to opt out.', '')}\n\n${q.businessName}`;
}

const DAY = 24 * 60 * 60 * 1000;

export function nextStep(q) {
  if (q.status !== 'open') return null;
  const i = q.sent.filter((s) => s.ok).length;
  if (i >= STEPS.length) return null;
  let due = new Date(q.quoteSentAt).getTime() + STEPS[i].day * DAY;
  // Never text the same customer twice within a day, even if a quote was added late.
  const last = q.sent.filter((s) => s.ok).at(-1);
  if (last) due = Math.max(due, new Date(last.at).getTime() + DAY);
  return { index: i, step: STEPS[i], dueAt: new Date(due) };
}
