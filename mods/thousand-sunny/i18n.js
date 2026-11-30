// Thousand Sunny: French and English, picked automatically.
// The language is detected once per start from the system (SUNNY_LANG if set, else macOS
// AppleLanguages, else LC_ALL / LC_MESSAGES / LANG): French when it starts with "fr", English
// otherwise. It is shared with every copy of the mod (shared "sunny.lang"), so the header, the board,
// the pane headers and the village all speak the same language. Force it with SUNNY_LANG=fr|en in the
// environment Herdr starts from, or with "lang": "fr" | "en" in a block's props.

import { exec, shared, setShared, props } from "herdr";

const KEY = "sunny.lang";
let asked = false;

/** "fr" or "en". */
export function lang() {
  const p = props()?.lang;
  if (p === "fr" || p === "en") return p;
  return shared(KEY) === "fr" ? "fr" : "en";
}

/** Detects the system language once per start (call it from init). */
export function detectLang(cx) {
  if (asked) return;
  asked = true;
  cx.spawn(async () => {
    try {
      const r = await exec("sh", ["-c",
        'if [ -n "$SUNNY_LANG" ]; then echo "$SUNNY_LANG"; exit; fi; ' +
        '(defaults read -g AppleLanguages 2>/dev/null | sed -n 2p | tr -d " \\"(),"); ' +
        'echo "${LC_ALL:-${LC_MESSAGES:-$LANG}}"']);
      const first = (r.stdout ?? "").split("\n").map((s) => s.trim()).find(Boolean) ?? "";
      const l = /^fr/i.test(first) ? "fr" : "en";
      if (shared(KEY) !== l) setShared(KEY, l);
    } catch {}
  });
}

