// functions/api/survey.ts
//
// Cloudflare Pages Function: POST /api/survey
// JSON body: { q1, q2, q3, email?, token }
//
// The MJBizCon 2026 supplier survey (page: src/pages/mjbizcon.astro). Every request carries a Cloudflare
// Turnstile token, checked with siteverify BEFORE anything is validated or stored (fail closed, 403). Action
// 'survey'. Then each answer must be one of the short codes below (400 otherwise), all three are required, and the
// email is optional (254 characters at most, simple shape check).
//
// Storage: Cloudflare KV, binding SURVEYS. Key = mjbizcon-2026:<ISO timestamp>:<8 random hex>, value = JSON
// { q1, q2, q3, email|null, ts, country }. The country comes from request.cf. No IP and no user agent are stored.
// Turnstile tokens are single-use; as a second guard a token that was already used for a write is refused (409).
// If the SURVEYS binding is missing, the function answers 501 (as subscribe.ts does).
//
// Export after the show: scripts/survey-export.mjs (CSV with emails, outside the repo, and a totals-only JSON).

import { verifyTurnstile, type TurnstileEnv } from '../../lib/turnstile';

interface Env extends TurnstileEnv {
  SURVEYS?: KVNamespace;
}

const SURVEY = 'mjbizcon-2026';

// The allowed codes, in the order the page shows them. Keep in step with src/pages/mjbizcon.astro and
// scripts/survey-export.mjs.
export const ANSWERS = {
  q1: ['existing', 'referrals', 'shows', 'outreach', 'marketing', 'other'],
  q2: ['once', 'twice', 'three', 'fourplus', 'noplan'],
  q3: ['described', 'wrong', 'notyet'],
} as const;

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

interface SurveyBody {
  q1?: unknown;
  q2?: unknown;
  q3?: unknown;
  email?: unknown;
  token?: unknown;
}

function json(data: unknown, status: number): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function oneOf(list: readonly string[], v: unknown): v is string {
  return typeof v === 'string' && list.includes(v);
}

async function sha256Hex(s: string): Promise<string> {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

function randomHex(bytes: number): string {
  return [...crypto.getRandomValues(new Uint8Array(bytes))].map((b) => b.toString(16).padStart(2, '0')).join('');
}

export const onRequestPost: PagesFunction<Env> = async (context) => {
  const { request, env } = context;

  let body: SurveyBody;
  try {
    body = (await request.json()) as SurveyBody;
  } catch {
    return json({ error: 'Malformed request.' }, 400);
  }
  if (!body || typeof body !== 'object') return json({ error: 'Malformed request.' }, 400);

  // Gate: nothing below runs without a valid Turnstile token.
  const human = await verifyTurnstile(body.token, 'survey', request.headers.get('CF-Connecting-IP'), env);
  if (!human) return json({ error: 'verification_failed' }, 403);

  if (!oneOf(ANSWERS.q1, body.q1) || !oneOf(ANSWERS.q2, body.q2) || !oneOf(ANSWERS.q3, body.q3)) {
    return json({ error: 'invalid_answer' }, 400);
  }

  let email: string | null = null;
  if (body.email !== undefined && body.email !== null && body.email !== '') {
    if (typeof body.email !== 'string') return json({ error: 'invalid_email' }, 400);
    const e = body.email.trim();
    if (e.length > 254 || !EMAIL_RE.test(e)) return json({ error: 'invalid_email' }, 400);
    email = e;
  }

  if (!env.SURVEYS) return json({ error: 'not configured' }, 501);

  try {
    // One write per token. KV's minimum expiry is 60 s; a Turnstile token lives 300 s.
    const used = `used:${await sha256Hex(body.token as string)}`;
    if (await env.SURVEYS.get(used)) return json({ error: 'duplicate' }, 409);
    await env.SURVEYS.put(used, '1', { expirationTtl: 900 });

    const ts = new Date().toISOString();
    const country = ((request as Request & { cf?: { country?: string } }).cf?.country) ?? null;
    await env.SURVEYS.put(
      `${SURVEY}:${ts}:${randomHex(4)}`,
      JSON.stringify({ q1: body.q1, q2: body.q2, q3: body.q3, email, ts, country })
    );
  } catch {
    return json({ error: 'Could not save your answers. Try again in a moment.' }, 500);
  }

  return json({ ok: true }, 200);
};

export const onRequest: PagesFunction = async () => {
  return new Response(JSON.stringify({ error: 'Method not allowed.' }), {
    status: 405,
    headers: { 'Content-Type': 'application/json', Allow: 'POST' },
  });
};
