// Fills in your details across the site. Run once, before launch:
// node setup.js --name "Your Legal Name" --address "Your business address" --email you@example.com --url https://yourdomain
import { readdir, readFile, writeFile } from 'node:fs/promises';
import { parseArgs } from 'node:util';

const o = { type: 'string' };
const { values: v } = parseArgs({ options: { name: o, address: o, email: o, url: o } });
if (!v.name || !v.address || !v.email || !/^https:\/\/[^/]+$/.test(v.url || '')) {
  console.error('Needs --name, --address, --email and --url (https, with no trailing slash).'); process.exit(1);
}
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const map = { OWNER_NAME: esc(v.name), OWNER_ADDRESS: esc(v.address), OWNER_EMAIL: esc(v.email), SITE_URL: v.url };
for (const f of await readdir('public')) {
  if (!/\.(html|txt|xml)$/.test(f)) continue;
  const before = await readFile(`public/${f}`, 'utf8');
  const after = before.replace(/\{\{(\w+)\}\}/g, (m, k) => map[k] ?? m);
  if (after !== before) { await writeFile(`public/${f}`, after); console.log('updated', f); }
}
