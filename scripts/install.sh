#!/usr/bin/env bash
# Installs NoMemory as a hardened systemd service.
# Adapted from github.com/rom/arcadelauncher (GPL-3.0).
#
# Usage: sudo scripts/install.sh [-b BINARY]     (default: ./bin/nomemory, see 'make build')
#        sudo scripts/install.sh --uninstall
#
#   * creates the system user "nomemory"
#   * installs /usr/local/bin/nomemory (one static file with everything in it)
#   * creates /etc/nomemory/config.json if absent, data in /var/lib/nomemory
#   * installs deploy/systemd/* (service + certificate reload)
#   * loads the SELinux module or the AppArmor profile, whichever the system uses
#   * enables and starts nomemory.service
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
units=(nomemory.service nomemory-certs-reload.path nomemory-certs-reload.service)
bin=$root/bin/nomemory remove=0
if [ "${1:-}" = "--uninstall" ]; then remove=1; shift; fi
while getopts "b:h" o; do case "$o" in b) bin=$OPTARG ;; *) sed -n '2,14p' "$0"; exit 1 ;; esac; done
[ "$(id -u)" -eq 0 ] || { echo "run as root (sudo)" >&2; exit 1; }

if [ "$remove" -eq 1 ]; then
  systemctl disable --now nomemory.service nomemory-certs-reload.path 2>/dev/null || true
  for u in "${units[@]}"; do rm -f "/etc/systemd/system/$u"; done
  systemctl daemon-reload
  rm -f /usr/local/bin/nomemory; rm -rf /usr/local/share/doc/nomemory
  if command -v semodule >/dev/null; then semodule -r nomemory 2>/dev/null || true; fi
  if [ -f /etc/apparmor.d/usr.local.bin.nomemory ]; then
    apparmor_parser -R /etc/apparmor.d/usr.local.bin.nomemory 2>/dev/null || true
    rm -f /etc/apparmor.d/usr.local.bin.nomemory
  fi
  echo "Uninstalled. Configuration (/etc/nomemory) and data (/var/lib/nomemory) were kept."
  exit 0
fi

[ -x "$bin" ] || { echo "$bin not found; run 'make build' first" >&2; exit 1; }
if ! id nomemory >/dev/null 2>&1; then
  useradd --system --user-group --no-create-home --home-dir /var/lib/nomemory \
    --shell "$(command -v nologin || echo /bin/false)" --comment "NoMemory game" nomemory
  echo "created system user nomemory"
fi
install -o root -g root -m 0755 "$bin" /usr/local/bin/nomemory.new
mv -f /usr/local/bin/nomemory.new /usr/local/bin/nomemory
install -d -m 0755 /usr/local/share/doc/nomemory
install -m 0644 "$root"/docs/*.md /usr/local/share/doc/nomemory/
install -d -o root -g nomemory -m 0750 /etc/nomemory /etc/nomemory/tls
install -d -o nomemory -g nomemory -m 0700 /var/lib/nomemory
for f in /etc/nomemory/tls/*.pem; do if [ -e "$f" ]; then chown root:nomemory "$f"; chmod 0640 "$f"; fi; done
if [ ! -f /etc/nomemory/config.json ]; then
  install -o root -g nomemory -m 0640 "$root/configs/service.json" /etc/nomemory/config.json
  echo "created /etc/nomemory/config.json"
fi
/usr/local/bin/nomemory -config /etc/nomemory/config.json -check-config
for u in "${units[@]}"; do install -m 0644 "$root/deploy/systemd/$u" "/etc/systemd/system/$u"; done

if command -v selinuxenabled >/dev/null && selinuxenabled; then
  if [ -f /usr/share/selinux/devel/Makefile ]; then "$root/deploy/selinux/build.sh"
  else echo "SELinux is on but selinux-policy-devel is missing; the game runs without its own SELinux domain." >&2; fi
elif [ -d /sys/kernel/security/apparmor ] && command -v apparmor_parser >/dev/null; then
  install -m 0644 "$root/deploy/apparmor/usr.local.bin.nomemory" /etc/apparmor.d/usr.local.bin.nomemory
  apparmor_parser -r /etc/apparmor.d/usr.local.bin.nomemory
  echo "AppArmor profile loaded"
fi
systemctl daemon-reload
systemctl enable nomemory.service
systemctl restart nomemory.service
if [ -f /etc/nomemory/tls/fullchain.pem ]; then systemctl enable --now nomemory-certs-reload.path; fi
systemctl --no-pager status nomemory.service | head -5 || true
cat <<MSG

Installed: http://localhost:8080
  * settings: /etc/nomemory/config.json, then: systemctl restart nomemory
  * security report: systemd-analyze security nomemory.service
  * logs: journalctl -u nomemory -f
MSG
