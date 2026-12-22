#!/usr/bin/env bash
# Builds and installs the NoMemory SELinux policy module and labels the files.
# Needs selinux-policy-devel (Fedora/RHEL) or selinux-policy-dev (Debian).
#
# Usage: sudo deploy/selinux/build.sh [PORT]
#   PORT  only for ports other than 80, 443 and 8080
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v make >/dev/null || [ ! -f /usr/share/selinux/devel/Makefile ]; then
  echo "error: SELinux policy development files not found (install selinux-policy-devel)" >&2; exit 1
fi
make -f /usr/share/selinux/devel/Makefile nomemory.pp
semodule -i nomemory.pp
if [ -n "${1:-}" ]; then
  semanage port -a -t nomemory_port_t -p tcp "$1" 2>/dev/null || semanage port -m -t nomemory_port_t -p tcp "$1"
fi
for p in /usr/local/bin/nomemory /etc/nomemory /var/lib/nomemory /etc/systemd/system/nomemory.service; do
  if [ -e "$p" ]; then restorecon -RF "$p"; fi
done
echo "Installed. Check with:  semodule -l | grep nomemory ;  ps -eZ | grep nomemory_t"
