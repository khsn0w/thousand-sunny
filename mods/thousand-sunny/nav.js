// Sea navigation: ships sail round islands, never through them, and keep clear of each other.
// The water map (nav-data.js) is baked by tools/village-art/sea.py from the islands' real footprints.
//   plan(from, to, others) -> [[x, y], ...]: A* on the water map, straightened (line of sight), corners rounded.
//   free(p) -> p, or the closest open-water point: anchor spots are never inside an island.
// The Red Line cuts the sea in two. As in the story, a ship crosses it under water: coated in a bubble near
// Sabaody, it dives, sails down past Fishman Island and rises on the other side. Such a course has three
// marked points, [x, y, "dive"], [x, y, "under"], [x, y, "rise"]: the leg ending there is that phase.
// Distances are iso: a step in y counts double, as on screen the sea is seen at a slant.

import { NAV, GRID } from "./nav-data.js";

const { cell: CELL, cols: COLS, rows: ROWS } = NAV;
const N = COLS * ROWS;
const ROOM = new Uint8Array(N); // 0 = no-go, 1-9 = room around
for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) ROOM[r * COLS + c] = GRID[r].charCodeAt(c) - 48;

/** Where ships dive and rise on each side of the Red Line (map px): apart, so one never rises onto another diving. */
export const FISHMAN = { west: { dive: [452, 340], rise: [436, 376] }, east: { dive: [816, 336], rise: [852, 372] } };

const SHORE = 1.6;    // extra cost per step near land (room 1) fading to 0 in open sea: lanes stay off the coast
const SHIP_GAP = 34;  // iso distance two ships keep (keel to keel)
const PARKED = 12;    // cost multiplier for a cell next to a ship at anchor
const ROUND = 26;     // corner radius, px
const BERTH_ROOM = 3; // a berth needs this much room (~38 px of sea around), so it never plugs a channel

const idx = (c, r) => r * COLS + c;
const cellOf = (p) => [Math.max(0, Math.min(COLS - 1, Math.floor(p[0] / CELL))), Math.max(0, Math.min(ROWS - 1, Math.floor(p[1] / CELL)))];
const centre = (i) => [(i % COLS) * CELL + CELL / 2, Math.floor(i / COLS) * CELL + CELL / 2];
export const isoDist = (a, b) => Math.hypot(b[0] - a[0], (b[1] - a[1]) * 2);
const open = (i) => ROOM[i] > 0;

/** Connected stretches of sea (the Red Line makes two): REGION[i] for an open cell, 0 for no-go. */
const REGION = new Int32Array(N);
{
  let n = 0;
  for (let s0 = 0; s0 < N; s0++) {
    if (!ROOM[s0] || REGION[s0]) continue;
    REGION[s0] = ++n;
    const q = [s0];
    while (q.length) {
      const i = q.pop(), c = i % COLS, r = (i / COLS) | 0;
      for (const [dc, dr] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const cc = c + dc, rr = r + dr;
        if (cc < 0 || rr < 0 || cc >= COLS || rr >= ROWS) continue;
        const j = rr * COLS + cc;
        if (ROOM[j] && !REGION[j]) { REGION[j] = n; q.push(j); }
      }
    }
  }
}

/** The closest open-water cell to p (breadth-first), or p's own cell when it is open. */
function nearestOpen(p, ok = open) {
  const [c0, r0] = cellOf(p);
  const start = idx(c0, r0);
  if (ok(start)) return start;
  const seen = new Uint8Array(N);
  const q = [start];
  seen[start] = 1;
  for (let h = 0; h < q.length; h++) {
    const i = q[h], c = i % COLS, r = (i / COLS) | 0;
    for (const [dc, dr] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const cc = c + dc, rr = r + dr;
      if (cc < 0 || rr < 0 || cc >= COLS || rr >= ROWS) continue;
      const j = idx(cc, rr);
      if (seen[j]) continue;
      if (ok(j)) return j;
      seen[j] = 1;
      q.push(j);
    }
  }
  return start;
}

/** p itself when ships can be there, else the closest point of open water. */
export function free(p) {
  const [c, r] = cellOf(p);
  if (open(idx(c, r))) return p;
  return centre(nearestOpen(p));
}

/** A free point near `p` at least `gap` from every point of `taken` (anchor spots of the other ships). */
export function spaced(p, taken, gap = SHIP_GAP + 10) {
  const far = (i) => ROOM[i] >= BERTH_ROOM && taken.every((q) => isoDist(centre(i), q) >= gap);
  const [c, r] = cellOf(p);
  if (far(idx(c, r))) return p;
  return centre(nearestOpen(p, far));
}

// ------------------------------------------------------------------ A*

class Heap {
  constructor() { this.k = []; this.v = []; }
  get size() { return this.k.length; }
  push(key, val) {
    const k = this.k, v = this.v;
    let i = k.length;
    k.push(key); v.push(val);
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (k[p] <= key) break;
      k[i] = k[p]; v[i] = v[p]; i = p;
    }
    k[i] = key; v[i] = val;
  }
  pop() {
    const k = this.k, v = this.v, top = v[0];
    const lk = k.pop(), lv = v.pop();
    if (k.length) {
      let i = 0;
      for (;;) {
        let m = 2 * i + 1;
        if (m >= k.length) break;
        if (m + 1 < k.length && k[m + 1] < k[m]) m++;
        if (k[m] >= lk) break;
        k[i] = k[m]; v[i] = v[m]; i = m;
      }
      k[i] = lk; v[i] = lv;
    }
    return top;
  }
}

const STEPS = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]
  .map(([dc, dr]) => [dc, dr, Math.hypot(dc, dr * 2)]);

