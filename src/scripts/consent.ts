// src/scripts/consent.ts — the cookie choice. One question, two equal answers, stored in this browser only.
// BaseLayout's head script has already set Consent Mode v2 to denied and replayed a stored "granted".
// Accept grants analytics_storage; No thanks keeps it denied. "Cookie settings" in the footer reopens the banner.

const KEY = 'rma-consent';

type Choice = 'granted' | 'denied';
const w = window as Window & { dataLayer?: unknown[] };

function gtag(..._args: unknown[]) {
  // GTM reads the arguments object itself, so push `arguments`, not an array.
  (w.dataLayer = w.dataLayer || []).push(arguments);
}

function stored(): Choice | null {
  try {
    const v = localStorage.getItem(KEY);
    return v === 'granted' || v === 'denied' ? v : null;
  } catch {
    return null;
  }
}

// Withdrawal: remove GA's cookies (_ga, _ga_*) on this host and on the root domain.
function clearGaCookies() {
  const host = location.hostname;
  const parts = host.split('.');
  const domains = new Set<string>(['', host, '.' + host]);
  if (parts.length > 2) domains.add('.' + parts.slice(-2).join('.'));
  else if (parts.length === 2) domains.add('.' + host);
  document.cookie.split(';').forEach((c) => {
    const name = c.split('=')[0].trim();
    if (name !== '_ga' && !name.startsWith('_ga_')) return;
    domains.forEach((d) => {
      document.cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/` + (d ? `; domain=${d}` : '');
    });
  });
}

function save(choice: Choice) {
  try { localStorage.setItem(KEY, choice); } catch { /* the choice lasts for this page view */ }
  gtag('consent', 'update', { analytics_storage: choice });
  if (choice === 'denied') clearGaCookies();
  // The GTM trigger "Consent granted (banner)" listens for this event name.
  if (choice === 'granted') (w.dataLayer = w.dataLayer || []).push({ event: 'consent_granted' });
}

const bar = document.getElementById('consent');
if (bar) {
  const accept = bar.querySelector<HTMLButtonElement>('[data-consent="granted"]');
  const decline = bar.querySelector<HTMLButtonElement>('[data-consent="denied"]');
  const open = () => { bar.hidden = false; };
  const close = () => { bar.hidden = true; };

  if (!stored()) open();

  const choose = (c: Choice) => () => {
    save(c);
    close();
    // hand focus back to the page when the bar was reopened from the footer
    const opener = document.querySelector<HTMLElement>('[data-cookie-settings]');
    if (opener && document.activeElement === document.body) opener.focus();
  };
  accept?.addEventListener('click', choose('granted'));
  decline?.addEventListener('click', choose('denied'));

  document.querySelectorAll<HTMLElement>('[data-cookie-settings]').forEach((el) =>
    el.addEventListener('click', () => {
      open();
      (stored() === 'granted' ? accept : decline)?.focus();
    }),
  );
}
