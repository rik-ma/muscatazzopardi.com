// functions/api/benchmark.ts
//
// Cloudflare Pages Function: the opt-in benchmark for two owner tools (src/scripts/tools/benchmark.ts).
//
// POST /api/benchmark   JSON { tool, bands, revenue, token }
//   Turnstile (action 'benchmark') is verified first and fails closed (403). Then every field is checked against the
//   allow-lists below (400 otherwise); extra keys are refused. The row holds the tool, the rounded bands, the revenue
//   band and the country from request.cf. No raw figure, no money amount, no IP and no user agent is stored.
//   Answers { ok: true, n } where n is the tool's count including this row.
// GET /api/benchmark?tool=<slug>
//   { n } below MIN_N, { n, bands } from MIN_N on, where bands is { field: { band: count } }. Never rows.
//
// Storage: Cloudflare D1, binding tool_benchmarks (database tool-benchmarks, schema in migrations/0001_benchmarks.sql).
// Without the binding the function answers 501, as survey.ts does.

import { verifyTurnstile, type TurnstileEnv } from '../../lib/turnstile';

interface Env extends TurnstileEnv {
  tool_benchmarks?: D1Database;
}

/** The comparison shows from this many owners on. */
export const MIN_N = 50;

/** Each tool's fields in a fixed order, with the step each is rounded to (percent, 0 to 100). */
export const TOOLS: Record<string, Record<string, number>> = {
  'owner-dependence': { start: 10, close: 10, call: 10 },
  'quotes-gone-quiet': { unchased: 10, win: 5 },
};
export const REVENUE = ['lt5', '5-10', '10-25', '25-50', 'gt50', 'na'] as const;

function json(data: unknown, status: number, extra: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json', ...extra } });
}

const isPlain = (v: unknown): v is Record<string, unknown> => !!v && typeof v === 'object' && !Array.isArray(v);

export const onRequestPost: PagesFunction<Env> = async (context) => {
  const { request, env } = context;

  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return json({ error: 'Malformed request.' }, 400);
  }
  if (!isPlain(body)) return json({ error: 'Malformed request.' }, 400);

  // Gate: nothing below runs without a valid Turnstile token.
  const human = await verifyTurnstile(body.token, 'benchmark', request.headers.get('CF-Connecting-IP'), env);
  if (!human) return json({ error: 'verification_failed' }, 403);

  if (Object.keys(body).some((k) => !['tool', 'bands', 'revenue', 'token'].includes(k))) return json({ error: 'invalid_field' }, 400);
  const tool = body.tool;
  if (typeof tool !== 'string' || !Object.prototype.hasOwnProperty.call(TOOLS, tool)) return json({ error: 'invalid_tool' }, 400);
  if (typeof body.revenue !== 'string' || !(REVENUE as readonly string[]).includes(body.revenue)) return json({ error: 'invalid_revenue' }, 400);

  const spec = TOOLS[tool];
  const bands = body.bands;
  if (!isPlain(bands)) return json({ error: 'invalid_bands' }, 400);
  const keys = Object.keys(spec);
  if (Object.keys(bands).length !== keys.length) return json({ error: 'invalid_bands' }, 400);
  const clean: Record<string, number> = {};
  for (const k of keys) {
    const v = bands[k];
    if (typeof v !== 'number' || !Number.isInteger(v) || v < 0 || v > 100 || v % spec[k] !== 0) return json({ error: 'invalid_bands' }, 400);
    clean[k] = v;
  }

  if (!env.tool_benchmarks) return json({ error: 'not configured' }, 501);

  const country = (request as Request & { cf?: { country?: string } }).cf?.country;
  try {
    await env.tool_benchmarks
      .prepare('INSERT INTO results (tool, band_json, revenue_band, country, created) VALUES (?1, ?2, ?3, ?4, ?5)')
      .bind(tool, JSON.stringify(clean), body.revenue, typeof country === 'string' && /^[A-Z0-9]{2}$/.test(country) ? country : null, new Date().toISOString())
      .run();
    const row = await env.tool_benchmarks.prepare('SELECT COUNT(*) AS n FROM results WHERE tool = ?1').bind(tool).first<{ n: number }>();
    return json({ ok: true, n: row?.n ?? 1 }, 200, { 'Cache-Control': 'no-store' });
  } catch {
    return json({ error: 'Could not save your result. Try again in a moment.' }, 500);
  }
};

export const onRequestGet: PagesFunction<Env> = async (context) => {
  const { request, env } = context;
  const tool = new URL(request.url).searchParams.get('tool') ?? '';
  if (!Object.prototype.hasOwnProperty.call(TOOLS, tool)) return json({ error: 'invalid_tool' }, 400);
  if (!env.tool_benchmarks) return json({ error: 'not configured' }, 501);

  try {
    const { results } = await env.tool_benchmarks
      .prepare('SELECT band_json, COUNT(*) AS c FROM results WHERE tool = ?1 GROUP BY band_json')
      .bind(tool)
      .all<{ band_json: string; c: number }>();
    let n = 0;
    const bands: Record<string, Record<string, number>> = Object.fromEntries(Object.keys(TOOLS[tool]).map((k) => [k, {}]));
    for (const r of results) {
      n += r.c;
      let b: Record<string, unknown>;
      try { b = JSON.parse(r.band_json); } catch { continue; }
      for (const k of Object.keys(bands)) {
        const v = b[k];
        if (typeof v === 'number') bands[k][String(v)] = (bands[k][String(v)] ?? 0) + r.c;
      }
    }
    const head = { 'Cache-Control': 'no-store' };
    return n < MIN_N ? json({ n }, 200, head) : json({ n, bands }, 200, head);
  } catch {
    return json({ error: 'Could not read the benchmark.' }, 500);
  }
};

export const onRequest: PagesFunction = async () => {
  return new Response(JSON.stringify({ error: 'Method not allowed.' }), {
    status: 405,
    headers: { 'Content-Type': 'application/json', Allow: 'GET, POST' },
  });
};
