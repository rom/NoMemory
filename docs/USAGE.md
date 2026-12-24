# Using NoMemory

The game explains itself: **Help** in the menu covers the rules, variants, points and characters, in English and Swedish. This page is about running and configuring it. For players, a short summary comes first.

## Playing

| Way to play | |
|---|---|
| Play alone | Clear the table. Up to three stars. |
| Against the computer | One to three opponents out of six characters. They only know what they have seen. |
| Together here | Two to six players take turns at one screen. |
| Against others online | Start a table, share the four-letter code or the link. |
| The Tour of Forgetting | 35 levels in seven places, with a boss in each. |
| Demo | The computer plays itself. Starts by itself when nobody touches the menu. |

| Difficulty | Cards | Look first | Points |
|---|---|---|---|
| Super easy | 12 | 5 s | × 0.5 |
| Easy | 16 | 4 s | × 0.75 |
| Normal | 24 | 3 s | × 1 |
| Hard | 36 | – | × 1.5 |
| Super hard | 48 | – | × 2 |
| Insane | 60 | – | × 3 |

Rulesets: Classic, Polite, Triplets, Words, Evil twins, Restless cards, Lives, Sprint, Chaos, and **Your own rules**, where you set each rule yourself.

### Keys

| Key | |
|---|---|
| Arrows | Move |
| Space, Enter | Turn the card |
| H | Hint |
| V | Switch between 2D and 3D |
| S | Sound on or off |
| Esc, P | Pause |
| F | Full screen |

All keys can be changed under **Settings**. So can the time all cards are shown when a round starts, from 3 to 60 seconds. **Automatic** is 10, 8 or 6 seconds on the three easiest difficulties. The harder ones never show the cards. A game controller works too.

## Configuration

Every setting can be given in three ways. The first one found wins:

1. a flag: `-port 9000`
2. a variable: `NOMEMORY_PORT=9000`
3. a key in a JSON file: `"port": 9000`, read with `-config file` or `NOMEMORY_CONFIG`

`configs/example.json` holds every setting with its default. `nomemory -print-config` shows what is in effect, and `-check-config` tells whether it is valid. Unknown names in the file are errors, so typing mistakes do not go unnoticed.

### Network

| Setting | Default | |
|---|---|---|
| `listen` | `127.0.0.1` | Address. `0.0.0.0` or `::` for the whole network. |
| `port` | `8080` | `0` picks a free port. |
| `tls-cert`, `tls-key` | | Turn on HTTPS. |
| `http-redirect-port` | `0` | Also listen here and send visitors to HTTPS. |
| `acme-webroot` | | Directory for Let's Encrypt challenges. |
| `hsts` | `false` | Only with a publicly trusted certificate. |
| `trusted-proxies` | | Proxies whose `X-Forwarded-For` is believed. |
| `frame-ancestors` | `'self'` | Who may show the game in a frame. |

### The game

| Setting | Default | |
|---|---|---|
| `default-lang` | | `en` or `sv`, for browsers that prefer neither. Empty means English. |
| `default-view` | `2d` | `2d` or `3d` |
| `default-difficulty` | `normal` | |
| `default-ruleset` | `classic` | |
| `default-series` | `kids` | `kids`, `grownup` or `mix` |
| `default-scene` | | Empty is a surprise. |
| `default-theme` | `candy` | `candy`, `night`, `forest`, `mono` or `contrast` |
| `demo-after` | `90` | Idle seconds before the demo. `0` turns it off. |
| `kiosk` | `false` | For public screens: always returns to the demo. |
| `online` | `true` | Games between browsers. |
| `turn-time` | `45` | Seconds per turn online. `0` is no limit. |

These are what a new player starts with. Whatever the player changes is remembered in the browser.

### Limits, storage and logs

| Setting | Default | |
|---|---|---|
| `data-dir` | `data` | Top list. Empty keeps it in memory only. |
| `scores-kept` | `10` | Length of the list for each difficulty. |
| `max-rooms`, `max-streams` | `500`, `2000` | |
| `room-idle` | `30m` | Forgotten games are cleared after this. |
| `rate-limit`, `rate-burst` | `25`, `80` | API requests per second and address. |
| `log-level`, `log-json` | `info`, `false` | |
| `shutdown-timeout` | `3s` | |

### Sandbox

`sandbox`, `landlock`, `seccomp`, `drop-caps`, `sandbox-strict`, `user`, `group`: see [SECURITY.md](SECURITY.md).

### Examples

A tablet in a kindergarten, in Swedish:

```bash
nomemory -default-lang sv -default-series kids -default-difficulty supereasy
```

A big screen in a waiting room:

```bash
nomemory -kiosk -default-view 3d -default-series grownup -online=false
```

## Slow computer?

The game picks the detail level itself. If 3D stutters, choose a lower quality in **Settings**, or play in 2D, which looks just as nice and runs on anything. **Calm** turns off most movement.
