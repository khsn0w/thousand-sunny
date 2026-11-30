// The board (left column): a corkboard in a rope frame. Each island (space) has a wooden sign, then a
// wanted poster per agent, two per row: "WANTED", the captain, "DEAD OR ALIVE", name and bounty, and a
// stamp for its state ("NEEDS YOU!", "REPORT!") or a ribbon (sailing, resting). Voyages (tabs) with no
// agent are small parchment slips under the posters.
// Click a sign: go to that island; a poster: focus that agent; a slip: show that voyage.

import { div, image } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { spaces, agents, run, props } from "herdr";
import { district, clip, heroOf, bountyOf, berries } from "./kit.js";
import { t } from "./i18n.js";
import { DEMO_SPACES, DEMO_AGENTS } from "./demo.js";
import { P, TITRE, frame, frameT, bar, pic, txt, button, gem, mark, art } from "./ui.js";

const PW = 110, PH = 158; // poster, logical px
const INK = "#3a2414";
const RIBBON = { working: ["#2f7a3a", "sailing"], idle: ["#6a6a7a", "idle"] };
const STAMP = { blocked: [78, 33], done: [60, 28] };

export default class Tableau {
  sign(sp, d, n) {
    return div().id(`ile-${sp.id}`).relative().flex_none().h(30).mx(2).mt(8).cursor_pointer()
      .tooltip(`${d.titre}${sp.machine ? ` @${sp.machine}` : ""} ${t("goThere")}`)
      .on_click(() => run("space.select", { id: sp.id }))
      .children(bar("bandeau"))
      .child(h_flex().absolute().left(24).right(24).top(0).bottom(0).gap(6).items_center()
        .child(div().font_family(TITRE).font_weight(700).text_size(15).text_color(sp.active ? P.goldHi : P.cream).child(`${d.num} · ${clip(d.nom, 18)}`).flex_1().min_w(0).truncate())
        .when(n > 0, (e) => e.child(txt(t("heroes", n), 13, P.muted, 700).flex_none())));
  }

  poster(a, focused) {
    const h = heroOf(a.address, a.program, a.demoHero);
    const st = a.status;
    const rib = RIBBON[st];
    let el = div().id(`affiche-${a.address}`).relative().flex_none().w(PW).h(PH).cursor_pointer()
      .tooltip(`${h.name}, ${h.role} · ${h.prog}${a.tab_name ? `\n${t("questTab", a.tab_name)}` : ""}\n${t("goThere")}`)
      .on_click(() => run("agent.focus", { terminal: a.address }))
      .child(pic(focused ? "affiche-epinglee" : "affiche", PW, PH).absolute().left(0).top(0))
      .child(image(art(`heros/${h.key}-affiche`)).absolute().left(9).top(30).w(92).h(62))
      .child(div().absolute().left(4).right(4).top(106).flex().justify_center()
        .child(div().font_family(TITRE).font_weight(900).text_size(15).text_color(INK).child(clip(h.name.toUpperCase(), 12))))
      .child(h_flex().absolute().left(4).right(4).top(126).gap(3).justify_center().items_center()
        .child(pic("ic-berry", 8, 9))
        .child(txt(berries(bountyOf(a.address, h.key)), 12, INK, 800)));
    if (STAMP[st]) {
      const [w, hh] = STAMP[st];
      let s = pic(`tampon-${st}`, w, hh).absolute().right(2).top(54);
      if (st === "blocked") s = s.loop("opacity", { from: 0.55, to: 1, period: 700 });
      el = el.child(s);
    } else if (rib) {
      el = el.child(h_flex().absolute().left(30).right(30).top(141).h(13).rounded(2).bg(rib[0]).justify_center().items_center().gap(3)
        .child(txt(t("board")[st] ?? "", 11, "#f6ead0", 800)));
    }
    return el;
  }

  slip(sp, tab) {
    const on = sp.active && tab.active;
    return h_flex().id(`voyage-${tab.id}`).h(22).px(6).gap(4).items_center().rounded(2).cursor_pointer()
      .bg(on ? "#f2e2b8" : "#e6cf98").hover((s) => s.bg("#f6e8c4"))
      .tooltip(t("questTip", tab.index, tab.name, tab.panes))
      .on_click(() => { if (!sp.active) run("space.select", { id: sp.id }); run("tab.select", { id: tab.id }); })
      .child(div().w(12).flex_none().flex().justify_center().child(mark(tab.status) ?? (tab.status ? gem(tab.status, true) : div().size(4).rounded(1).bg(INK))))
      .child(txt(clip(tab.named ? tab.name : t("questN", tab.index), 22), 13, INK, 800).min_w(0).truncate());
  }

  island(sp, all, focusedAddr) {
    const d = district(sp);
    const crews = all.filter((a) => a.space === sp.id);
    const crewTabs = new Set(crews.map((a) => a.tab));
    const loose = sp.tabs.filter((tb) => (!tb.settled || tb.active) && !crewTabs.has(tb.id));
    return v_flex().flex_none()
      .child(this.sign(sp, d, crews.length))
      .when(crews.length > 0, (e) => e.child(div().flex().flex_wrap().gap(6).px(4).pt(6)
        .children(crews.map((a) => this.poster(a, a.address === focusedAddr)))))
      .when(loose.length > 0, (e) => e.child(div().flex().flex_wrap().gap(4).px(4).pt(5)
        .children(loose.map((tb) => this.slip(sp, tb)))));
  }

  render(_cx) {
    const demo = Boolean(props()?.demo); // screenshots: generic islands instead of the person's
    const all = demo ? DEMO_AGENTS : agents();
    const list = demo ? DEMO_SPACES : spaces();
    const focusedAddr = all.find((a) => a.focused)?.address;
    const T = frameT("cadre");
    const add = (id, label, tip, fn) => button(id, [pic("ic-plus", 11, 11), txt(label, 15, P.cream, 800)], fn, { tip }).flex_1();
    return div().id("tableau").size_full().relative().overflow_hidden().bg("#a8743e")
      .child(image(art("liege")).absolute().left(0).top(0).w(300).h(1600))
      .child(v_flex().absolute().left(T).right(T).top(T).bottom(T)
        .child(v_flex().id("iles").flex_1().min_h(0).overflow_y_scrollbar().pb(10)
          .children(list.map((sp) => this.island(sp, all, focusedAddr)))
          .child(h_flex().mx(2).mt(10).gap(6)
            .child(add("nouveau-voyage", t("newQuest"), t("newQuestTip"), () => run("tab.new", {})))
            .child(add("nouvelle-ile", t("newDistrict"), t("newDistrictTip"), () => run("space.new", {}))))))
      .children(frame("cadre"));
  }
}
