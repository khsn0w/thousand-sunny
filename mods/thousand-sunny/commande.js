// The command panel (left of the map), drawn for place.js: the sea chart (minimap) and the « Animations »
// toggle. The selected crew lives on its wanted poster (board), so the panel does not repeat it.

import { div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { t } from "./i18n.js";
import { P, frame, frameT, txt, button, gem } from "./ui.js";

export const MINI_INSET = 26; // the minimap is PANEL - 26 wide (panel inset 10 x 2 + its own frame 3 x 2)

function heading(text) {
  return h_flex().flex_none().h(22).px(2).gap(6).items_center()
    .child(txt(String(text).toUpperCase(), 11, P.dim, 700)).child(div().flex_1().h(1).bg(P.line));
}

/** The whole panel, `width` wide; `minimap` is place.js's minimap element. */
/** The « Animations » toggle: on = animated heroes, walks, activity scenes and enemies; off = still images. */
function toggle(anim) {
  return button("animations", [gem(anim.on ? "working" : "idle", true), txt(t("animations"), 13, P.cream, 600), txt(anim.on ? t("yes") : t("no"), 13, anim.on ? P.working : P.muted, 600)],
    anim.toggle, { tip: anim.on ? t("animOnTip") : t("animOffTip") }).w_full();
}

export function commandPanel(width, minimap, anim = null) {
  const T = frameT("cadre");
  return div().id("commande").relative().flex_none().w(width).h_full().bg(P.panel).rounded(12)
    .child(v_flex().absolute().left(T).right(T).top(T).bottom(T).gap(6)
      .child(heading(t("map")))
      .child(div().relative().flex_none().w_full().p(3).rounded(8).overflow_hidden().bg(P.canvas).flex().justify_center().child(minimap).children(frame("fin")))
      .when(Boolean(anim), (el) => el.child(toggle(anim))))
    .children(frame("cadre"));
}

// ------------------------------------------------------------------ the panel as its own block

import { image } from "gpui-kit";
import { shared, setShared } from "herdr";
import { boardWidth, C as KC } from "./kit.js";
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

  render() {
    const on = shared("sunny.anim") !== false;
    this.w = boardWidth();
    return div().id("commande-bloc").size_full()
      .child(commandPanel(this.w, this.minimap(), { on, toggle: () => setShared("sunny.anim", !on) }));
  }
}
