# Security

A memory game should not be the way into your computer. The defences are layered, and each works without the others.

## The program

- One static binary without C code, only Go's standard library and `golang.org/x/sys`.
- The server holds the truth. A browser never receives the picture of a card that is face down, so looking at the network traffic does not help a cheat. Points are counted by the server.
- Seats are tied to random tokens of 128 bits. Input is size limited, names are cleaned, unknown JSON fields are refused.
- Limits on requests, games, streams and time, per address where it matters.
- A strict Content-Security-Policy, no cookies, no third parties, no tracking. Fonts and libraries come from the game itself.
- Requests that change something are refused when they come from another site.

## The built-in sandbox (Linux)

After opening the port, and before answering anyone, the program locks itself in:

| Mechanism | What is left |
|---|---|
| `no_new_privs` | Nothing it starts could gain privileges. |
| Capabilities | None, also in the bounding set. |
| Landlock | Reading its configuration and certificates, writing the data directory. Nothing else in the file system. No new ports and no outgoing connections, where the kernel supports it (ABI 4). |
| seccomp | A short list of system calls. Starting programs, tracing, mounting, loading modules and the like are refused. |
| Other | No core dumps, not dumpable, private file mode. |
| `-user` | When started as root, it opens the port and then becomes this user. |

The log shows what is active:

```
msg=sandbox landlock_abi=7 seccomp=true caps_dropped=true no_new_privs=true
```

On an older kernel the missing parts are skipped with a warning. With `-sandbox-strict` the game refuses to run instead. The installed service uses this.

Each part can be turned off to find a problem: `-landlock=false`, `-seccomp=false`, `-drop-caps=false`, or everything with `-sandbox=false`.

## The service

`deploy/systemd/nomemory.service` adds a layer from the outside: its own user, a read-only file system, no devices, no other processes in sight, no namespaces, no writable and executable memory, only the listed ports, nothing executable but the game, and limits on memory, tasks and processor time. Check it with:

```bash
systemd-analyze security nomemory.service
```

## SELinux and AppArmor

`scripts/install.sh` loads whichever the system uses.

- **SELinux** (`deploy/selinux`): the domain `nomemory_t` may read its configuration, write its data and listen on its port. The policy has `neverallow` rules against running programs and changing its own files. Building it needs `selinux-policy-devel`.
- **AppArmor** (`deploy/apparmor`): the same idea as a profile.

## On the open internet

Use HTTPS, put `"hsts": true` in the configuration when the certificate is public, and keep the program updated. If you only want games on one screen, `-online=false` turns off the shared tables.

Names on the top list are typed by players and shown to everyone who can reach the game. There is no word filter.
