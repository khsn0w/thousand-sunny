// The board (left column): every island (space) with a wanted poster per agent, two per row, centred.
// A poster is the real thing: "WANTED", the captain's photo, "DEAD OR ALIVE", the name, the bounty in
// berries and "MARINE"; a stamp says when the crew needs you ("NEEDS YOU!") or is back ("REPORT!").
// Voyages (tabs) with no agent are small chips under the posters.
// Click an island's name: go there; a poster: focus that agent; a chip: show that voyage.

import { div, image } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { spaces, agents, run, props, home, readTextFile } from "herdr";
import { district, clip, heroOf, bountyOf, berries, posterName } from "./kit.js";
import { t } from "./i18n.js";
import { DEMO_SPACES, DEMO_AGENTS } from "./demo.js";
import { P, TITRE, TEXTE, frame, frameT, pic, txt, button, gem, mark, art, ico } from "./ui.js";

const PW = 116, PH = 164; // poster, logical px
const INK = "#3c2a1c";
const RIBBON = { working: ["#2f8a5a", "sailing"], idle: ["#5a6478", "idle"] };
const STAMP = { blocked: [84, 36], done: [64, 30] };

const slab = (s, size, color = INK) => div().font_family(TITRE).text_size(size).text_color(color).line_height(1).child(s);
const centred = (top, el) => div().absolute().left(0).right(0).top(top).flex().justify_center().child(el);

const POSTERS = "mods/thousand-sunny/art/posters";

export default class Tableau {
  init(_p, cx) {
    this.real = new Map(); // captain -> your own poster file (art/posters, listed by tools/install.sh)
    cx.spawn(async (cx) => {
      try {
        const list = JSON.parse((await readTextFile(`${home()}/.config/herdr-app/${POSTERS}/index.json`)) ?? "[]");
        for (const f of list) this.real.set(f.replace(/\.(png|jpg)$/i, ""), f);
        if (this.real.size) cx.notify();
      } catch {}
    });
  }

  /** Your own poster image for a captain: the picture, a gold edge when focused, the state, the earned bounty. */
  realPoster(a, h, file, focused) {
    const st = a.status;
    let el = div().id(`affiche-${a.address}`).relative().flex_none().w(PW).h(PH).cursor_pointer().rounded(2).overflow_hidden()
      .tooltip(`${h.name} · ${h.role} · ${h.prog}${a.tab_name ? `\n${t("questTab", a.tab_name)}` : ""}\n${t("goThere")}`)
      .on_click(() => run("agent.focus", { terminal: a.address }))
      .child(image(`${POSTERS}/${file}`).absolute().left(0).top(0).w(PW).h(PH));
    if (focused) el = el.child(div().absolute().left(0).top(0).w(PW).h(PH).rounded(2).border_2().border_color(P.gold));
    if (STAMP[st]) {
      const [w, hh] = STAMP[st];
      let s = pic(`tampon-${st}`, w, hh).absolute().right(4).top(58);
      if (st === "blocked") s = s.loop("opacity", { from: 0.55, to: 1, period: 700 });
      el = el.child(s);
    } else if (RIBBON[st]) {
      el = el.child(div().absolute().right(6).top(6).h(13).px(5).rounded(3).bg(RIBBON[st][0]).flex().items_center()
        .child(txt(t("board")[st] ?? "", 9, "#f4f6fa", 700)));
    }
    return el;
  }

  island(sp, d, n) {
    return h_flex().id(`ile-${sp.id}`).flex_none().h(28).mt(10).px(4).gap(8).items_center().cursor_pointer().rounded(6)
      .hover((s) => s.bg(P.panel2))
      .tooltip(`${d.titre}${sp.machine ? ` @${sp.machine}` : ""} ${t("goThere")}`)
      .on_click(() => run("space.select", { id: sp.id }))
      .child(div().size(8).flex_none().rounded_full().bg(sp.active ? P.gold : d.color))
      .child(txt(clip(d.nom, 22), 14, sp.active ? P.goldHi : P.cream, 700).flex_1().min_w(0).truncate())
      .when(n > 0, (e) => e.child(txt(t("heroes", n), 12, P.dim, 600).flex_none()));
  }

