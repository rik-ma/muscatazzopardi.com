-- Opt-in tool benchmark (functions/api/benchmark.ts). One row per owner who chose to add a result.
-- band_json holds the rounded bands only, e.g. {"start":40,"close":20,"call":60}. No raw figure, no IP, no user agent.
CREATE TABLE IF NOT EXISTS results (
  id INTEGER PRIMARY KEY,
  tool TEXT,
  band_json TEXT,
  revenue_band TEXT,
  country TEXT,
  created TEXT
);
