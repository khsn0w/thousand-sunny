// Life at sea, independent of the agents, drawn only while the « Animations » toggle is on: a merchant ship
// sailing the lane by day and a Marine patrol with a lantern at night, pausing between stops; gulls circling
// over Sabaody and Ohara; fish leaping; a whale surfacing (and spouting) at dawn and dusk.
// Walks are native linear `left`/`top` transitions, one leg at a time: a 1 s data timer only starts the
// next leg (and flips the sprite) when one ends, so the cost is one redraw every few seconds.
// Frame swaps use an opacity loop pushed far outside 0..1 so it clamps to an almost instant switch.

import { div, image, svg } from "gpui-kit";
import { CREATURES } from "./creatures-data.js";
import { FRONTS } from "./monde-data.js";
import { t as tr } from "./i18n.js";
import { plan } from "./nav.js";

const CRE = "mods/thousand-sunny/art/creatures";
const ART = "mods/thousand-sunny/art";
const TICK = 1000;

const day = (ph) => ph === "jour" || ph === "aube" || ph === "crepuscule";
/** Stops joined by courses round the islands (nav.js); a stop is [x, y, true], a point on the way [x, y]. */
const lane = (stops) => stops.flatMap((b, i) => (i === 0 ? [[...b, true]] : [...plan(stops[i - 1], b).slice(1, -1), [...b, true]]));
const WALKERS = [
  { id: "marchand", when: (ph) => day(ph), speed: 14, route: lane([[1250, 330], [1500, 345], [1800, 330], [2100, 325], [2450, 335]]) },
  { id: "garde", when: (ph) => !day(ph) || ph === "crepuscule", speed: 12, lantern: true, route: lane([[980, 300], [1250, 325], [1600, 320], [2000, 330]]) },
];
const GULLS = [[300, 90], [1420, 60], [2250, 70]];
const WHALE = [2050, 385];
const FISH = [[1620, 380, 4200], [2520, 300, 5300], [140, 380, 4700]];

/** A near-instant swap between two frames: `b` shows half the period. */
/** Where a walker really is now (its element glides natively towards the leg's end). */
const at = (leg, now) => {
  const k = leg.t1 > leg.t0 ? Math.max(0, Math.min(1, (now - leg.t0) / (leg.t1 - leg.t0))) : 1;
  return [leg.a[0] + (leg.b[0] - leg.a[0]) * k, leg.a[1] + (leg.b[1] - leg.a[1]) * k];
};

/** The front cut-outs a sprite box is behind (drawn again above it): the same test as for heroes. */
export function behind(b) {
  return FRONTS.filter((fr) => b.fy + 3 < fr.z && b.x < fr.x + fr.w && b.x + b.w > fr.x && b.y < fr.y + fr.h && b.fy > fr.y);
}

const swap = (el, period) => el.loop("opacity", { from: -6, to: 7, period, easing: "linear" });
/** Its partner: the other frame, hidden exactly while `swap` shows (both loops start on the same render). */
const unswap = (el, period) => el.loop("opacity", { from: 7, to: -6, period, easing: "linear" });

export class Ambiance {
  constructor() {
    this.walk = new Map(); // id -> { i, dir, leg: { a, b, t0, t1 }, face }
    this.timer = null;
  }

  /** Runs the 1 s timer while the village is animated and shown. */
  watch(cx, on, ctx) {
    this.ctx = ctx;
    if (on && !this.timer) this.timer = cx.timer.every(TICK, (cx) => this.tick(cx));
    else if (!on && this.timer) { this.timer.cancel(); this.timer = null; }
  }

  tick(cx) {
    const now = Date.now();
    let changed = false;
    for (const w of WALKERS) {
      const m = this.walk.get(w.id);
      if (m && now >= m.leg.t1) { this.next(w, m, now); changed = true; }
      // redraw when a walker passes behind or out from behind a building, a stall, the board...
      if (m) {
        const key = behind(this.box(w.id, m, now)).map((f) => f.key).join();
        if (key !== m.depth) { m.depth = key; changed = true; }
      }
    }
    if (changed) cx.notify();
  }

  /** A walker's sprite box at its real position: { x, y, w, h, fy (feet) }. */
  box(id, m, now) {
    const p = CREATURES[id]?.debout ?? { w: 30, h: 60, ax: 15, ay: 59 };
    const [x, y] = at(m.leg, now);
    return { x: x - p.ax, y: y - p.ay, w: p.w, h: p.h, fy: y };
  }

