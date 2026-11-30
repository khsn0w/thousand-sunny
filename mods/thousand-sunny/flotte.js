// The fleet: courses for many ships at once that never bring two of them too close (prioritised planning).
// Each new course is checked in time against the courses already given (and ships at anchor); on a crossing it
// is re-planned round that spot, then the ship waits a little before leaving, and when the trouble is that it
// would lie at anchor on another ship's way, it takes a berth off that way.
// Pure (no Herdr imports), so tools can test it with node.

import { plan, spaced, isoDist, hidden, SHIP_GAP, PARKED } from "./nav.js";

const CHECK_MS = 120;  // how finely two courses are compared
const REPLANS = 2;     // new courses tried round a crossing
const WAIT_MS = 600;   // then the ship tries leaving this much later...
const WAITS = 25;      // ...up to 15 s
const BERTH_KEEP = SHIP_GAP + 14; // a moved berth keeps this far from the other ships' ways

const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

/** Legs at `speed` px/s along `pts`, leaving at t0. */
export function legsOf(pts, t0, speed) {
  const legs = [];
  for (let i = 1; i < pts.length; i++) {
    const t1 = t0 + (dist(pts[i - 1], pts[i]) / speed) * 1000;
    legs.push({ a: pts[i - 1], b: pts[i], t0, t1 });
    t0 = t1;
  }
  return legs;
}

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
 * The first moment `legs` (then the ship at anchor at its end) comes closer than SHIP_GAP to another ship, unless
 * both are out of sight in the sea gate's tunnel
 * ({ x, y, legs }: x, y is where it lies when not sailing), as { p, anchored }, or null.
 */
export function crossing(legs, others) {
  if (!legs.length) return null;
  const end = legs[legs.length - 1].b;
  const t1 = Math.max(arrival(legs), ...others.map((o) => arrival(o.legs)));
  for (let t = legs[0].t0; t <= t1 + CHECK_MS; t += CHECK_MS) {
    const p = along(legs, end, t);
    const inTunnel = hidden(p);
    for (const o of others) {
      const q = along(o.legs, [o.x, o.y], t);
      if (isoDist(p, q) < SHIP_GAP && !(inTunnel && hidden(q))) return { p, anchored: t >= arrival(legs) };
    }
  }
  return null;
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
  const pts = [legs[0]?.a ?? from, ...legs.map((l) => l.b)];
  for (let k = 1; hit && k <= WAITS; k++) {
    const later = legsOf(pts, t + k * WAIT_MS, speed);
    hit = crossing(later, others);
    if (!hit) legs = later;
  }
  return { legs, hit };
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
