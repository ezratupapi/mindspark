# QuoteChaser

Automatic quote follow-up for contractors. When a contractor sends a quote, QuoteChaser texts the customer on day 2, 5 and 10 until they reply, then stops once the job is won or lost.

**Read [COMMITMENT.md](COMMITMENT.md) first.** That's the plan until Mar 1, 2027. Pitch scripts are in [PITCH.md](PITCH.md).

## What's here

| Page | What it is |
|---|---|
| `/` | Landing page with the "Start 14-day free trial" button (Stripe, $149/month) |
| `/app` | Your dashboard: add quotes, see what's been sent, mark jobs won/lost. Password-protected. |
| `/api/cron` | Sends every follow-up that's due. Run it daily. |

Follow-up texts are in `lib/followups.js`. Edit them freely.

## Run it on your computer

```bash
npm install
cp .env.example .env.local   # fill in at least ADMIN_PASSWORD and CRON_SECRET
npm run dev                  # http://localhost:3000/app
```

Without Twilio/Resend keys it runs in **dry run** mode: follow-ups are printed in the terminal instead of being sent. To send due follow-ups by hand:

```bash
curl "http://localhost:3000/api/cron?secret=YOUR_CRON_SECRET"
```

## Put it online

Quotes are saved to a file (`data/db.json`), so host it somewhere with a **persistent disk**, like [Railway](https://railway.app) or [Render](https://render.com). Vercel won't keep the file.

1. Deploy the repo and set the variables from `.env.example`.
2. Attach a disk/volume and set `DATA_FILE` to a path on it, e.g. `/data/db.json`.
3. Use a free scheduler like [cron-job.org](https://cron-job.org) to open `https://your-app/api/cron?secret=YOUR_CRON_SECRET` once a day at about 10am local time.

Once you pass about 20 clients, move the storage to Postgres.

## Texting

SMS uses [Twilio](https://www.twilio.com). US business texting requires **A2P 10DLC registration**. Start it on day 1, because approval can take days to weeks. Until then, use the dashboard as your schedule and send the texts from your own phone.