  poster(a, focused) {
    const h = heroOf(a.address, a.program, a.demoHero);
    const file = this.real?.get(h.key);
    if (file) return this.realPoster(a, h, file, focused);
    const st = a.status;
    const name = posterName(h.key, h.name);
    const amount = `${berries(bountyOf(a.address, h.key))}-`;
    let el = div().id(`affiche-${a.address}`).relative().flex_none().w(PW).h(PH).cursor_pointer()
      .tooltip(`${h.name} · ${h.role} · ${h.prog}${a.tab_name ? `\n${t("questTab", a.tab_name)}` : ""}\n${t("goThere")}`)
      .on_click(() => run("agent.focus", { terminal: a.address }))
      .child(image(art(focused ? "affiche-epinglee" : "affiche")).absolute().left(0).top(0).w(PW).h(PH))
      .child(centred(8, slab("WANTED", 21)))
      .child(div().absolute().left(10).top(34).w(96).h(66).overflow_hidden().flex().justify_center()
        .child(image(art(`heros/${h.key}-buste`)).w(66).h(76).mt(-2)))
      .child(centred(104, slab("DEAD OR ALIVE", 10)))
      .child(centred(118, slab(name, name.length > 14 ? 9 : name.length > 10 ? 10.5 : 13)))
      .child(centred(136, h_flex().gap(2).items_center().child(slab("฿", 12)).child(slab(amount, amount.length > 12 ? 10 : 12))))
      .child(centred(153, div().font_family(TEXTE).font_weight(700).text_size(7).text_color("#8a6c4c").child("M A R I N E")));
    if (focused) el = el.child(div().absolute().left(-3).top(-3).w(PW + 6).h(PH + 6).rounded(4).border_2().border_color(P.gold));
    if (STAMP[st]) {
      const [w, hh] = STAMP[st];
      let s = pic(`tampon-${st}`, w, hh).absolute().right(4).top(58);
      if (st === "blocked") s = s.loop("opacity", { from: 0.55, to: 1, period: 700 });
      el = el.child(s);
    } else if (RIBBON[st]) {
      el = el.child(div().absolute().right(12).top(86).h(13).px(5).rounded(3).bg(RIBBON[st][0]).flex().items_center()
        .child(txt(t("board")[st] ?? "", 9, "#f4f6fa", 700)));
    }
    return el;
  }

  chip(sp, tab) {
    const on = sp.active && tab.active;
    return h_flex().id(`voyage-${tab.id}`).h(24).px(8).gap(6).items_center().rounded(12).cursor_pointer()
      .bg(on ? P.panel3 : P.panel2).border_1().border_color(on ? P.goldLo : P.line).hover((s) => s.bg(P.panel3))
      .tooltip(t("questTip", tab.index, tab.name, tab.panes))
      .on_click(() => { if (!sp.active) run("space.select", { id: sp.id }); run("tab.select", { id: tab.id }); })
      .child(mark(tab.status) ?? gem(tab.status, true))
      .child(txt(clip(tab.named ? tab.name : t("questN", tab.index), 24), 12, on ? P.goldHi : P.parch, 600).min_w(0).truncate());
  }

  block(sp, all, focusedAddr) {
    const d = district(sp);
    const crews = all.filter((a) => a.space === sp.id);
    const crewTabs = new Set(crews.map((a) => a.tab));
    const loose = sp.tabs.filter((tb) => (!tb.settled || tb.active) && !crewTabs.has(tb.id));
    return v_flex().flex_none()
      .child(this.island(sp, d, crews.length))
      .when(crews.length > 0, (e) => e.child(div().flex().flex_wrap().justify_center().gap(8).pt(8)
        .children(crews.map((a) => this.poster(a, a.address === focusedAddr)))))
      .when(loose.length > 0, (e) => e.child(div().flex().flex_wrap().gap(6).px(4).pt(8)
        .children(loose.map((tb) => this.chip(sp, tb)))));
  }

  render(_cx) {
    const demo = Boolean(props()?.demo); // screenshots: generic islands instead of the person's
    const all = demo ? DEMO_AGENTS : agents();
    const list = demo ? DEMO_SPACES : spaces();
    const focusedAddr = all.find((a) => a.focused)?.address ?? (demo ? all[4]?.address : undefined);
    const T = frameT("cadre");
    const add = (id, label, tip, fn) => button(id, [ico("plus", 13, P.gold), txt(label, 13, P.cream, 600)], fn, { tip }).flex_1();
    return div().id("tableau").size_full().relative().overflow_hidden().bg(P.panel).rounded(12)
      .child(v_flex().absolute().left(T).right(T).top(T).bottom(T)
        .child(h_flex().flex_none().h(22).px(4).items_center().gap(6)
          .child(txt(t("districts").toUpperCase(), 11, P.dim, 700))
          .child(div().flex_1().h(1).bg(P.line)))
        .child(v_flex().id("iles").flex_1().min_h(0).overflow_y_scrollbar().pb(10)
          .children(list.map((sp) => this.block(sp, all, focusedAddr)))
          .child(h_flex().mx(2).mt(14).gap(8)
            .child(add("nouveau-voyage", t("newQuest"), t("newQuestTip"), () => run("tab.new", {})))
            .child(add("nouvelle-ile", t("newDistrict"), t("newDistrictTip"), () => run("space.new", {}))))))
      .children(frame("cadre"));
  }
}