/** Every visible string, by key. A function takes the values it needs. */
const S = {
  en: {
    village: "Thousand Sunny",
    villageOf: (v) => `aboard the ${v}`,
    pct: (n) => `${n}%`,
    // races and classes
    race: { elfe: "Elf", orque: "Orc", humain: "Human", "mort-vivant": "Undead", nain: "Dwarf" },
    cls: { mage: "mage", artificier: "artificer", guerrier: "warrior", pretre: "priest", rodeur: "ranger", voleur: "rogue" },
    hero: (race, cls) => `${race} ${cls}`,
    // states
    quest: {
      working: { mot: "Sailing", fr: "sets sail" },
      blocked: { mot: "Needs you!", fr: "calls for the captain" },
      done: { mot: "To report", fr: "is back from the voyage" },
      idle: { mot: "Resting", fr: "naps on the lawn deck" },
    },
    board: { blocked: "needs you", done: "to report", working: "sailing", idle: "resting" },
    hours: ["Midwatch", "Morning", "Forenoon", "Afternoon", "Dog watch", "Dog watch", "Evening"],
    days: "d",
    home: "Home",
    district: (n, name) => `Island ${n} · ${name}`,
    // header
    accountNone: (label, acc) => `${label}: no reading for Claude account ${acc}`,
    account: (acc) => `account ${acc}`,
    five: (p) => `5h: ${p}%`,
    quotaTip: (label, acc, rem, fair, five, fiveLeft, stale) =>
      `${label} = Claude account ${acc}\n${rem}% left this week (fair in ${fair})${five != null ? `\n5-hour window: ${five}% left${fiveLeft ? ` (${fiveLeft})` : ""}` : ""}${stale ? "\nReading older than 30 min" : ""}`,
    gold: "Gold", wood: "Wood",
    waitingMany: (n, blocked) => `${n} ${blocked ? "waiting" : "to report"}`,
    waitingOne: (name, blocked) => `${name} ${blocked ? "is waiting" : "is done"}`,
    waitingTip: (title, blocked) => `${title} ${blocked ? "awaits your orders, captain" : "is back from the voyage"} (click: go there)`,
    questTab: (name) => `Voyage: ${name}`,
    hourTip: (hour, night) => `${hour} (ship's watch) · ${night ? "night" : "day"}`,
    heroesAtWork: "crew at work",
    heroesTip: (busy, all) => `${busy} crew at work, ${all} agents aboard`,
    untilFair: "until the fair",
    fairTip: "The fair: the weekly reset of the Claude quotas",
    immersion: "Immersion", workshop: "Workshop",
    immersionTip: "Immersive mode: the ship fills the window, the terminal goes below (ctrl-shift-i)",
    workshopTip: "Back to the workshop: the terminal fills the window, the ship goes below (ctrl-shift-i)",
    // board
    questN: (n) => `Voyage #${n}`,
    questTip: (n, name, panes) => `Voyage ${n}: ${name}${panes > 1 ? ` (${panes} sessions)` : ""} (click: show it)`,
    goThere: "(click: go there)",
    sessions: (n) => `${n} ${n === 1 ? "session" : "sessions"}`,
    heroes: (n) => `${n} crew`,
    sessionsHere: (s) => `${s} on this island`,
    districts: "Wanted",
    newQuest: "Voyage", newQuestTip: "Set out on a new voyage (a new tab on this island)",
    newDistrict: "Island", newDistrictTip: "Chart a new island (a new space)",
    // command panel
    map: "Sea chart",
    selected: "Crew member",
    noUnit: "Nobody selected",
    clickHero: "Click a crew member on the ship",
    onGuard: "On watch",
    go: "Go", goTip: "Go to this crew member",
    next: "Next", nextTip: "Next crew member",
    animations: "Animations", yes: "on", no: "off",
    animOnTip: "Animations, scenes and enemies: on.\nClick: still images (saves CPU)",
    animOffTip: "Still images.\nClick: animate the ship (scenes, enemies)",
    // pane header
    scroll: "Log",
    splitR: "Split right", splitD: "Split down", zoom: "Zoom", close: "Close",
    // places
    building: { grange: "Barn and fields", tour: "Mage Tower", atelier: "Forge Workshop", hotel: "Town Hall", taverne: "Tavern", temple: "Temple of Dawn", caserne: "Barracks" },
    market: "Deck",
    campfire: "Lawn deck",
    gate: "Gangway",
    crier: "Lookout",
    recruit: { tour: "a mage (Claude)", atelier: "an artificer (Codex)", caserne: "a warrior (terminal)" },
    recruitTip: (name, what) => `${name}\nDouble-click: recruit ${what}`,
    mapTip: "Sea chart (click: move the view there)",
    // chronicle
    arrives: (title, prog) => `${title} (${prog}) comes aboard`,
    leaves: (title) => `${title} goes ashore`,
    hearYe: (n, b) => `Ahoy! ${n} crew aboard${b ? `, ${b} awaiting your orders` : ""}`,
    quoted: (s) => ` "${s}"`,
    unitTip: (title, prog, where, word) => `${title} · ${prog}\n${where}\n${word} (click: go there)`,
    onGuardTerm: "On watch (terminal)",
    help: ["Captain!", "Help!", "Orders?", "Over here!"],
    demoTabs: ["PR review", "tests", "migration", "docs", "rest", "map", "triage", "build", "refactor", "fix"],
    // scenes
    ouch: "Ouch!", sealed: "Logged!", sent: "News Coo away!", testsOk: "Tests passed!", testsKo: "Tests failing",
    // village life
    treasury: (p) => `Valbrume treasury: ${p}% of account A left this week`,
    fair: (t) => `The fair: reset in ${t}`,
  },
  fr: {
    village: "Thousand Sunny",
    villageOf: (v) => `à bord du ${v}`,
    pct: (n) => `${n} %`,
    race: { elfe: "elfe", orque: "orque", humain: "humain", "mort-vivant": "mort-vivant", nain: "nain" },
    cls: { mage: "mage", artificier: "artificier", guerrier: "soldat", pretre: "prêtre", rodeur: "rôdeur", voleur: "voleur" },
    hero: (race, cls) => `${cls} ${race}`,
    quest: {
      working: { mot: "En mer", fr: "met les voiles" },
      blocked: { mot: "Capitaine !", fr: "appelle le capitaine" },
      done: { mot: "Au rapport", fr: "revient de voyage" },
      idle: { mot: "Au repos", fr: "fait la sieste sur la pelouse" },
    },
    board: { blocked: "capitaine", done: "rapport", working: "en mer", idle: "repos" },
    hours: ["Minuit", "Matin", "Avant-midi", "Après-midi", "Petit quart", "Petit quart", "Soirée"],
    days: "j",
    home: "Logis",
    district: (n, name) => `Île ${n} · ${name}`,
    accountNone: (label, acc) => `${label} : pas de relevé du compte Claude ${acc}`,
    account: (acc) => `compte ${acc}`,
    five: (p) => `5 h : ${p} %`,
    quotaTip: (label, acc, rem, fair, five, fiveLeft, stale) =>
      `${label} = compte Claude ${acc}\nIl reste ${rem} % cette semaine (foire dans ${fair})${five != null ? `\nFenêtre 5 h : ${five} % restants${fiveLeft ? ` (${fiveLeft})` : ""}` : ""}${stale ? "\nRelevé de plus de 30 min" : ""}`,
    gold: "Or", wood: "Bois",
    waitingMany: (n, blocked) => `${n} ${blocked ? "attendent" : "au rapport"}`,
    waitingOne: (name, blocked) => `${name} ${blocked ? "attend" : "a fini"}`,
    waitingTip: (title, blocked) => `${title} ${blocked ? "attend tes ordres, capitaine" : "revient de voyage"} (clic : y aller)`,
    questTab: (name) => `Voyage : ${name}`,
    hourTip: (hour, night) => `${hour} (quart du bord) · ${night ? "nuit" : "jour"}`,
    heroesAtWork: "équipage à l'œuvre",
    heroesTip: (busy, all) => `${busy} à l'œuvre, ${all} agents à bord`,
    untilFair: "avant la foire",
    fairTip: "La foire : réinitialisation hebdomadaire des quotas Claude",
    immersion: "Immersion", workshop: "Atelier",
    immersionTip: "Mode immersif : le navire occupe la fenêtre, le terminal passe en bas (ctrl-shift-i)",
    workshopTip: "Retour à l'atelier : le terminal occupe la fenêtre, le navire passe en bas (ctrl-shift-i)",
    questN: (n) => `Voyage n° ${n}`,
    questTip: (n, name, panes) => `Voyage ${n} : ${name}${panes > 1 ? ` (${panes} sessions)` : ""} (clic : l'afficher)`,
    goThere: "(clic : y aller)",
    sessions: (n) => `${n} ${n === 1 ? "session" : "sessions"}`,
    heroes: (n) => `${n} à bord`,
    sessionsHere: (s) => `${s} sur cette île`,
    districts: "Avis de recherche",
    newQuest: "Voyage", newQuestTip: "Partir pour un nouveau voyage (nouvel onglet sur cette île)",
    newDistrict: "Île", newDistrictTip: "Cartographier une nouvelle île (nouvel espace)",
    map: "Carte marine",
    selected: "Membre d'équipage",
    noUnit: "Personne de choisi",
    clickHero: "Clic sur un membre d'équipage",
    onGuard: "De quart",
    go: "Aller", goTip: "Aller à ce membre d'équipage",
    next: "Suivant", nextTip: "Membre suivant",
    animations: "Animations", yes: "oui", no: "non",
    animOnTip: "Animations, scènes et ennemis : activés.\nClic : images fixes (économise le processeur)",
    animOffTip: "Images fixes.\nClic : animer le navire (scènes, ennemis)",
    scroll: "Journal",
    splitR: "Fendre à droite", splitD: "Fendre en bas", zoom: "Agrandir", close: "Fermer",
    building: { grange: "Grange et champs", tour: "Tour des mages", atelier: "Atelier-forge", hotel: "Hôtel de ville", taverne: "Taverne", temple: "Temple de l'Aube", caserne: "Caserne" },
    market: "Pont",
    campfire: "Pelouse",
    gate: "Passerelle",
    crier: "Vigie",
    recruit: { tour: "un mage (Claude)", atelier: "un artificier (Codex)", caserne: "un soldat (terminal)" },
    recruitTip: (name, what) => `${name}\nDouble-clic : recruter ${what}`,
    mapTip: "Carte marine (clic : y déplacer la vue)",
    arrives: (title, prog) => `${title} (${prog}) monte à bord`,
    leaves: (title) => `${title} descend à terre`,
    hearYe: (n, b) => `Ohé ! ${n} à bord${b ? `, ${b} attendent tes ordres` : ""}`,
    quoted: (s) => ` « ${s} »`,
    unitTip: (title, prog, where, word) => `${title} · ${prog}\n${where}\n${word} (clic : y aller)`,
    onGuardTerm: "De quart (terminal)",
    help: ["Capitaine !", "À l'aide !", "Tes ordres ?", "Par ici !"],
    demoTabs: ["revue PR", "tests", "migration", "doc", "repos", "carte", "tri", "build", "refonte", "correctif"],
    ouch: "Aïe !", sealed: "Consigné !", sent: "News Coo envolé !", testsOk: "Tests réussis !", testsKo: "Tests en échec",
    treasury: (p) => `Trésor de Valbrume : ${p} % du compte A cette semaine`,
    fair: (t) => `La foire : réinitialisation dans ${t}`,
  },
};

/** The string (or the function's result) for a key in the current language. */
export function t(key, ...args) {
  const v = S[lang()][key] ?? S.en[key];
  return typeof v === "function" ? v(...args) : v;
}

/** A live view of a table (race, cls, quest, board, building, recruit): `tbl("race").elfe`. */
export const tbl = (key) => new Proxy({}, { get: (_o, k) => (S[lang()][key] ?? S.en[key])?.[k] });