  /** The next leg: a pause at a stop (2-7 s), then on to the neighbouring stop (back at the ends). */
  next(w, m, now) {
    const here = m.leg.b;
    if (!m.paused && here[2]) { // only at a stop, not at each turn of the course
      m.paused = true;
      const wait = 2000 + ((now / 7) % 5000);
      m.leg = { a: here, b: here, t0: now, t1: now + wait };
      return;
    }
    m.paused = false;
    if (m.i + m.dir < 0 || m.i + m.dir >= w.route.length) m.dir = -m.dir;
    m.i += m.dir;
    const b = w.route[m.i];
    const d = Math.hypot(b[0] - here[0], b[1] - here[1]);
    m.face = b[0] < here[0] ? "" : "-g"; // sprites face left; -g faces right
    m.leg = { a: here, b, t0: now, t1: now + (d / w.speed) * 1000 };
  }

  /** Depth-sorted world elements: [{ z, el }]. */
  things(night, phase, working) {
    const out = [];
    const n = night ? "-n" : "";
    const now = Date.now();
    const img = (kind, pose, face = "") => {
      const p = CREATURES[kind]?.[pose];
      return p ? image(`${CRE}/${kind}/${pose}${face}${n}.png`).absolute().left(-p.ax).top(-p.ay).w(p.w).h(p.h) : null;
    };

    // walkers
    for (const w of WALKERS) {
      if (!w.when(phase, working) || !CREATURES[w.id]) { this.walk.delete(w.id); continue; }
      let m = this.walk.get(w.id);
      if (!m) {
        const i = Math.floor(w.route.length / 2);
        m = { i, dir: 1, face: "", paused: true, leg: { a: w.route[i], b: w.route[i], t0: now, t1: now + 1500 } };
        this.walk.set(w.id, m);
      }
      const moving = m.leg.a !== m.leg.b && now < m.leg.t1;
      const [x, y] = m.leg.b;
      // the transition is always declared: GPUI only animates a change made after it exists, so a
      // transition added on the same render as the new target would just jump there
      const dur = moving ? Math.max(16, m.leg.t1 - now) : 16;
      const el0 = div().id(`pnj-${w.id}`).absolute().left(Math.round(x)).top(Math.round(y)).w(0).h(0)
        .transition("left", { duration: dur, easing: "linear" }).transition("top", { duration: dur, easing: "linear" });
      let el = el0;
      const body = div().absolute().left(0).top(0).w(0).h(0)
        .when(moving, (e) => e.loop("top", { from: 0, to: -2, period: 520 }))
        .child(moving ? unswap(img(w.id, "debout", m.face), 700) : img(w.id, "debout", m.face))
        .when(moving, (e) => e.child(swap(img(w.id, "pas", m.face), 700)));
      el = el.child(div().absolute().left(-12).top(-4).w(24).h(8).rounded_full().bg("#00000033")).child(body);
      if (w.lantern) {
        const lx = m.face ? 15 : -15;
        el = el.child(div().absolute().left(lx - 16).top(-46).size(32).rounded_full().bg("#ffb84a2e")
          .loop("opacity", { from: 0.5, to: 1, period: 900 }));
      }
      // depth from where the walker really is now (the tick redraws when that changes sides)
      const box = this.box(w.id, m, now);
      out.push({ z: box.fy + 3, el, box });
    }

    // gulls circling over the islands (day)
    if (day(phase)) {
      GULLS.forEach(([cx0, cy0], k) => {
        const per = 6000 + k * 1300;
        out.push({ z: 0, el: div().absolute().left(cx0).top(cy0).w(0).h(0)
          .loop("left", { from: cx0 - 70, to: cx0 + 90, period: per })
          .loop("top", { from: cy0 - 16, to: cy0 + 14, period: per / 2.2 })
          .child(unswap(img("moineau", "vol1", k % 2 ? "-g" : ""), 300 + k * 30)).child(swap(img("moineau", "vol0", k % 2 ? "-g" : ""), 300 + k * 30)) });
      });
    }
    // a whale at dawn and dusk, spouting now and then
    if (phase === "aube" || phase === "crepuscule") {
      out.push({ z: WHALE[1] + 3, el: div().absolute().left(WHALE[0]).top(WHALE[1]).w(0).h(0)
        .child(unswap(img("baleine", "broute"), 9000)).child(swap(img("baleine", "alerte"), 9000)) });
    }
    // fish leaping: shown only near the top of the arc; a ring where it left the water
    for (const [fx, fy, per] of FISH) {
      out.push({ z: fy, el: div().absolute().left(fx).top(fy).w(0).h(0)
        .child(div().absolute().left(-9).top(-3).w(18).h(6).rounded_full().border_1().border_color("#e6f6ffcc")
          .loop("opacity", { from: 1, to: -5, period: per, easing: "linear" }))
        .child(div().absolute().left(0).top(0).w(0).h(0).loop("top", { from: 6, to: -16, period: per, easing: "ease-out" })
          .loop("opacity", { from: -5, to: 1.4, period: per, easing: "linear" })
          .child(img("poisson", "saut"))) });
    }
    return out;
  }
}
