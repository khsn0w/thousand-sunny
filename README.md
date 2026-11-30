# Thousand Sunny

A One Piece layout for [Herdr](https://herdr.dev). Each coding agent is a pirate crew sailing the Grand
Line, its ship drawn on an isometric pixel-art sea map, its captain on a wanted poster.

![The sea map by day](docs/map-day.png)
![The sea map by night](docs/map-night.png)

- **Every agent is a crew.** The Straw Hats on the Thousand Sunny, Shanks on the Red Force, Big Mom,
  Kaido, Blackbeard, Whitebeard, Law's Polar Tang, Kid, Buggy and Mihawk's coffin boat. Each agent gets its
  own crew while free ones remain. Plain shells are Marine patrol ships guarding the Red Line.
- **The map shows what each crew is doing.** A crew that needs you flashes a red `!`, one that has
  finished shows a gold `?`. Idle crews lie at anchor at Sabaody.
- **With the Claude Code hook, ships act out the work.** Reading and searching: they sail to Ohara's
  library tree. Editing or running commands: they fight a Sea King, a Kraken or a Marine warship in the
  open sea, one cannon hit per successful edit; a task full of failures brings an Admiral's flagship.
  Tests are cannon practice at a buoy off Kuraigana, compaction is a rest on Skypiea's clouds, a commit
  is logged, a push sends a News Coo flying, and each subagent is a small companion.
- **Ships sail round the islands and keep clear of each other.** To cross the Red Line they do as in
  the story: coated in a bubble, they dive past Fishman Island and rise on the other side.
- **The sea lives on its own.** A merchant ship sails by day, a Marine patrol with a lantern by night,
  gulls circle the islands, fish leap, and a whale surfaces at dawn.
- **The board pins a wanted poster per agent**, grouped by island (space). Drop your own poster images in
  `mods/thousand-sunny/art/posters/` (see its README; none ship with the repo) and the board uses them, as in
  the screenshot. Without them it draws its own poster with the captain as a voxel bust, and the bounty grows by
  ฿1,000,000 per successful edit.
- **Immersive mode** (header button or ctrl-shift-i) swaps the map and the terminal.
- **Days and nights** follow your clock. French or English, picked from your system language.

| Wanted board | Crews at sea |
|---|---|
| ![Wanted posters](docs/board.png) | ![Crews at sea](docs/sea.png) |

## Install

```sh
git clone https://github.com/khsn0w/thousand-sunny
cd thousand-sunny
tools/install.sh                  # copies the layout, theme and mod into ~/.config/herdr-app
herdr-app do layout.switch '{"name":"Thousand-Sunny"}'
```

Then merge `mods/thousand-sunny/KEYS.json` into your `keys.json`: `ctrl-shift-i` switches the immersive
mode, `ctrl-shift-j` toggles the map and `ctrl-shift-b` toggles the board. Run `tools/install.sh` again
after a `git pull`: it installs real files, since Herdr loads images only from real files in its home.

### Activity scenes (optional)

The scenes need each agent to say what it is doing. `tools/install.sh --integrations` links a Claude Code
hook (`~/.claude/hooks/sunny-activity.py`) and an OpenCode plugin. Register the hook in
`~/.claude/settings.json` for `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure`,
`PreCompact`, `SubagentStart`, `SubagentStop`, `Stop`, `SessionStart` and `SessionEnd`, each as:

```json
{ "hooks": [{ "type": "command", "command": "python3 \"$HOME/.claude/hooks/sunny-activity.py\" 2>/dev/null || true", "timeout": 5 }] }
```

The hook answers `{"async": true}` at once, never slows Claude down, and does nothing outside Herdr. It
writes to `~/.local/state/thousand-sunny/`. The mod makes no network calls.

## Rebuilding the art

All of the map, ships, foes, captains and interface are drawn by code:

```sh
python3 -m venv tools/.venv && tools/.venv/bin/pip install numpy scipy pillow
tools/build_art.sh                # about 40 seconds
```

- `tools/ui.py`: rope frames, planks, wanted posters, the title lettering.
- `tools/village-art/`: World of Codecraft's voxel engine. `islands.py` models the Red Line and the
  islands, `sea.py` paints the sea and bakes the map, `ships.py` the ships, `foes.py` the foes and sea life.
- `tools/art/crew.py`: the captains' portraits.

## Credits

Forked from [World of Codecraft](https://github.com/kevinpardo/world-of-codecraft) by Kevin Pardo (MIT):
its Herdr mod, scene engine and voxel art engine. Fonts: Cinzel, Alegreya Sans, Jacquard 24 and Jersey 15
(SIL Open Font License).

**Unofficial, non-commercial fan project.** One Piece, its characters, ships and places belong to Eiichiro
Oda, Shueisha and Toei Animation. This project is not affiliated with or endorsed by them.
