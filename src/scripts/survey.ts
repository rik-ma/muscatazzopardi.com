// src/scripts/survey.ts: browser side of the MJBizCon survey (src/pages/mjbizcon.astro).
//
// Sends { q1, q2, q3, email?, token } to /api/survey (Turnstile action `survey`). Convention Wi-Fi is bad, so when
// there is no network the answers wait in localStorage and go out on the `online` event and on the next page load,
// each with a fresh Turnstile token (a token is single-use and expires). After a send, "Next person" resets the form
// so the phone can change hands. On success the page pushes survey_submit { survey } to dataLayer, with no answers
// (GTM gates it on consent like the other events).
import { attachTurnstile, TURNSTILE_BLOCKED_MESSAGE } from './turnstile';

const SURVEY = 'mjbizcon-2026';
const QUEUE_KEY = SURVEY + '-queue';
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

interface Answers { q1: string; q2: string; q3: string; email: string | null }

const THANKS = 'Thank you. I’ll publish everyone’s answers after the show.';
const SAVED = 'Saved on this phone. It’ll send when you’re back online.';
const FAILED = 'That didn’t go through. Try again in a moment.';

const form = document.getElementById('surveyForm') as HTMLFormElement | null;
const status = document.getElementById('surveyStatus');
const btn = document.getElementById('surveySubmit') as HTMLButtonElement | null;
const container = document.getElementById('surveyTurnstile');
const done = document.getElementById('surveyDone');
const doneMsg = document.getElementById('surveyDoneMsg');
const ai = document.getElementById('surveyAi');
const next = document.getElementById('surveyNext');

if (form && status && btn && container && done && doneMsg && ai && next) {
  const check = attachTurnstile(form, container, 'survey');

  const readQueue = (): Answers[] => {
    try {
      const v = JSON.parse(localStorage.getItem(QUEUE_KEY) || '[]');
      return Array.isArray(v) ? v : [];
    } catch {
      return [];
    }
  };
  const writeQueue = (q: Answers[]) => {
    try {
      if (q.length) localStorage.setItem(QUEUE_KEY, JSON.stringify(q));
      else localStorage.removeItem(QUEUE_KEY);
    } catch {
      /* private mode: the answers just are not kept */
    }
  };

  const fail = (msg: string) => {
    status.textContent = msg;
    status.setAttribute('data-state', 'error');
  };

  const track = () => {
    (window.dataLayer = window.dataLayer || []).push({ event: 'survey_submit', survey: SURVEY });
  };

  // Show the closing panel in place of the form. `saved` swaps the thank-you for the offline note.
  const showDone = (saved: boolean) => {
    form.hidden = true;
    done.hidden = false;
    doneMsg.textContent = saved ? SAVED : THANKS;
    ai.hidden = saved;
    window.scrollTo(0, 0);
  };

  // One POST. 'ok' = stored, 'drop' = the server will never take it (400, 409), 'later' = no network or a server problem.
  async function post(a: Answers): Promise<'ok' | 'drop' | 'later' | 'blocked'> {
    let token: string;
    try {
      token = await check.getToken();
    } catch {
      return 'blocked';
    }
    try {
      const res = await fetch('/api/survey', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...a, token }),
      });
      if (res.ok || res.status === 409) return 'ok';
      if (res.status === 400) return 'drop';
      return 'later';
    } catch {
      return 'later';
    } finally {
      check.reset();
    }
  }

  let flushing = false;
  async function flush() {
    if (flushing || !readQueue().length) return;
    flushing = true;
    try {
      for (;;) {
        const q = readQueue();
        if (!q.length) break;
        const r = await post(q[0]);
        if (r === 'later' || r === 'blocked') break;
        writeQueue(readQueue().slice(1));
        if (r === 'ok') {
          track();
          if (!done.hidden && doneMsg.textContent === SAVED) {
            doneMsg.textContent = THANKS;
            ai.hidden = false;
          }
        }
      }
    } finally {
      flushing = false;
    }
  }

  const choice = (name: string) => (form.querySelector(`input[name="${name}"]:checked`) as HTMLInputElement | null)?.value ?? '';

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    status.textContent = '';
    status.removeAttribute('data-state');

    const q1 = choice('q1');
    const q2 = choice('q2');
    const q3 = choice('q3');
    const email = (document.getElementById('sv-email') as HTMLInputElement).value.trim();

    let first: HTMLElement | null = null;
    for (const [id, v] of [['q1', q1], ['q2', q2], ['q3', q3]]) {
      const fs = document.getElementById('fs-' + id) as HTMLElement;
      if (v) fs.removeAttribute('data-missing');
      else {
        fs.setAttribute('data-missing', '');
        first = first || fs;
      }
    }
    if (first) {
      fail('One of the questions has no answer yet.');
      first.scrollIntoView({ block: 'center' });
      return;
    }
    if (email && (email.length > 254 || !EMAIL_RE.test(email))) {
      fail('Check the email address, then send it again.');
      document.getElementById('sv-email')?.focus();
      return;
    }

    const answers: Answers = { q1, q2, q3, email: email || null };
    btn.disabled = true;
    status.textContent = 'Sending…';

    const r = await post(answers);
    btn.disabled = false;

    if (r === 'ok') {
      track();
      showDone(false);
    } else if (!navigator.onLine || r === 'later') {
      // No network (or the server is out of reach): keep the answers and send them when the phone is back online.
      writeQueue([...readQueue(), answers]);
      showDone(true);
    } else if (r === 'blocked') {
      fail(TURNSTILE_BLOCKED_MESSAGE);
    } else {
      fail(FAILED);
    }
  });

  next.addEventListener('click', () => {
    form.reset();
    form.querySelectorAll('[data-missing]').forEach((f) => f.removeAttribute('data-missing'));
    status.textContent = '';
    status.removeAttribute('data-state');
    done.hidden = true;
    form.hidden = false;
    window.scrollTo(0, 0);
  });

  window.addEventListener('online', () => { flush(); });
  flush();
}
