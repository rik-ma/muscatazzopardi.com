// src/scripts/turnstile.ts — browser side of Cloudflare Turnstile, shared by
// the newsletter (Newsletter.astro) and the contact form (contact.astro).
//
// The script loads lazily, the first time someone engages a form, so readers
// who never use one never call Cloudflare's challenge. Widgets render
// `interaction-only`: invisible unless Cloudflare needs the visitor, in which
// case the container gets data-visible (style it to take space only then).
// Tokens are single-use: call reset() after every submit attempt.

// Site key: public by design (the secret lives only in Pages).
const SITEKEY = '0x4AAAAAAGLXQqo7UdcMk2RA';
const SRC = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';

type TurnstileApi = {
  render: (el: HTMLElement, opts: Record<string, unknown>) => string;
  reset: (widgetId: string) => void;
  getResponse: (widgetId: string) => string | undefined;
};
const tw = window as Window & { turnstile?: TurnstileApi };

let scriptLoading: Promise<void> | null = null;

function loadScript(): Promise<void> {
  if (tw.turnstile) return Promise.resolve();
  if (scriptLoading) return scriptLoading;
  scriptLoading = new Promise<void>((resolve, reject) => {
    const s = document.createElement('script');
    s.src = SRC;
    s.async = true;
    s.onload = () => resolve();
    s.onerror = () => {
      scriptLoading = null; // allow a retry on the next attempt
      s.remove();
      reject(new Error('turnstile-blocked'));
    };
    document.head.appendChild(s);
  });
  return scriptLoading;
}

export interface TurnstileHandle {
  /** Resolves with a fresh token, or rejects if the check is blocked or times out. */
  getToken: (timeoutMs?: number) => Promise<string>;
  /** Discard the used token and start a fresh check. */
  reset: () => void;
}

export function attachTurnstile(form: HTMLFormElement, container: HTMLElement, action: string): TurnstileHandle {
  let widgetId: string | undefined;
  let waiters: Array<(token: string) => void> = [];

  async function ensureWidget(): Promise<void> {
    await loadScript();
    if (widgetId !== undefined || !tw.turnstile) return;
    widgetId = tw.turnstile.render(container, {
      sitekey: SITEKEY,
      action,
      appearance: 'interaction-only',
      theme: document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark',
      callback: (token: string) => {
        waiters.splice(0).forEach((w) => w(token));
      },
      'before-interactive-callback': () => container.setAttribute('data-visible', ''),
      'after-interactive-callback': () => container.removeAttribute('data-visible'),
    });
  }

  // Warm up on first engagement so the check finishes while they type.
  for (const ev of ['focusin', 'pointerdown', 'touchstart']) {
    form.addEventListener(ev, () => { ensureWidget().catch(() => {}); }, { once: true, passive: true });
  }

  return {
    async getToken(timeoutMs = 15000) {
      await ensureWidget();
      const current = widgetId !== undefined ? tw.turnstile?.getResponse(widgetId) : undefined;
      if (current) return current;
      return new Promise<string>((resolve, reject) => {
        const done = (token: string) => {
          clearTimeout(timer);
          resolve(token);
        };
        const timer = setTimeout(() => {
          waiters = waiters.filter((w) => w !== done);
          reject(new Error('turnstile-timeout'));
        }, timeoutMs);
        waiters.push(done);
      });
    },
    reset() {
      if (widgetId !== undefined) tw.turnstile?.reset(widgetId);
    },
  };
}

export const TURNSTILE_BLOCKED_MESSAGE =
  'This form uses a quick Cloudflare check that didn’t load. If you block scripts from challenges.cloudflare.com, allow it and try again.';
