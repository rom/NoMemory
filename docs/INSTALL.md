# Installing NoMemory

NoMemory is one static file. Pictures, models, films and the client are inside it. There is no database and nothing else to install.

## Build it

You need Go 1.24 or later and `make`.

```bash
git clone https://github.com/rom/NoMemory.git && cd NoMemory
make build
./bin/nomemory
```

Open <http://localhost:8080>. The top list is kept in `./data`.

Always build with `CGO_ENABLED=0`, as `make` does. The sandbox has to confine every thread, which Go only supports in programs without C code. With cgo the game says so and stops, unless you add `-sandbox=false`.

The game runs on Linux, macOS and Windows. The built-in sandbox only exists on Linux.

## Let others on your network play

By default only your own computer can reach the game. To open it to phones, tablets and the TV:

```bash
./bin/nomemory -listen 0.0.0.0 -port 9000
```

## Install as a service (Linux with systemd)

```bash
make build
```
```bash
sudo scripts/install.sh
```

The script creates a user `nomemory` without login, puts the program in `/usr/local/bin`, writes `/etc/nomemory/config.json`, installs a locked-down systemd unit and loads the SELinux module or the AppArmor profile, whichever the system uses. It can be run again to update. `sudo scripts/install.sh --uninstall` removes everything except the configuration and the top list.

| What | Where |
|---|---|
| Configuration | `/etc/nomemory/config.json` |
| Certificates | `/etc/nomemory/tls/` |
| Top list | `/var/lib/nomemory/` |
| Log | `journalctl -u nomemory` |

After changing the configuration: `sudo systemctl restart nomemory`.

**Another port:** set `"port"` in the configuration, and `SocketBindAllow=tcp:<port>` in the unit (`sudo systemctl edit nomemory`). With SELinux, also run `sudo deploy/selinux/build.sh <port>`.

**Ports below 1024 (80, 443):** the unit gives away every privilege, so allow this one with `sudo systemctl edit nomemory`:

```ini
[Service]
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE
PrivateUsers=no
```

The game drops the privilege as soon as it has the port.

## HTTPS

### Your own certificate (home network)

```bash
scripts/gen-selfsigned.sh -n memory.local -n localhost -i 192.168.1.20 -i 127.0.0.1
```
```bash
./bin/nomemory -listen 0.0.0.0 -port 8443 -tls-cert tls/fullchain.pem -tls-key tls/privkey.pem
```

The script makes a small certificate authority of your own. Import `tls/ca.pem` into the browser or the phone once and the warnings disappear. Running the script again renews the certificate and keeps the authority. Keep `tls/ca.key` to yourself.

### Let's Encrypt (public name)

The machine must be reachable on port 80 from the internet, and the name must point at it. Install `certbot` (or `acme.sh`), then:

```bash
sudo scripts/letsencrypt.sh -d memory.example.com -m you@example.com
```

Add `-s` to try it against the staging server first. The script prints the settings to put in the configuration. Renewals are automatic: the new certificate is copied into place and the game reads it without interrupting anyone.

To renew while the game itself holds port 80, set `"http-redirect-port": 80` and `"acme-webroot": "/var/www/acme"`, and run the script with `-w /var/www/acme`. For DNS challenges use `-p`, see `scripts/letsencrypt.sh -h`.

`kill -HUP` (or `systemctl reload nomemory`) reads the certificate again at any time.

## Behind a reverse proxy

Send everything to the game. Two things matter: the event stream must not be buffered, and the game should know which proxy to trust so that request limits count players and not the proxy.

```nginx
location / {
    proxy_pass http://127.0.0.1:8080;
    proxy_http_version 1.1;
    proxy_buffering off;
    proxy_read_timeout 1h;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
}
```
```bash
nomemory -trusted-proxies 127.0.0.1/32,::1/128
```

## In the arcade launcher

See [ARCADE.md](ARCADE.md).
