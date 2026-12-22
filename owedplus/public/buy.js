export async function buy(button, errorEl) {
  errorEl.textContent = '';
  button.disabled = true;
  try {
    const res = await fetch('/api/checkout', { method: 'POST' });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || !data.url) throw new Error(data.error || 'Payments are not set up yet.');
    location.href = data.url;
  } catch (e) {
    errorEl.textContent = e instanceof TypeError ? 'The payment page could not be reached. You have not been charged.' : e.message;
  } finally { button.disabled = false; }
}
