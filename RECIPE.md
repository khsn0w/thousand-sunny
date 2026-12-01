# World of One Piece

A One Piece layout for Herdr. Every coding agent is a pirate crew: its ship sails an isometric
pixel-art sea (Sabaody, the Red Line with Mary Geoise, a Marine base, Ohara, Kuraigana, Skypiea) and
its captain hangs on a wanted poster on the board. Ships sail where the work is: battles in the open
sea while editing, Ohara's library while reading, cannon practice at Kuraigana for tests, Sabaody
when idle. To cross the Red Line they coat in a bubble and dive past Fishman Island. Unofficial,
non-commercial fan project, forked from World of Codecraft (kevinpardo/world-of-codecraft).

![World of One Piece](preview.png)

## What you see

Top to bottom, on a dark navy canvas (`#0a1120`, panels `#101a2c`, lines `#22324d`, gold accent
`#f2c25a`, text Geist, titles Alfa Slab One):

- **Header** (48px): a Jolly Roger and "ONE PIECE" in yellow slab lettering; a pill with the
  captains' round faces and "N pirate crews"; a pill "island › voyage" (space › tab); a red
  "<captain> is waiting" alert when an agent is blocked; an "Immersion" / "Workshop" button.
- **Left column** (262px): the **bounty board**. One heading per island (space) with its crew count;
  under it, one wanted poster per agent (116×164, two per row, centred): "WANTED", the captain,
  "DEAD OR ALIVE", the full name, the bounty in ฿ and "MARINE". Tabs without an agent are small
  chips. "+ Voyage" and "+ Island" buttons at the bottom.
- **Terminals** (rest of the width), framed by 8px rails; each pane has a header with the captain's
  round bust, crew name, program, state dot and the pane buttons (split right, split down, zoom,
  close).
- **The sea** (bottom strip, 400px): the map, 3000×400 logical px, scrolled with drag or the wheel;
  the last four log lines top-left ("[Open sea] Luffy, Straw Hat Pirates (Claude Code) sets sail …");
  on the left of the strip, under the board, the **sea chart** (minimap, click to move the camera)
  and an "Animations on/off" toggle.

Days and nights follow the clock (night tiles, lit windows, a lighthouse glow). English or French,
from the system language.

## How it behaves

- **Crews**: each agent gets a crew while free ones remain: Straw Hats (Thousand Sunny), Shanks
  (Red Force), Big Mom, Kaido, Blackbeard, Whitebeard, Law (Polar Tang), Kid, Buggy, Mihawk.
  Plain shells are Marine patrol ships. Assignments persist (shared `sunny.crew`).
