// src/scripts/track.ts: the site's one delegated click listener, loaded from BaseLayout.
//
// cta_click: every Button that carries data-cta-location (set by the page) pushes
// { event: 'cta_click', cta_text, cta_location } to window.dataLayer. Pushes happen whether or not
// consent is granted: GTM's consent settings decide whether the GA4 tags fire, so the site does not gate them.
// The other events (generate_lead, sign_up, lever_select) are pushed where they happen.

// tool_use { tool, step } comes from the owner tools (src/scripts/tools/marks.ts): step 'start' at the first input,
// 'complete' once the inputs are in. Each is sent once for a page view.

declare global {
  interface Window { dataLayer: Record<string, unknown>[]; }
}

window.dataLayer = window.dataLayer || [];

document.addEventListener('click', (ev) => {
  const target = ev.target instanceof Element ? ev.target.closest<HTMLElement>('[data-cta-location]') : null;
  if (!target) return;
  window.dataLayer.push({
    event: 'cta_click',
    cta_text: (target.textContent ?? '').replace(/\s+/g, ' ').trim(),
    cta_location: target.dataset.ctaLocation ?? '',
  });
});

export {};
