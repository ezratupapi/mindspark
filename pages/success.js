import Head from 'next/head';

export default function Success() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-black text-white">
      <Head>
        <title>You're in · MindSpark</title>
      </Head>
      <div className="max-w-xl text-center p-6">
        <h1 className="text-3xl font-bold mb-4">You're in.</h1>
        <p className="text-lg">Thanks for backing MindSpark. Check your email for next steps.</p>
      </div>
    </div>
  );
}
