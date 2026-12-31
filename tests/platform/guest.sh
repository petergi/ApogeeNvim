#!/bin/sh
# NoCloud user-data. Send only this test's log to the second serial port.
set -eu
# Refuse to install packages or schedule shutdown outside our own test VM.
test "$(cat /sys/class/dmi/id/product_name)" = apogee-install-test
test "$(id -u)" -eq 0
test "$(systemd-detect-virt)" = kvm || test "$(systemd-detect-virt)" = qemu
test -b /dev/disk/by-label/cidata
test -c /dev/ttyS1
exec >/dev/ttyS1 2>&1
trap 'systemctl poweroff --no-block' EXIT
mkdir -p /mnt/seed /opt/apogee
mount -o ro /dev/disk/by-label/cidata /mnt/seed
# shellcheck source=/dev/null
. /etc/os-release
echo "Booted $PRETTY_NAME"
case "$ID" in
  arch) pacman -Syu --noconfirm --needed python tar ;;
  fedora) dnf install -y python3 tar ;;
  *) exit 1 ;;
esac
tar xf /mnt/seed/source.tar -C /opt/apogee
cd /opt/apogee
touch /run/apogee-test
sh tests/platform/install.sh "$ID"
echo "APOGEE_PLATFORM_OK $ID"
