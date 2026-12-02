import Head from 'next/head';
import { useEffect, useState } from 'react';

const EMPTY = { businessName: '', businessEmail: '', customerName: '', phone: '', email: '', job: '', amount: '', quoteSentAt: '' };

function fmtDate(iso) {
  return iso ? new Date(iso).toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) : '—';
}

export default function Dashboard() {
  const [quotes, setQuotes] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState('');

  async function load() {
    const res = await fetch('/api/quotes');
    const data = await res.json();
    setQuotes(data.quotes || []);
  }

  useEffect(() => {
    load();
  }, []);

  async function add(e) {
    e.preventDefault();
    setError('');
    const res = await fetch('/api/quotes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form),
    });
    const data = await res.json();
    if (!res.ok) return setError(data.error);
    setForm({ ...EMPTY, businessName: form.businessName, businessEmail: form.businessEmail });
    load();
  }

  async function setStatus(id, status) {
    await fetch(`/api/quotes/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status }),
    });
    load();
  }

  const won = quotes.filter((q) => q.status === 'won');
  const wonValue = won.reduce((sum, q) => sum + (q.amount || 0), 0);
  const open = quotes.filter((q) => q.status === 'open').length;

  const field = (name, placeholder, type = 'text') => (
    <input
      type={type}
      placeholder={placeholder}
      value={form[name]}
      onChange={(e) => setForm({ ...form, [name]: e.target.value })}
      className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-sm"
    />
  );

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <Head>
        <title>Dashboard · QuoteChaser</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>
      <main className="max-w-4xl mx-auto px-4 py-10">
        <h1 className="text-2xl font-bold mb-6">QuoteChaser</h1>

        <div className="grid grid-cols-3 gap-3 mb-8">
          <Stat label="Open quotes" value={open} />
          <Stat label="Jobs won" value={won.length} />
          <Stat label="Won value" value={`$${wonValue.toLocaleString()}`} />
        </div>

        <form onSubmit={add} className="rounded-xl border border-slate-800 p-5 mb-8 grid sm:grid-cols-2 gap-3">
          <h2 className="sm:col-span-2 font-semibold">Add a quote</h2>
          {field('businessName', "Business (e.g. Mike's Roofing)")}
          {field('businessEmail', 'Business email (customer replies go here)', 'email')}
          {field('customerName', 'Customer first name')}
          {field('email', 'Customer email', 'email')}
          {field('phone', 'Customer phone (optional, for texts later)')}
          {field('job', 'Job (e.g. roof repair)')}
          {field('amount', 'Quote amount ($)', 'number')}
          <label className="text-sm text-slate-400 sm:col-span-2">
            Date the quote was sent (blank = today)
            {field('quoteSentAt', '', 'date')}
          </label>
          {error && <p className="text-red-400 text-sm sm:col-span-2">{error}</p>}
          <button className="sm:col-span-2 rounded-lg bg-emerald-500 text-slate-950 font-semibold py-2 hover:bg-emerald-400">
            Start follow-ups
          </button>
        </form>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="text-left text-slate-400">
              <tr>
                <th className="py-2 pr-3">Customer</th>
                <th className="py-2 pr-3">Business</th>
                <th className="py-2 pr-3">Job</th>
                <th className="py-2 pr-3">Amount</th>
                <th className="py-2 pr-3">Sent</th>
                <th className="py-2 pr-3">Next</th>
                <th className="py-2 pr-3">Status</th>
                <th className="py-2"></th>
              </tr>
            </thead>
            <tbody>
              {quotes.map((q) => (
                <tr key={q.id} className="border-t border-slate-800">
                  <td className="py-2 pr-3">{q.customerName}</td>
                  <td className="py-2 pr-3">{q.businessName}</td>
                  <td className="py-2 pr-3">{q.job}</td>
                  <td className="py-2 pr-3">${(q.amount || 0).toLocaleString()}</td>
                  <td className="py-2 pr-3">{q.sent.filter((s) => s.ok).length}/3</td>
                  <td className="py-2 pr-3">{fmtDate(q.nextFollowUp)}</td>
                  <td className="py-2 pr-3 capitalize">{q.status}</td>
                  <td className="py-2 whitespace-nowrap">
                    {q.status === 'open' && (
                      <>
                        <button onClick={() => setStatus(q.id, 'won')} className="text-emerald-400 mr-3">
                          Won
                        </button>
                        <button onClick={() => setStatus(q.id, 'lost')} className="text-slate-400">
                          Lost
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
              {!quotes.length && (
                <tr>
                  <td colSpan={8} className="py-6 text-slate-500">
                    No quotes yet. Add your first one above.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </main>
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div className="rounded-xl border border-slate-800 p-4">
      <div className="text-xs text-slate-400">{label}</div>
      <div className="text-xl font-bold mt-1">{value}</div>
    </div>
  );
}
