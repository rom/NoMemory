# NoMemory in the arcade launcher

NoMemory runs on its own, and as a game in [arcadelauncher](https://github.com/rom/arcadelauncher).

Add it to a checkout of the launcher:

```bash
deploy/arcade/add-to-arcade.py ../arcadelauncher
```

This writes the entry in `deploy/arcade/nomemory.json` to `configs/arcade.json` and copies the cover. Then build the games in the launcher as usual (`make games`), or copy `bin/nomemory` to `games/nomemory/`.

What works together:

- **Start.** The launcher chooses the port and the data directory and waits for `/healthz`.
- **Language.** The one chosen in the arcade is used in the game.
- **Exit.** The title, pause and result screens have a *Back to the arcade* button. Holding Esc works too. A short press on Esc pauses the game.
- **Boss key.** The game pauses and goes silent when the arcade hides it.
- **Scores.** The arcade shows the top list from `/api/scores?difficulty=all`, and offers its own hall of fame when a result is posted.
- **Controllers.** The launcher translates them to keys. The game's own controller support steps aside, so nothing happens twice.
- **Stop.** On SIGTERM the game ends open connections and exits well within the launcher's five seconds.

Both have their own sandbox, and the game's works inside the launcher's.
