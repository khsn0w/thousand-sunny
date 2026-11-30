// Where things are on the ship (art/monde, 3000x400 logical px, drawn by tools/art/ship.py).
// Three floors: the crow's nest (feet y 78), the top deck (228) and the lower deck rooms (344).
// Hand-edited: crew spots per station (feet points), the lawn where idle crew rest, the walk graph
// (decks, stairs, mast ladder), room hit boxes (tooltip, double-click to recruit), chimney and glows.

import { t } from "./i18n.js";

const DECK = 228;
const LOW = 344;
const NEST_Y = 78;

/** The crow's nest: scouts (reading, searching) climb here. */
export const NEST = [[1402, NEST_Y], [1488, NEST_Y], [1384, NEST_Y]];

/** Feet points where crew stand while working / blocked / done at each station (first free wins). */
export const SPOTS = {
  proue: [[420, DECK], [500, DECK], [580, DECK], [660, DECK], [740, DECK]], // front deck, by the figurehead
  vigie: NEST, // crow's nest and gym
  barre: [[1990, DECK], [1940, DECK], [1890, DECK], [1840, DECK]], // helm
  cuisine: [[640, LOW], [720, LOW], [800, LOW], [880, LOW], [580, LOW]], // galley
  bibliotheque: [[1000, LOW], [1080, LOW], [1280, LOW], [1140, LOW]], // library
  atelier: [[1400, LOW], [1480, LOW], [1560, LOW], [1640, LOW], [1720, LOW]], // workshop
  aquarium: [[1880, LOW], [1960, LOW], [2040, LOW], [2120, LOW], [2200, LOW], [2280, LOW]], // aquarium bar
};

/** Scout spots per station: every station sends its scouts up the mast. */
export const LISIERE = Object.fromEntries(Object.keys(SPOTS).map((k) => [k, NEST]));

/** The lawn deck: idle crew lie here. FIRE is its centre (kept for the glow table). */
export const FIRE = [1200, DECK];
export const REST = [[1000, DECK], [1100, DECK], [1300, DECK], [1560, DECK], [1640, DECK], [900, DECK], [1720, DECK], [800, DECK], [1200, DECK], [1400, DECK]];

/** The walk graph: polylines sharing exact vertices where they meet. */
export const PATHS = [
  [[300, DECK], [1190, DECK], [1490, DECK], [2110, DECK]], // top deck
  [[560, LOW], [1210, LOW], [2300, LOW]], // lower deck
  [[1190, DECK], [1210, LOW]], // hatch stairs
  [[1490, DECK], [1446, NEST_Y]], // shrouds up the mast
  [[1380, NEST_Y], [1446, NEST_Y], [1510, NEST_Y]], // crow's nest
];

const room = (key, box) => ({ get nom() { return t("building")[key]; }, box });
/** Room hit boxes [x, y, w, h] and names (in the current language). */
export const BUILDINGS = {
  proue: room("proue", [160, 110, 150, 150]),
  vigie: room("vigie", [1360, 40, 170, 50]),
  barre: room("barre", [1960, 150, 110, 80]),
  cuisine: room("cuisine", [540, 252, 400, 100]),
  bibliotheque: room("bibliotheque", [940, 252, 380, 100]),
  atelier: room("atelier", [1320, 252, 480, 100]),
  aquarium: room("aquarium", [1800, 252, 520, 100]),
  cabine: room("cabine", [2132, 132, 548, 104]),
};
/** The open deck's name in the current language. */
export const market = () => t("market");

/** Chimney tops (smoke) and live glows [x, y, size, color, period] (night only unless always). */
export const SMOKE = [[804, 176]];
export const GLOWS = [
  { at: [598, 324], size: 70, color: "#ff8a2b", period: 650, always: true }, // galley stove
  { at: [2166, 160], size: 50, color: "#ffd27a", period: 1800 }, // cabin lantern
  { at: [2060, 290], size: 120, color: "#5ab8ff", period: 2600 }, // aquarium
  { at: [2192, 184], size: 34, color: "#ffd27a", period: 2000 },
  { at: [2312, 184], size: 34, color: "#ffd27a", period: 2200 },
  { at: [2432, 184], size: 34, color: "#ffd27a", period: 2100 },
  { at: [2552, 184], size: 34, color: "#ffd27a", period: 2300 },
];
