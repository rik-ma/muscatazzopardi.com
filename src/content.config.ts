import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const entrySchema = z.object({
  title: z.string(),
  description: z.string(),
  date: z.coerce.date(),
  /** Optional last-changed date: dateModified in the JSON-LD. Falls back to date. */
  updated: z.coerce.date().optional(),
  draft: z.boolean().default(false),
  /** The growth lever this piece is about (1 to 10, as numbered in src/data/levers.ts). Shown as its mark, linked to /growth-levers. */
  lever: z.number().int().min(1).max(10).optional(),
  /** For a piece that is not about one lever: all ten, the foundation, one of the four cross-cutters, or Switch's four-day week. See src/data/related.ts. */
  related: z.enum(['all', 'foundation', 'position-and-reputation', 'selling', 'delivery-capacity', 'retention', 'four-day-week']).optional(),
  /** The owner tool an essay links to under its byline, when the match in src/data/related.ts (`toolFor`) is not the right one. */
  tool: z.enum(['money-on-the-table', 'price-rise-and-discount', 'owner-dependence', 'client-concentration', 'quotes-gone-quiet']).optional(),
});

// Content lives in the top-level ./content folder so it's easy to edit
// directly. Essays and playbooks below are the LIVE source — edit the .md,
// tell Claude, and a rebuild+deploy ships the change. (Page prose in
// ./content/pages is edit-then-sync; see content/README.md.)
const writing = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './content/essays' }),
  schema: entrySchema,
});

const playbooks = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './content/playbooks' }),
  schema: entrySchema,
});

export const collections = { writing, playbooks };
