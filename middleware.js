// Password-protects the dashboard and its API with HTTP Basic Auth.
// Set ADMIN_PASSWORD (any username works). The cron route has its own secret.
import { NextResponse } from 'next/server';

export const config = { matcher: ['/app', '/api/quotes/:path*'] };

export function middleware(req) {
  const pw = process.env.ADMIN_PASSWORD;
  if (!pw) return NextResponse.next(); // local dev with no password set
  const auth = req.headers.get('authorization') || '';
  const [, encoded] = auth.split(' ');
  const decoded = encoded ? atob(encoded) : '';
  if (decoded.split(':').slice(1).join(':') === pw) return NextResponse.next();
  return new NextResponse('Auth required', {
    status: 401,
    headers: { 'WWW-Authenticate': 'Basic realm="QuoteChaser"' },
  });
}
