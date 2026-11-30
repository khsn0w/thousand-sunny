// Where things are on the sea map (art/monde, 3000x400 logical px, baked by tools/village-art/sea.py).
// Hand-edited: where ships anchor at each island (keel points), the sea lanes they sail (a graph whose
// polylines share exact vertices where they meet), island hit boxes (tooltip, double-click to recruit)
// and the night glows.

import { t } from "./i18n.js";

/** Anchor points per island (first free wins). `mer` is the open-sea battle lane where crews work. */
export const SPOTS = {
  mer: [[1720, 250], [1840, 300], [1960, 245], [1760, 370], [1900, 375], [2050, 320], [1640, 300]], // open sea: editing, commands
  ohara: [[1300, 360], [1550, 365], [1580, 255], [1270, 250]], // reading, searching
  kuraigana: [[2150, 305], [2340, 320], [2420, 245], [2110, 230]], // tests
  skypiea: [[2600, 330], [2790, 335], [2880, 260], [2570, 250]], // compacting
  marine: [[990, 250], [1100, 265], [1180, 225], [900, 215]], // shells: Marine patrol on guard
};

/** Scouts sail to Ohara whatever their home. */
export const LISIERE = new Proxy({}, { get: () => SPOTS.ohara });

/** Sabaody: idle crews lie at anchor round the mangroves. FIRE is its centre (kept for the glow table). */
export const FIRE = [300, 290];
export const REST = [[180, 345], [280, 375], [380, 360], [130, 270], [410, 260], [210, 215], [90, 330], [340, 210]];

/** The sea lanes: one long lane, through the Red Line's sea gate, and short legs off it. */
export const PATHS = [
  [[60, 330], [300, 335], [470, 320], [640, 300], [800, 292], [960, 300], [1200, 320], [1650, 320], [2050, 320], [2500, 320], [2950, 320]],
];

const isle = (key, box) => ({ get nom() { return t("building")[key]; }, box });
/** Island hit boxes [x, y, w, h] and names (in the current language). */
export const BUILDINGS = {
  sabaody: isle("sabaody", [170, 60, 260, 230]),
  redline: isle("redline", [520, 0, 600, 240]),
  marine: isle("marine", [980, 40, 200, 150]),
  ohara: isle("ohara", [1340, 70, 320, 230]),
  kuraigana: isle("kuraigana", [2150, 70, 220, 170]),
  skypiea: isle("skypiea", [2590, 100, 250, 160]),
};
/** The open sea's name in the current language. */
export const market = () => t("market");

/** Chimney tops (smoke) and live glows [x, y, size, color, period] (night only unless always). */
export const SMOKE = [];
export const GLOWS = [
  { at: [1086, 78], size: 60, color: "#ffd27a", period: 2400 }, // Marine lighthouse
  { at: [1440, 160], size: 70, color: "#ffcf6a", period: 2800 }, // Ohara's windows
  { at: [2250, 120], size: 60, color: "#ffcf6a", period: 2600 }, // Kuraigana's castle
  { at: [2700, 150], size: 120, color: "#fff4c0", period: 3200, always: true }, // Skypiea's glow
  { at: [700, 40], size: 90, color: "#ffe28a", period: 3000 }, // Mary Geoise
];
