import Head from 'next/head';
import { useState } from 'react';

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function startCheckout() {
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
    <div className="min-h-screen flex items-center justify-center bg-black text-white">
      <Head>
        <title>MindSpark</title>
      </Head>
      <div className="max-w-xl text-center p-6">
        <h1 className="text-4xl font-bold mb-4">MindSpark</h1>
        <p className="mb-6 text-lg">AI-powered study &amp; mindset booster for Gen Z.</p>
        <button
          onClick={startCheckout}
          disabled={loading}
          className="px-6 py-3 rounded-xl bg-purple-600 hover:bg-purple-700 disabled:opacity-50 transition"
        >
          {loading ? 'Loading…' : 'Get Started'}
        </button>
        {error && <p className="mt-4 text-red-400 text-sm">{error}</p>}
      </div>
    </div>
  );
}