/** Extra cost per cell: other ships at anchor (soft obstacles) and the points the caller wants avoided. */
function penalties(avoid) {
  const pen = new Float32Array(N);
  for (const { at, r, w } of avoid) {
    const [c0, r0] = cellOf(at);
    const rc = Math.ceil(r / CELL), rr = Math.ceil(r / CELL / 2);
    for (let dr = -rr; dr <= rr; dr++) for (let dc = -rc; dc <= rc; dc++) {
      const c = c0 + dc, row = r0 + dr;
      if (c < 0 || row < 0 || c >= COLS || row >= ROWS) continue;
      if (Math.hypot(dc, dr * 2) * CELL <= r) pen[idx(c, row)] += w;
    }
  }
  return pen;
}

function astar(s, g, pen) {
  const cost = new Float64Array(N).fill(Infinity); // float64: a float32 store rounds up and re-queues forever
  const prev = new Int32Array(N).fill(-1);
  const gc = g % COLS, gr = (g / COLS) | 0;
  const h = (i) => Math.hypot((i % COLS) - gc, (((i / COLS) | 0) - gr) * 2);
  const heap = new Heap();
  cost[s] = 0;
  heap.push(h(s), s);
  while (heap.size) {
    const i = heap.pop();
    if (i === g) break;
    const c = i % COLS, r = (i / COLS) | 0;
    for (const [dc, dr, len] of STEPS) {
      const cc = c + dc, rr = r + dr;
      if (cc < 0 || rr < 0 || cc >= COLS || rr >= ROWS) continue;
      const j = idx(cc, rr);
      if (!open(j) && j !== g) continue;
      if (dc && dr && (!open(idx(cc, r)) || !open(idx(c, rr)))) continue; // no corner cutting
      const step = len * (1 + SHORE * (9 - ROOM[j]) / 8 + pen[j]);
      const nc = cost[i] + step;
      if (nc < cost[j]) { cost[j] = nc; prev[j] = i; heap.push(nc + h(j), j); }
    }
  }
  if (prev[g] < 0 && g !== s) return null;
  const out = [];
  for (let i = g; i >= 0; i = prev[i]) { out.push(i); if (i === s) break; }
  return out.reverse();
}

// ------------------------------------------------------------------ shaping the path

/** True when the straight line a-b stays on open water and clear of the zones to avoid (sampled every half cell). */
function sight(a, b, pen) {
  const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / (CELL / 2));
  for (let k = 1; k < n; k++) {
    const p = [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n];
    const [c, r] = cellOf(p);
    const i = idx(c, r);
    if (!open(i) || pen[i] > 0) return false;
  }
  return true;
}

/** Keep only the turning points: from each point, jump to the farthest one still in sight. */
function straighten(pts, pen) {
  const out = [pts[0]];
  let i = 0;
  while (i < pts.length - 1) {
    let j = pts.length - 1;
    while (j > i + 1 && !sight(pts[i], pts[j], pen)) j--;
    out.push(pts[j]);
    i = j;
  }
  return out;
}

/** Round each corner with a short curve (quadratic, 4 points), so ships turn instead of pivoting. */
function roundCorners(pts) {
  if (pts.length < 3) return pts;
  const out = [pts[0]];
  for (let i = 1; i < pts.length - 1; i++) {
    const [a, b, c] = [pts[i - 1], pts[i], pts[i + 1]];
    const la = Math.hypot(b[0] - a[0], b[1] - a[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]);
    const r = Math.min(ROUND, la / 2, lc / 2);
    if (r < 4) { out.push(b); continue; }
    const p0 = [b[0] + ((a[0] - b[0]) * r) / la, b[1] + ((a[1] - b[1]) * r) / la];
    const p2 = [b[0] + ((c[0] - b[0]) * r) / lc, b[1] + ((c[1] - b[1]) * r) / lc];
    for (const t of [0, 1 / 3, 2 / 3, 1]) {
      const u = 1 - t;
      out.push([u * u * p0[0] + 2 * u * t * b[0] + t * t * p2[0], u * u * p0[1] + 2 * u * t * b[1] + t * t * p2[1]]);
    }
  }
  out.push(pts[pts.length - 1]);
  return out.filter((p, k) => k === 0 || Math.hypot(p[0] - out[k - 1][0], p[1] - out[k - 1][1]) > 1);
}

/**
 * The course from `from` to `to`: around islands, off the coasts, and wide of `avoid` ({ at, r, w }: ships at
 * anchor, or where a crossing was found). Falls back to the straight line when no course exists.
 */
export function plan(from, to, avoid = []) {
  const pen = penalties(avoid);
  const s = nearestOpen(from), g = nearestOpen(to);
  if (REGION[s] !== REGION[g]) return underRedLine(from, to, pen);
  return sail(from, to, s, g, pen);
}

/** Across the Red Line: sail to the dive point on this side, dive, pass Fishman Island, rise, sail on. */
function underRedLine(from, to, pen) {
  const { west, east } = FISHMAN;
  const sideOf = (p) => REGION[nearestOpen(p)];
  const [here, there_] = sideOf(from) === sideOf(west.dive) ? [west, east] : [east, west];
  const a = here.dive, b = there_.rise;
  const there = sail(from, a, nearestOpen(from), nearestOpen(a), pen);
  const on = sail(b, to, nearestOpen(b), nearestOpen(to), pen);
  return [...there, [a[0], a[1], "dive"], [b[0], b[1], "under"], [b[0], b[1], "rise"], ...on.slice(1)];
}

/** A course within one stretch of sea, from cell s to cell g. */
function sail(from, to, s, g, pen) {
  const cells = astar(s, g, pen);
  if (!cells) return [from, to];
  const pts = [from, ...cells.slice(1, -1).map(centre), to];
  return roundCorners(straighten(pts, pen));
}

export { SHIP_GAP, PARKED };
