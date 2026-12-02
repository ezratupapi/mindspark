import Head from 'next/head';
import { useState } from 'react';

const STEPS = [
  ['1', 'Forward your quote', "Send us the customer, the job and the price. That's it."],
  ['2', 'We follow up', 'Friendly follow-ups go out on day 2, 5 and 10, from your business name.'],
  ['3', 'They reply to you', 'Replies land in your own inbox. When you win the job, the follow-ups stop.'],
];

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function startTrial() {
    setLoading(true);
    setError('');
    try {
      const res = await fetch('/api/checkout', { method: 'POST' });
      const data = await res.json();
      if (data.url) window.location.href = data.url;
      else throw new Error(data.error || 'Checkout failed');
    } catch (e) {
      setError(e.message);
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <Head>
        <title>QuoteChaser</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>
      <main className="max-w-2xl mx-auto px-4 py-16">
        <p className="text-emerald-400 font-semibold mb-3">For contractors</p>
        <h1 className="text-4xl sm:text-5xl font-bold leading-tight mb-5">
          Stop losing jobs you already quoted.
        </h1>
        <p className="text-lg text-slate-300 mb-8">
          You did the site visit. You wrote the estimate. Then the customer went quiet and you
          were too busy to chase them. QuoteChaser follows up for you on day 2, 5 and 10, until
          they answer.
        </p>

        <button
          onClick={startTrial}
          disabled={loading}
          className="w-full sm:w-auto px-6 py-3 rounded-xl bg-emerald-500 text-slate-950 font-semibold hover:bg-emerald-400 disabled:opacity-50 transition"
        >
          {loading ? 'Loading…' : 'Start 14-day free trial'}
        </button>
        <p className="text-sm text-slate-400 mt-3">$149/month after the trial. Cancel anytime.</p>
        {error && <p className="mt-4 text-red-400 text-sm">{error}</p>}

        <div className="grid sm:grid-cols-3 gap-4 mt-14">
          {STEPS.map(([n, title, body]) => (
            <div key={n} className="rounded-xl border border-slate-800 p-5">
              <div className="text-emerald-400 font-bold mb-2">{n}</div>
              <div className="font-semibold mb-1">{title}</div>
              <div className="text-sm text-slate-400">{body}</div>
            </div>
          ))}
        </div>

        <p className="mt-14 text-slate-300">
          <span className="font-semibold text-white">The math:</span> win back one $2,000 job and
          QuoteChaser has paid for itself for a year.
        </p>
      </main>
    </div>
  );
}
