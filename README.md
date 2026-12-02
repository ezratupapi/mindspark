# QuoteChaser

Automatic quote follow-up for contractors. When a contractor sends a quote, QuoteChaser emails the customer on day 2, 5 and 10 (texts later) until they reply, then stops once the job is won or lost.

**Read [COMMITMENT.md](COMMITMENT.md) first.** That's the plan until Mar 1, 2027. Pitch scripts are in [PITCH.md](PITCH.md).

## What's here

| Page | What it is |
|---|---|
| `/` | Landing page with the "Start 14-day free trial" button (your payment link, $149/month) |
| `/app` | Your dashboard: add quotes, see what's been sent, mark jobs won/lost. Password-protected. |
| `/api/cron` | Sends every follow-up that's due. Run it daily. |

Follow-up messages are in `lib/followups.js`. Edit them freely.

## Run it on your computer

```bash
npm install
cp .env.example .env.local   # fill in at least ADMIN_PASSWORD and CRON_SECRET
npm run dev                  # http://localhost:3000/app
```

Without Resend/Twilio keys it runs in **dry run** mode: follow-ups are printed in the terminal instead of being sent. To send due follow-ups by hand:

```bash
curl "http://localhost:3000/api/cron?secret=YOUR_CRON_SECRET"
```

## Put it online

Quotes are saved to a file (`data/db.json`), so host it somewhere with a **persistent disk**, like [Railway](https://railway.app) or [Render](https://render.com). Vercel won't keep the file.

1. Deploy the repo and set the variables from `.env.example`.
2. Attach a disk/volume and set `DATA_FILE` to a path on it, e.g. `/data/db.json`.
3. Use a free scheduler like [cron-job.org](https://cron-job.org) to open `https://your-app/api/cron?secret=YOUR_CRON_SECRET` once a day at about 10am local time.

Once you pass about 20 clients, move the storage to Postgres.

## Running it from Panama

Twilio and Stripe need a US company for this, so the app works without them:

| Need | Now (works from Panama) | Later (with a US company) |
|---|---|---|
| **Follow-ups** | Email via [Resend](https://resend.com). Sender name is the contractor's business, and replies go to the contractor's own inbox. | Add SMS via Twilio. Quotes with a phone number switch to texts automatically. |
| **Payments** | Set `CHECKOUT_URL` to a $149/month + 14-day-trial link from [Polar](https://polar.sh), [Lemon Squeezy](https://lemonsqueezy.com) or PayPal. | Set `STRIPE_SECRET_KEY` instead. |

For email you need your own domain (about $10/year), verified in Resend, so emails land in inboxes instead of spam.

**The US company:** services like [Stripe Atlas](https://stripe.com/atlas) or [doola](https://www.doola.com) form a US LLC for non-US founders. That gets you an EIN, which unlocks Stripe and US business texting. Check current prices and talk to an accountant about Panama taxes before you pay. If you're under 18, a parent will need to do this with you.
