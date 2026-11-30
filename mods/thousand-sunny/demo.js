// Demo islands and crews for screenshots (props.demo on a block): the board, the command panel and the
// header show these instead of the person's own spaces, tabs and agents. The village has its own demo
// heroes (place.js). Names are generic so a preview never shows anyone's projects.

const tab = (id, index, name, status, panes = 1, active = false) => ({ id, index, name, named: true, status, panes, active, settled: false });

export const DEMO_SPACES = [
  { id: "demo-ironhold", index: 1, name: "Water 7", named: true, machine: null, active: false,
    tabs: [tab("demo-t1", 1, "Fix the payments", "blocked"), tab("demo-t2", 2, "Refit the hull", "working")] },
  { id: "demo-elderwood", index: 2, name: "Dressrosa", named: true, machine: null, active: false,
    tabs: [tab("demo-t3", 1, "Chart the API", "done"), tab("demo-t4", 2, "Read the poneglyphs", "idle")] },
  { id: "demo-valbrume", index: 3, name: "Wano", named: true, machine: null, active: true,
    tabs: [tab("demo-t5", 1, "Find the One Piece", "working", 2, true), tab("demo-t6", 2, "Guard the gates", null)] },
];

const agent = (address, space, tabId, status, key, name, demoHero) => ({ address, space, tab: tabId, status, program: { key, name, shell: false }, title: name, seq: 0, demoHero });

export const DEMO_AGENTS = [
  agent("demo-a1", "demo-ironhold", "demo-t1", "blocked", "claude", "Claude Code", "law"),
  agent("demo-a2", "demo-ironhold", "demo-t2", "working", "codex", "Codex", "kid"),
  agent("demo-a3", "demo-elderwood", "demo-t3", "done", "opencode", "OpenCode", "shanks"),
  agent("demo-a4", "demo-elderwood", "demo-t4", "idle", "gemini", "Gemini", "bigmom"),
  agent("demo-a5", "demo-valbrume", "demo-t5", "working", "claude", "Claude Code", "luffy"),
  agent("demo-a6", "demo-valbrume", "demo-t5", "working", "codex", "Codex", "kaido"),
];

/** The unit the command panel shows in a demo. */
export const DEMO_SELECTED = { ...DEMO_AGENTS[4], tab_name: "Find the One Piece", space_name: "Wano" };

/** The chronicle shown in a demo (English; a demo is for screenshots). */
const m = (min) => Date.now() - min * 60_000;
export const DEMO_LOG = [
  { at: m(1), text: "[Open sea] Luffy, Straw Hat Pirates (Claude Code) sets sail \"Find the One Piece\"", kind: "working", address: null },
  { at: m(4), text: "[Open sea] Law, Heart Pirates (Claude Code) calls for the captain", kind: "blocked", address: null },
  { at: m(9), text: "[Ohara] Shanks, Red Hair Pirates (OpenCode) is back from the voyage \"Chart the API\"", kind: "done", address: null },
  { at: m(15), text: "[Sabaody] Big Mom, Big Mom Pirates (Gemini) lies at anchor", kind: "idle", address: null },
];