- **States**: working = the ship sails to the open sea (or the scene's island) and plays its
  scene; blocked = red `!` flashing over the ship, red ring, "Captain!" bubble, a red "NEEDS YOU!"
  stamp on the poster, the header alert; done = gold `?` and halo, "REPORT!" stamp; idle = at
  anchor round Sabaody, "resting" ribbon.
- **Scenes** (with the activity hook): reading and searching at Ohara; editing and commands are a
  battle with a Sea King, a Kraken or a Marine warship, one cannon hit per successful edit (an
  Admiral's flagship after 3+ failed tools); tests are cannon practice at a buoy off Kuraigana;
  compacting rests on Skypiea's clouds; a commit is logged, a push sends a News Coo flying; one
  small companion per running subagent. Bounties grow by ฿1,000,000 per successful edit.
- **Sailing**: courses go round every island (never behind one), with rounded turns; ships keep
  apart (re-route, wait, or take another berth). Crossing the Red Line: sail to the dive point,
  a bubble forms, the ship sinks and fades, travels unseen, rises on the other side and the bubble
  pops; the log says "[Fishman Island] … coats the ship and dives under the Red Line".
- **Sea life** (Animations on): a merchant ship by day, a Marine patrol with a lantern by night,
  gulls, leaping fish, a whale at dawn and dusk.
- **Clicks**: a poster or a ship focuses that agent; an island heading selects the space; a chip
  selects the tab; the minimap moves the camera; a pane header button splits, zooms or closes.
- **Keys** (`mods/thousand-sunny/KEYS.json`): `ctrl-shift-i` immersive mode (the sea fills the
  right side, the terminal goes below, the sea chart moves under the board), `ctrl-shift-j` toggles
  the sea, `ctrl-shift-b` toggles the board.

## Built from

- `layouts/Thousand-Sunny.json`: root column `fronton` (block, 48px) / row `bourg`
  [`gauche` column 262px: `tableau` (weight 1) + `commande` (130px, hidden)] [`droite` column:
  `place-immersion` (hidden) + `arene` column with four `rail` blocks of 8px round `main`] /
  `place` (block, 400px). Pane headers use the mod with role `pane`. Theme `Thousand-Sunny`
  (`themes/Thousand-Sunny.json`), font JetBrains Mono, UI font Geist, no titlebar.
- One mod, `mods/thousand-sunny`, with `props.role`: `fronton`, `tableau`, `commande`, `place`,
  `pane`, `rail`; `props.demo` swaps in fake crews for screenshots.
- `herdr` functions: `agents`, `spaces`, `panes`, `focused`, `layout`, `shared` / `setShared`,
  `run` (`agent.focus`, `agent.next`, `space.select`, `tab.select`, `tab.new`, `space.new`,
  `pane.split`, `pane.zoom`, `pane.close`, `layout.show` / `hide` / `resize`), `nextCommand`
  (`thousand-sunny.mode`), `readTextFile`, `exec`, `home`.
- Navigation: `nav.js` (A* on a baked water map `nav-data.js`, line-of-sight straightening, rounded
  corners, the underwater crossing), `flotte.js` (prioritised planning so ships never meet).
- Art: all drawn by code in `tools/` (voxel engine from World of Codecraft): baked map tiles, ship
  and foe sprites, captain busts, poster paper. Fonts are OFL. Optional: your own poster images in
  `mods/thousand-sunny/art/posters/` (none ship), listed by `tools/install.sh`.
- Optional integrations: a Claude Code hook (`integrations/claude-code/sunny-activity.py`) and an
  OpenCode plugin, which write `~/.local/state/thousand-sunny/<terminal>.json`.

## Watch out

- **Runs a program**: once per start, `sh -c` reads the system language (`defaults read -g
  AppleLanguages`, else `$LANG`; `$SUNNY_LANG` overrides).
- **Reads outside its folder**: `~/.local/state/thousand-sunny/` (the hook's activity files) and
  its own `art/posters/index.json` through the Herdr home path. No network calls.
- **Install with `tools/install.sh`**, not by copying folders alone: the layout needs the theme in
  `themes/`, and the script copies real files (Herdr loads images only from real paths in its home).
  `--integrations` links the hook and registers it in `~/.claude/settings.json` (backed up first);
  `--remove-integrations` takes it out.
- Without the hook, ships only move between the open sea (working) and Sabaody (idle).
- The map is 3000×400; the immersive view paints extra sea above and below, but a very tall window
  shows plain colour past it.
- With many ships leaving at once a ship may wait up to 15 s before sailing; rarely two pass close.

## Done when

- `herdr-app check` passes on the mod, and `layout.switch {"name":"Thousand-Sunny"}` shows the
  header, the board with one poster per agent, the terminals and the sea.
- Each running agent has its own crew's ship on the map and its poster on the board; clicking
  either focuses it.
- A blocked agent flashes `!` on its ship, stamps "NEEDS YOU!" on its poster and shows the header
  alert; a finished one shows `?` and "REPORT!".
- An agent going idle sails back to Sabaody round the islands, diving under the Red Line in a
  bubble when coming from the east.
- `ctrl-shift-i` swaps to immersive mode and back.
- `node tools/test-fleet.mjs` reports no fleet where ships come too close, or very few.
