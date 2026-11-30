// The fleet: courses for many ships at once that never bring two of them too close (prioritised planning).
// Each new course is checked in time against the courses already given (and ships at anchor); on a crossing it
// is re-planned round that spot, then the ship waits a little before leaving, and when the trouble is that it
// would lie at anchor on another ship's way, it takes a berth off that way.
// Pure (no Herdr imports), so tools can test it with node.

import { plan, spaced, isoDist, SHIP_GAP, PARKED } from "./nav.js";

const CHECK_MS = 120;  // how finely two courses are compared
const REPLANS = 2;     // new courses tried round a crossing
const WAIT_MS = 600;   // then the ship tries leaving this much later...
const WAITS = 25;      // ...up to 15 s
const BERTH_KEEP = SHIP_GAP + 14; // a moved berth keeps this far from the other ships' ways

export const DIVE_MS = 1800; // coating, sinking (and rising, popping the bubble) at the Red Line
const UNDER_MS = 5000;       // at least, down past Fishman Island and back up

const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

/** How long a leg takes: sailing at `speed` px/s, or a phase of the dive under the Red Line. */
function duration(a, b, speed) {
  if (b[2] === "dive" || b[2] === "rise") return DIVE_MS;
  const ms = (dist(a, b) / speed) * 1000;
  return b[2] === "under" ? Math.max(UNDER_MS, ms) : ms;
}

/** Legs along `pts`, leaving at t0; a leg's `kind` is "dive", "under" or "rise" for the crossing's phases. */
export function legsOf(pts, t0, speed) {
  const legs = [];
  for (let i = 1; i < pts.length; i++) {
    const t1 = t0 + duration(pts[i - 1], pts[i], speed);
    legs.push({ a: pts[i - 1], b: pts[i], t0, t1, kind: pts[i][2] ?? null });
    t0 = t1;
  }
  return heading(legs);
}

/** Each leg's heading (dx, dy); a dive or rise doesn't move, so it keeps the way the ship came in or goes out. */
function heading(legs) {
  const moving = (l) => Math.abs(l.b[0] - l.a[0]) + Math.abs(l.b[1] - l.a[1]) > 0.5;
  legs.forEach((l, i) => {
    const near = moving(l) ? l : l.kind === "rise" ? legs.slice(i + 1).find(moving) : legs.slice(0, i).reverse().find(moving);
    const ref = near ?? l;
    l.dx = ref.b[0] - ref.a[0];
    l.dy = ref.b[1] - ref.a[1];
  });
  return legs;
}

/** True when the ship is down under the Red Line at t (out of sight, nobody to bump into). */
export const below = (legs, t) => legs.some((l) => l.kind === "under" && t >= l.t0 && t < l.t1);

/** Where a ship is at t on its legs, or at `rest` when it has none. */
export function along(legs, rest, t) {
  if (!legs.length) return rest;
  if (t < legs[0].t0) return legs[0].a;
  for (const l of legs) {
    if (t < l.t1) {
      const k = (t - l.t0) / (l.t1 - l.t0);
      return [l.a[0] + (l.b[0] - l.a[0]) * k, l.a[1] + (l.b[1] - l.a[1]) * k];
    }
  }
  return legs[legs.length - 1].b;
}

const arrival = (legs) => legs[legs.length - 1]?.t1 ?? 0;

/**
 * The first moment `legs` (then the ship at anchor at its end) comes closer than SHIP_GAP to another ship (ships
 * under the Red Line don't count)
 * ({ x, y, legs }: x, y is where it lies when not sailing), as { p, anchored }, or null.
 */
export function crossing(legs, others, count = false) {
  if (!legs.length) return null;
  const end = legs[legs.length - 1].b;
  const t1 = Math.max(arrival(legs), ...others.map((o) => arrival(o.legs)));
  let first = null, n = 0;
  for (let t = legs[0].t0; t <= t1 + CHECK_MS; t += CHECK_MS) {
    if (below(legs, t)) continue;
    const p = along(legs, end, t);
    for (const o of others) {
      if (below(o.legs, t)) continue;
      if (isoDist(p, along(o.legs, [o.x, o.y], t)) < SHIP_GAP) {
        first ??= { p, anchored: t >= arrival(legs) };
        n++;
        if (!count) return first;
      }
    }
  }
  return first && { ...first, n };
}

/** Points along the other ships' courses (every ~16 px), to keep a moved berth off them. */
function ways(others) {
  const pts = [];
  for (const o of others) {
    pts.push([o.x, o.y]);
    for (const l of o.legs) {
      const n = Math.max(1, Math.ceil(dist(l.a, l.b) / 16));
      for (let k = 0; k <= n; k++) pts.push([l.a[0] + ((l.b[0] - l.a[0]) * k) / n, l.a[1] + ((l.b[1] - l.a[1]) * k) / n]);
    }
  }
  return pts;
}

/** The legs for `from` -> `goal`: re-planned round crossings, then leaving later; null when nothing clears. */
function tryGoal(from, goal, speed, t, others, avoid) {
  avoid = [...avoid];
  let legs = legsOf(plan(from, goal, avoid), t, speed);
  let hit = crossing(legs, others);
  for (let k = 0; hit && !hit.anchored && k < REPLANS; k++) {
    avoid.push({ at: hit.p, r: SHIP_GAP * 1.4, w: PARKED * 2 });
    legs = legsOf(plan(from, goal, avoid), t, speed);
    hit = crossing(legs, others);
  }
  if (!hit) return { legs, hit };
  // leave later; when no delay clears every crossing, take the one with the fewest moments too close
  const pts = [legs[0]?.a ?? from, ...legs.map((l) => l.b)]; // keeps the dive marks (b[2])
  let best = { legs, hit: crossing(legs, others, true) };
  for (let k = 1; k <= WAITS; k++) {
    const later = legsOf(pts, t + k * WAIT_MS, speed);
    const h = crossing(later, others, true);
    if (!h) return { legs: later, hit: null };
    if (h.n < best.hit.n) best = { legs: later, hit: h };
  }
  return best;
}

/**
 * A course for one ship among `others` ({ x, y, legs }, courses already given), towards `goal` or, when lying
 * there would block another ship's way, a berth nearby off every way. `berths`: where the others will lie.
 * Returns { legs, goal }.
 */
export function course(from, goal, speed, t, others, berths = []) {
  const avoid = [...others.map((o) => [o.x, o.y]), ...berths].map((at) => ({ at, r: SHIP_GAP * 1.4, w: PARKED }));
  const first = tryGoal(from, goal, speed, t, others, avoid);
  if (!first.hit) return { legs: first.legs, goal };
  const moved = spaced(goal, [...ways(others), ...berths], BERTH_KEEP);
  if (moved[0] === goal[0] && moved[1] === goal[1]) return { legs: first.legs, goal };
  const second = tryGoal(from, moved, speed, t, others, avoid);
  return second.hit ? { legs: first.legs, goal } : { legs: second.legs, goal: moved };
}
