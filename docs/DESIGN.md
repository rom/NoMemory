# Design and architecture

```mermaid
flowchart LR
  subgraph Browser
    UI[Screens<br>Preact] --> Game[Game screen<br>event queue]
    Game --> B2[2D board<br>CSS 3D]
    Game --> B3[3D board<br>three.js]
    Game --> Au[Audio<br>Web Audio]
  end
  subgraph Server[One Go binary]
    HTTP[HTTP, limits, headers] --> Rooms[Rooms]
    Rooms --> Engine[Rules engine and bots]
    Rooms --> Scores[Top list]
    HTTP --> Files[Embedded client]
  end
  Game -- "POST act" --> HTTP
  Rooms -- "event stream" --> Game
```

## Decisions

**The server runs every game, also when you play alone.** A client that knows where the pairs are can be asked. The server sends the picture of a card only when it is turned up, and it counts the points. The same code then serves playing alone, together at one screen, against the computer and online.

**One game is one lock.** A room holds an engine, its seats and its listeners. The engine (`internal/game`) knows nothing about time or networks: it takes a move and returns events. The room (`internal/server/room.go`) owns the timers: how long cards are shown, when a bot moves, when a turn runs out. That makes the rules easy to test.

**Events, not only states.** Every message has the full public state and the list of events that led there. The client plays the events in order, waits for each animation, and ends up in the state. A client that joins late or loses the connection only needs the state.

**Server-sent events and POST** rather than WebSocket: they pass every proxy, the browser reconnects by itself, and Go's standard library is enough.

**No two games alike.** `deal.go` picks the categories first and then the pictures, with a random seed for every game. A room remembers what it has used, and those cards wait until the others have had their turn. Card back, place, music, characters' remarks and layout vary as well.

**No build step for the client.** The browser loads the modules in `web/js` as they are. Preact, htm and three.js are bundled once by `scripts/vendor.sh` and kept in the repository, so nothing is fetched from elsewhere when building or playing.

## The server

| Package | |
|---|---|
| `cmd/nomemory` | Starts, binds, enters the sandbox, stops |
| `internal/config` | Flags, variables and file as one list |
| `internal/game` | Cards, dealing, rules, bots, points, the tour |
| `internal/server` | HTTP, rooms, top list, limits |
| `internal/sandbox` | Landlock, seccomp, capabilities |
| `web` | The client, embedded in the binary |

### Interface

| | |
|---|---|
| `GET /api/meta` | Cards, rulesets, levels, defaults |
| `POST /api/rooms` | Start a table or a game |
| `GET /api/rooms` | Open tables |
| `POST /api/rooms/{id}/join` | Join by id or code |
| `GET /api/rooms/{id}/events?token=` | Event stream |
| `POST /api/rooms/{id}/act` | A move: flip, hint, pause, emote and so on |
| `GET`, `POST /api/scores` | Top list. The server knows the score already; the request only adds the name. |
| `GET /healthz` | Health |

### Computer players

A bot has a memory, not a copy of the table. Every card that is shown to everyone is noticed with some probability and forgotten with another. Then it plays like a person would: takes a pair it knows, otherwise turns an unknown card and looks for its partner in its memory. The six characters differ in these two numbers, in how often they mix up neighbouring cards, and in how long they think.

## The client

| File | |
|---|---|
| `main.js`, `screens.js`, `ui.js` | Routes and menus |
| `game.js` | Plays the events, results, films |
| `board2d.js`, `board3d.js` | The two views. Same interface, can be switched in the middle of a game |
| `actors.js` | Characters in 3D: rig, moods, fur |
| `faces.js` | Card backs, word cards, action cards, particles |
| `audio.js` | Music and effects, made in the browser |
| `keys.js` | Keyboard, controller, moving in menus |
| `i18n.js`, `help.js`, `lines.js` | All text, English and Swedish side by side |

**Music** is composed as it plays. Each place has its own key, tempo, instruments and chord progressions, and each level its own variation. There are no sound files.

**3D.** The surroundings are a panorama rendered from the same scene as the 2D background, so both views show the same place. The table, cards and characters are real geometry. The model of a found card rises from the table. Fur is drawn in layers of shells. The detail level follows the measured frame rate.

**Sizes.** Everything is measured in units that follow the screen, and the card grid is chosen to give the largest cards that fit. That covers phones, tablets and 4K televisions. The backgrounds are 2560 pixels wide.

**Accessibility.** The whole game can be played with the keyboard. Cards have names for screen readers. There is a high-contrast theme and a calm mode, and the system's own setting for reduced motion is respected.

### Adding a language

Add a third text to the entries in `i18n.js`, `help.js` and `lines.js`, to the names in `art/catalog.py`, and a flag in `ui.js`.

## The pictures

Every picture is a 3D model described in Python and rendered with Blender. Nothing is drawn by hand or taken from elsewhere.

| File in `art/` | |
|---|---|
| `kit.py` | Shapes, materials, light, camera |
| `cards.py`, `cards2.py`, `cards3.py` | The 216 cards |
| `characters.py` | The six characters and their moods |
| `scenes.py` | The seven places |
| `render_*.py`, `export.py`, `catalog.py` | Pictures, sprites, models, films, the list of names |

`make art` makes everything again. It needs Python with the `bpy` module, ImageMagick, ffmpeg, and `gltfpack` with its path in `GLTFPACK`. It takes hours on an ordinary computer. To add a card, write a function for it, name it in `catalog.py`, and render only that one: `python3 art/render_cards.py <name>`.

## Tests

```bash
make test
```

The engine is tested by playing every ruleset at every difficulty with one, two and four players, and checking that points, pairs and turns add up. The server tests play over real HTTP, also checking that hidden cards are never sent. The sandbox tests start a process and check that forbidden things fail.
