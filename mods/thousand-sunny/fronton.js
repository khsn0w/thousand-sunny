// The header (window drag): the Jolly Roger and "ONE PIECE", the pirate crews at sea (one per agent, their
// captains' faces), where the shown tab is (island › voyage), an alert when a crew waits, the immersive switch.

import { div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { spaces, agents, run, props, layout, nextCommand, window as appWindow } from "herdr";
import { district, clip, heroOf, heroTitle } from "./kit.js";
import { P, bar, pic, txt, button, mark, portrait } from "./ui.js";
import { DEMO_SPACES, DEMO_AGENTS } from "./demo.js";
import { t, detectLang } from "./i18n.js";

// Immersive mode lives in the one layout: the big village (place-immersion) and the command panel
// (commande) are shown, the bottom village (place) hidden, and the terminal (arene) shrinks to 400 px.
// These are layout clicks, so the mode survives restarts.
const node = (n, id) => (!n || typeof n !== "object" ? null : n.id === id ? n : (n.children ?? []).map((c) => node(c, id)).find(Boolean) ?? null);
export function immersive() {
  try { const n = node(layout(), "place-immersion"); return Boolean(n && !n.hidden); } catch { return false; }
}
function setMode(on) {
  run(on ? "layout.show" : "layout.hide", { id: "place-immersion" });
  run(on ? "layout.show" : "layout.hide", { id: "commande" });
  run(on ? "layout.hide" : "layout.show", { id: "place" });
  run("layout.resize", on ? { id: "arene", px: 400 } : { id: "arene", weight: 1 });
}

export default class Fronton {
  init(_p, cx) {
    detectLang(cx); // the system language, shared with every copy of the mod
    // ctrl-shift-i (KEYS.json): "thousand-sunny.mode"
    cx.spawn(async (cx) => { for (;;) { if ((await nextCommand()) === "mode") { setMode(!immersive()); cx.notify(); } } });
  }

  /** The immersive-mode switch: swaps the map (big) and the terminal (below), in the same layout. */
  mode() {
    const on = immersive();
    return button("mode", txt(on ? t("workshop") : t("immersion"), 13, P.cream, 600),
      () => setMode(!on), { h: 28, tip: on ? t("workshopTip") : t("immersionTip") });
  }

  render(_cx) {
    const demo = Boolean(props()?.demo);
    const sp = (demo ? DEMO_SPACES : spaces()).find((s) => s.active);
    const tab = sp?.tabs.find((t) => t.active);
    const d = sp ? district(sp) : null;
    const all = demo ? DEMO_AGENTS : agents();
    const blocked = all.filter((a) => a.status === "blocked");
    const done = all.filter((a) => a.status === "done");
    const win = appWindow();
    const mac = (win?.platform ?? "macos") === "macos" && !win?.fullscreen;

    const waiting = blocked.length ? blocked : done;
    let alert = null;
    if (waiting.length) {
      const isB = blocked.length > 0;
      const h = heroOf(waiting[0].address, waiting[0].program, waiting[0].demoHero);
      alert = button("alerte", [
        mark(isB ? "blocked" : "done"),
        txt(waiting.length > 1 ? t("waitingMany", waiting.length, isB) : t("waitingOne", h.name, isB), 13, isB ? "#ffd8cc" : P.cream, 600),
      ], () => run("agent.focus", { terminal: waiting[0].address }), { face: isB ? "or" : "", h: 28, tip: t("waitingTip", heroTitle(h), isB) });
    }

    // the crews at sea: their captains' faces, and how many crews sail
    const crews = h_flex().id("equipages").flex_none().h(30).pl(4).pr(10).gap(6).items_center().rounded(15).bg(P.panel2)
      .border_1().border_color(P.line).tooltip(t("heroesTip", all.length))
      .child(h_flex().gap(2).children(all.slice(0, 5).map((a) => portrait(heroOf(a.address, a.program, a.demoHero), 22))))
      .child(txt(t("crews", all.length), 13, P.cream, 600));

    // where the shown tab is: island › voyage
    const where = d && h_flex().id("cap").flex_shrink(1).min_w(0).max_w(560).h(30).px(12).gap(8).items_center().rounded(15)
      .bg(P.panel2).border_1().border_color(P.line).tooltip(`${d.titre}${tab ? `\n${t("questTab", tab.name)}` : ""}`)
      .child(div().size(8).flex_none().rounded_full().bg(d.color))
      .child(txt(d.nom, 13, P.cream, 600).flex_none())
      .when(Boolean(tab), (e) => e.child(txt("›", 13, P.dim, 600).flex_none()).child(txt(clip(tab.name, 48), 13, P.goldHi, 600).min_w(0).truncate()));

    return div().id("fronton").size_full().relative().overflow_hidden()
      .children(bar("poutre"))
      .child(h_flex().absolute().left(mac ? 84 : 12).right(12).top(0).bottom(0).gap(10).items_center()
        .child(h_flex().flex_none().gap(6).items_center()
          .child(pic("blason", 26, 31))
          .child(pic("titre", 132, 34)))
        .child(crews)
        .child(div().flex_1().min_w(0).flex().justify_center().when(Boolean(where), (el) => el.child(where)))
        .when(Boolean(alert), (el) => el.child(alert))
        .child(this.mode()));
  }
}
