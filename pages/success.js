import Head from 'next/head';

export default function Success() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-950 text-white px-4">
      <Head>
        <title>You're in · QuoteChaser</title>
      </Head>
      <div className="max-w-xl text-center">
        <h1 className="text-3xl font-bold mb-4">You're in.</h1>
        <p className="text-lg text-slate-300">
          Your 14-day trial has started. We'll text you today to get your first quotes set up.
        </p>
      </div>
    </div>
  );
}
