// Thousand Sunny: the interface kit. Flat, modern dark-navy panels with thin lines and rounded corners;
// One Piece lives in the accents (the Jolly Roger, the yellow title, the wanted posters, berries).
// frame / bar / rail keep their old call shapes so every block uses the same look.

import { div, image, svg } from "gpui-kit";
import { h_flex } from "gpui-base";

export const UIA = "mods/thousand-sunny/art/ui";
const ICONS = "mods/thousand-sunny/art/icons";

export const DECO = "Alfa Slab One"; // poster and title lettering (fonts/, OFL)
export const TITRE = "Alfa Slab One";
export const TEXTE = "Geist"; // ships with Herdr

export const P = {
  canvas: "#0a1120", panel: "#101a2c", panel2: "#16233a", panel3: "#1d2d48", line: "#22324d", lineHi: "#33496d",
  cream: "#e9eef6", parch: "#dbe3ef", muted: "#9fb0c8", dim: "#6f819c", faint: "#46566f",
  gold: "#f2c25a", goldHi: "#ffd76a", goldLo: "#b98a2c", bronze: "#8a6a34",
  ink: "#0a0f18", night: "#0f1826", enamel: "#16233a", enamelHi: "#1d2d48", leather: "#101a2c", well: "#0a1120",
  ink2: "#2e2016", inkSoft: "#5e4630", wax: "#d8423a",
  working: "#4cc38a", blocked: "#ef5a4c", done: "#f2c25a", idle: "#8e9ab8", guard: "#7fa2d8",
};

export const art = (name) => `${UIA}/${name}.png`;
/** An image at its logical size. */
export const pic = (name, w, h) => image(art(name)).w(w).h(h).flex_none();
/** A tinted line icon from art/icons. */
export const ico = (name, size = 14, color = P.muted) => svg(`${ICONS}/${name}.svg`).size(size).flex_none().text_color(color);

const fill = () => div().absolute().left(0).top(0).size_full();

/** A panel's frame: a thin line, rounded. `cadre` panels are inset by frameT. */
export function frame(kind) {
  const r = kind === "cadre" ? 12 : 8;
  const col = kind === "fin-or" ? P.goldLo : kind === "fin-rubis" ? P.blocked : P.line;
  return [fill().rounded(r).border_1().border_color(col)];
}
export const frameT = (kind) => (kind === "cadre" ? 10 : 2);

/** The background layers of a bar of any width. */
export function bar(kind) {
  if (kind === "poutre") return [fill().bg(P.canvas), div().absolute().left(0).right(0).bottom(0).h(1).bg(P.line)];
  if (kind === "entete") return [fill().bg(P.panel), div().absolute().left(0).right(0).bottom(0).h(1).bg(P.line)];
  if (kind === "entete-focus") return [fill().bg(P.panel2), div().absolute().left(0).right(0).bottom(0).h(2).bg(P.gold)];
  if (kind === "rouleau") return [fill().bg(P.panel2).rounded(8).border_1().border_color(P.line)];
  return [];
}

/** One side of the terminal's frame: canvas colour, a thin line on the inner edge. */
export function rail(side) {
  const line = div().absolute().bg(P.line);
  const el = side === "left" ? line.right(0).top(0).bottom(0).w(1) : side === "right" ? line.left(0).top(0).bottom(0).w(1)
    : side === "top" ? line.left(0).right(0).bottom(0).h(1) : line.left(0).right(0).top(0).h(1);
  return div().size_full().relative().bg(P.canvas).child(el);
}

/** Text in the interface's faces. */
export const txt = (s, size = 14, color = P.cream, weight = 600) =>
  div().font_family(TEXTE).font_weight(weight).text_size(size).text_color(color).child(String(s ?? ""));
export const title = (s, size = 16, color = P.goldHi) =>
  div().font_family(TITRE).text_size(size).text_color(color).child(String(s ?? ""));

/** A flat rounded button; face "or" is the red alert one. */
export function button(id, content, onClick, { face = "", w = null, h = 28, tip = null, stopDrag = true } = {}) {
  const red = face === "or";
  let el = h_flex().id(id).relative().flex_none().h(h).px(10).gap(6).items_center().justify_center().cursor_pointer().rounded(8)
    .bg(red ? "#5a1c1c" : P.panel2).border_1().border_color(red ? P.blocked : P.line)
    .hover((s) => s.bg(red ? "#6e2222" : P.panel3).border_color(red ? "#ff7a6a" : P.lineHi))
    .active((s) => s.bg(red ? "#4a1616" : P.panel));
  if (w) el = el.w(w);
  el = el.children(Array.isArray(content) ? content : [content]);
  if (stopDrag) el = el.on_mouse_down("left", (_e, cx) => cx.stop_propagation());
  if (tip) el = el.tooltip(tip);
  return el.on_click(onClick);
}

/** A square icon button (pane controls). */
export function iconButton(id, icon, onClick, tip, danger) {
  const name = { "split-r": "split-r", "split-d": "split-d", zoom: "zoom", close: "close" }[icon] ?? icon;
  return div().id(id).flex_none().size(24).rounded(6).flex().items_center().justify_center().cursor_pointer()
    .hover((s) => s.bg(danger ? "#5a1c1c" : P.panel3))
    .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
    .tooltip(tip)
    .child(ico(name, 14, danger ? "#ff8a7a" : P.muted))
    .on_click(onClick);
}

const DOT = { working: P.working, blocked: P.blocked, done: P.done, idle: P.idle };
/** A state dot; blocked flashes. */
export function gem(st, small = false) {
  const s = small ? 8 : 10;
  if (!DOT[st]) return div().size(s).flex_none();
  let g = div().size(s).flex_none().rounded_full().bg(DOT[st]);
  if (st === "blocked") g = g.loop("opacity", { from: 0.35, to: 1, period: 520 });
  if (st === "done") g = g.loop("opacity", { from: 0.7, to: 1, period: 1400 });
  return g;
}

/** The "!" (blocked, flashing) or "?" (done) mark. */
export function mark(st) {
  if (st !== "blocked" && st !== "done") return null;
  const b = st === "blocked";
  let m = div().flex_none().size(16).rounded_full().bg(b ? P.blocked : P.done).flex().items_center().justify_center()
    .child(div().font_family(TITRE).text_size(11).text_color(P.ink).child(b ? "!" : "?"));
  return b ? m.loop("opacity", { from: 0.35, to: 1, period: 520 }) : m;
}

/** A captain's round portrait (the voxel bust, head and shoulders). */
export const portrait = (h, size = 22) =>
  div().flex_none().size(size).rounded_full().overflow_hidden().bg("#d9c69a").border_1().border_color(P.goldLo)
    .child(image(art(`heros/${h.key}-buste`)).w(size).h(size * 1.15).mt(Math.round(size * 0.02)));

/** A captain full bust in a rounded card, for the crew card (66 x 98 box kept). */
export const portraitCard = (h) =>
  div().flex_none().w(62).h(72).rounded(10).overflow_hidden().border_1().border_color(P.line)
    .bg("#d9c69a").flex().items_end().justify_center()
    .child(image(art(`heros/${h.key}-buste`)).w(60).h(66));

/** A flat rounded well behind text. */
export function well(el, { bg = P.panel2 } = {}) {
  return el.relative().bg(bg).rounded(6).border_1().border_color(P.line);
}

/** An island's (space's) flag: kept as a small coloured dot in the new look. */
export const banner = (d, scale = 1) => div().flex_none().size(10 * scale).rounded_full().bg(d.color);
