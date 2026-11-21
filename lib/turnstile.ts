// lib/turnstile.ts — server-side Cloudflare Turnstile check, shared by the
// Pages Functions in functions/api/ (subscribe, contact). Lives outside
// functions/ so it never becomes a route.
//
// Canonical siteverify: success === true, the expected action, and a
// hostname in TURNSTILE_HOSTNAMES (wrangler.toml [vars], production only).
// The secret is the encrypted Pages secret TURNSTILE_SECRET. Any failure
// (missing config, network error, non-2xx, bad JSON, wrong action or
// hostname) returns false, so callers fail closed.

export interface TurnstileEnv {
  TURNSTILE_SECRET?: string;
  TURNSTILE_HOSTNAMES?: string;
}

export async function verifyTurnstile(
  token: unknown,
  expectedAction: string,
  ip: string | null,
  env: TurnstileEnv
): Promise<boolean> {
  const hostnames = new Set(
    (env.TURNSTILE_HOSTNAMES ?? '')
      .split(',')
      .map((h) => h.trim())
      .filter(Boolean)
  );
  if (typeof token !== 'string' || token.length === 0 || token.length > 2048) return false;
  if (!env.TURNSTILE_SECRET || hostnames.size === 0) return false;

  const params = new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: token });
  if (ip) params.set('remoteip', ip);

  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: params,
      signal: AbortSignal.timeout(10_000),
    });
    if (!r.ok) return false;
    const result = (await r.json()) as { success?: boolean; action?: string; hostname?: string };
    return (
      result.success === true &&
      result.action === expectedAction &&
      typeof result.hostname === 'string' &&
      hostnames.has(result.hostname)
    );
  } catch {
    return false;
  }
}
