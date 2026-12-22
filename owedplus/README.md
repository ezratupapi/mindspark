# OwedPlus

Works out the interest and fixed charge a UK business client owes on a late invoice, then writes the letter to claim it. Free calculator and one tracked invoice; Pro is £29 once.

Plain HTML and JavaScript in `public/`, two serverless functions in `api/`, no dependencies and no database. Invoices stay in the customer's browser. The licence key is the Stripe Checkout session ID.

## Go live

1. **Fill in your details.** UK sellers must show who they are. From this folder:
   `node setup.js --name "Your Legal Name" --address "Your business address" --email you@example.com --url https://yourdomain`
2. **Deploy on Vercel.** Import the repository and set **Root Directory** to `owedplus`.
3. **Add two environment variables** in Vercel, then redeploy:
   - `STRIPE_SECRET_KEY`: start with your `sk_test_...` key
   - `SITE_URL`: the same address as in step 1
4. **Test a purchase** with Stripe's test card 4242 4242 4242 4242. Pro should unlock. Refund it in Stripe, reload the app, and Pro should switch off.
5. **Switch to the live key**, redeploy, and turn on customer emails for successful payments in Stripe.

Before charging anyone: have a UK solicitor check the letters and terms, check the name OwedPlus is free to use (trade marks, domain, Companies House), and ask an accountant about VAT.

## Keep it correct

Every 1 January and 1 July, add the new Bank Rate to `REFERENCE_RATES` in `public/calc.js`, move `RATES_VALID_TO` on six months, and update the table in `public/late-payment-interest-rates.html`. The app refuses to calculate for dates it has no rate for. The Commercial Payments Bill going through Parliament may change these rules.

## Develop

`npm run dev` serves the site at http://localhost:3000. `npm test` runs the unit tests. `node test/e2e.mjs` runs the browser test against a fake Stripe and needs Playwright.

Known limit: Pro is checked in the browser, so a determined person could bypass it.
