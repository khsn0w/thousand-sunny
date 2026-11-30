// The command panel (left of the map), drawn for place.js: the sea chart (minimap), the « Animations »
// toggle, and the selected crew: its captain's bust, name, crew, program, state, voyage, Go / Next.

import { div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { run } from "herdr";
import { QUEST, heroDesc } from "./kit.js";
import { t } from "./i18n.js";
import { P, frame, frameT, txt, button, gem, mark, portraitCard, well, ico, title } from "./ui.js";

const TONE = { blocked: P.blocked, done: P.done, working: P.working, idle: P.idle, garde: P.guard };
export const MINI_INSET = 26; // the minimap is PANEL - 26 wide (panel inset 10 x 2 + its own frame 3 x 2)

function heading(text) {
  return h_flex().flex_none().h(22).px(2).gap(6).items_center()
    .child(txt(String(text).toUpperCase(), 11, P.dim, 700)).child(div().flex_1().h(1).bg(P.line));
}

function card(sel) {
  if (!sel) {
    return v_flex().flex_1().items_center().justify_center().gap(4)
      .child(txt(t("noUnit"), 14, P.muted, 600))
      .child(txt(t("clickHero"), 12, P.dim, 500));
  }
  const { a, h } = sel;
  const st = a.status;
  const word = QUEST[st]?.mot ?? t("onGuard");
  return h_flex().flex_1().min_h(0).gap(8).px(2).pt(8).items_start()
    .child(portraitCard(h))
    .child(v_flex().flex_1().min_w(0).gap(3)
      .child(title(h.name, 17, P.goldHi).truncate())
      .child(txt(heroDesc(h), 13, P.cream, 600).truncate())
      .child(txt(h.prog, 12, P.dim, 500).truncate())
      .child(h_flex().gap(6).items_center().child(mark(st) ?? gem(st, true)).child(txt(word, 13, TONE[st] ?? P.idle, 700)))
      .when(Boolean(a.tab_name), (el) => el.child(well(div().px(6).py(2), {}).child(txt(t("questTab", a.tab_name), 12, P.parch, 500).truncate())))
      .child(h_flex().gap(6).pt(4)
        .child(button("aller", txt(t("go"), 13, P.cream, 600), () => (a.guard ? run("pane.focus", { pane: a.pane }) : run("agent.focus", { terminal: a.address })), { tip: t("goTip") }))
        .child(button("suivant", [txt(t("next"), 13, P.cream, 600), ico("next", 12, P.muted)], () => run("agent.next", {}), { tip: t("nextTip") }))));
}

/** The whole panel, `width` wide; `minimap` is place.js's minimap element. */
/** The « Animations » toggle: on = animated heroes, walks, activity scenes and enemies; off = still images. */
function toggle(anim) {
  return button("animations", [gem(anim.on ? "working" : "idle", true), txt(t("animations"), 13, P.cream, 600), txt(anim.on ? t("yes") : t("no"), 13, anim.on ? P.working : P.muted, 600)],
    anim.toggle, { tip: anim.on ? t("animOnTip") : t("animOffTip") }).w_full();
}

export function commandPanel(width, minimap, sel, anim = null) {
  const T = frameT("cadre");
  return div().id("commande").relative().flex_none().w(width).h_full().bg(P.panel).rounded(12)
    .child(v_flex().absolute().left(T).right(T).top(T).bottom(T).gap(6)
      .child(heading(t("map")))
      .child(div().relative().flex_none().self_start().p(3).rounded(8).overflow_hidden().bg(P.canvas).child(minimap).children(frame("fin")))
      .when(Boolean(anim), (el) => el.child(toggle(anim)))
      .child(heading(t("selected")))
      .child(card(sel)))
    .children(frame("cadre"));
}

// ------------------------------------------------------------------ the panel as its own block

import { image } from "gpui-kit";
import { agents, focused, shared, setShared, props } from "herdr";
import { heroOf, guards, C as KC } from "./kit.js";
import { DEMO_SELECTED } from "./demo.js";
import { WORLD } from "./monde-data.js";

const MONDE = "mods/thousand-sunny/art/monde";
const DOT = { blocked: KC.quest, done: KC.gold, working: "#7dff6a", idle: "#cfc8da", garde: "#9aa4b1" };

/** Role "commande" (immersive layout): the command panel beside the terminal, under the board. The village
 *  is another block, so the minimap reads its camera and units from the store (sunny.view, written by
 *  place.js) and a click asks it to move there (sunny.goto). */
export class Commande {
  init() { this.w = 262; }

  minimap() {
    const v = shared("sunny.view") ?? { cam: 0, vw: 1200, dots: [] };
    const mw = this.w - MINI_INSET, k = mw / WORLD.w, mh = Math.round(WORLD.h * k);
    return div().id("minicarte").relative().w(mw).h(mh).flex_none().cursor_pointer()
      .tooltip(t("mapTip"))
      .on_mouse_down("left", (e, cx) => {
        const lx = e.local_position?.x;
        if (typeof lx === "number") setShared("sunny.goto", { x: (lx / mw) * WORLD.w, at: Date.now() });
        cx.stop_propagation();
      })
      .child(image(`${MONDE}/minicarte.png`).absolute().left(0).top(0).w(mw).h(mh))
      .children((v.dots ?? []).map(([x, y, st]) => div().absolute().left(x * k - 2).top(Math.min(WORLD.h, Math.max(0, y)) * k - 3).size(4)
        .bg(DOT[st] ?? "#ffffff").border_1().border_color("#000000")))
      .child(div().absolute().left((v.cam / WORLD.w) * mw).top(0).w((v.vw / WORLD.w) * mw).h(mh).border_1().border_color("#ffffff"));
  }

  /** The selected unit, as place.js picks it: the focused agent, else the focused shell. */
  selected() {
    if (props()?.demo) return { a: DEMO_SELECTED, h: heroOf(DEMO_SELECTED.address, DEMO_SELECTED.program, DEMO_SELECTED.demoHero) };
    const f = focused();
    const want = f?.agent ?? f?.terminal;
    const a = agents().find((x) => x.address === want)
      ?? guards().map((p) => ({ address: p.terminal, pane: p.pane, guard: true, status: "garde", program: p.program, tab_name: p.title, focused: p.focused })).find((x) => x.address === want);
    return a ? { a, h: heroOf(a.address, a.program) } : null;
  }

  render() {
    const on = shared("sunny.anim") !== false;
    return div().id("commande-bloc").size_full()
      .on_size_change((s, cx) => { if (Math.abs(s.width - this.w) > 2) { this.w = s.width; cx.notify(); } })
      .child(commandPanel(this.w, this.minimap(), this.selected(), { on, toggle: () => setShared("sunny.anim", !on) }));
  }
}
