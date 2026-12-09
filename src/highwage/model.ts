import type { HighWage, WageTier } from '../types';

/**
 * Next CEC cutoff under the high-wage occupation points (in effect 3 Nov 2026).
 *
 * The CEC stock — CEC candidates per CRS point — comes from
 * research/high-wage/stockflow.py: a daily simulation of CEC inflow, draws, expiry and
 * attrition, fitted to every CEC cutoff and IRCC's pool bands from June 2025 to the
 * change, then run past 3 November with each listed tier moved up by its bonus and the
 * listed share refitted to every post-change snapshot and CEC draw. The stock it exports
 * is the pool just after the latest of those, so this only finds where a draw lands.
 *
 * Job offers are deliberately absent. The Labour Market Integration factor pays the
 * higher of (work-length + high-wage bonus) and a job offer, never both. Everyone a CEC
 * draw reaches has 1+ year of Canadian experience, so at least 35 work-length points, and
 * an offer pays exactly 30 more than the same tier's bonus — so for them an offer in
 * their own tier never wins.
 *
 * Tiers are assumed independent of score, and no profiles arrive between the stock's
 * date and the draw.
 */

export const TIERS: readonly (WageTier | 'none')[] = ['2.0x', '1.5x', '1.3x', 'none'];

const MAX_SCORE = 800;

function sumFrom(n: Float64Array, from: number): number {
  let total = 0;
  for (let s = Math.max(0, from); s <= MAX_SCORE; s++) total += n[s]!;
  return total;
}

/** Lowest score at which candidates at or above it reach `size`. */
export function cutoffFor(n: Float64Array, size: number): number {
  // The tolerance absorbs float error from summing in a different order than the
  // counts were calibrated in; without it a draw could land one point low.
  const target = size * (1 - 1e-9);
  let running = 0;
  for (let s = MAX_SCORE; s >= 0; s--) {
    running += n[s]!;
    if (running >= target) return s;
  }
  return 0;
}

/** A per-point stock on the full 0–800 scale. */
export function place(values: number[], from: number, offset = 0): Float64Array {
  const n = new Float64Array(MAX_SCORE + 1);
  values.forEach((v, i) => {
    const s = from + i + offset;
    if (s >= 0 && s <= MAX_SCORE) n[s] = v;
  });
  return n;
}

export interface Recalibrated {
  after: number;
  /** Spread of `after` across every fit and preset mix not ruled out. */
  low: number;
  high: number;
  size: number;
  /** CEC candidates per CRS point on the stock's date (central fit, default mix). */
  now: Float64Array;
  invitedByTier: Record<WageTier | 'none', number>;
}

/** Where a CEC draw of `size` lands in the latest modelled stock, with the spread across surviving fits. */
export function projectNow(hw: HighWage, size: number): Recalibrated {
  const r = hw.stockflow.recalibration;
  const headline = `central|${r.defaultPreset}`;
  const now = place(r.stock[headline] ?? Object.values(r.stock)[0]!, r.from);
  const after = cutoffFor(now, size);
  const all = Object.values(r.stock).map((v) => cutoffFor(place(v, r.from), size));
  const byTier = Object.fromEntries(TIERS.map((t) => [t, place(r.byTier[t], r.from)])) as Record<WageTier | 'none', Float64Array>;
  const atCutoff = now[after]!;
  const tieShare = atCutoff > 0 ? Math.min(1, Math.max(0, (size - sumFrom(now, after + 1)) / atCutoff)) : 0;
  const invitedByTier = Object.fromEntries(
    TIERS.map((t) => [t, sumFrom(byTier[t], after + 1) + byTier[t][after]! * tieShare]),
  ) as Record<WageTier | 'none', number>;
  return { after, low: Math.min(after, ...all), high: Math.max(after, ...all), size, now, invitedByTier };
}
