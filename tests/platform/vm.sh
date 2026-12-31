#!/bin/sh
# Boot unmodified distribution kernels with hardware acceleration on a
# single-use Linux runner. No host mounts, SSH keys or guest login required.
set -eu
test "${RUNNER_ENVIRONMENT:-}" = github-hosted
test "$(uname -m)" = x86_64
test -c /dev/kvm
case "$1" in
  arch)
    image=https://geo.mirror.pkgbuild.com/images/v20261215.640028/Arch-Linux-x86_64-cloudimg-20261215.640028.qcow2
    digest=3de1de012f79d1a1f7b06be245563f37074f02502361016419e3dcb35e64cb29
    ;;
  fedora)
    image=https://dl.fedoraproject.org/pub/fedora/linux/releases/44/Cloud/x86_64/images/Fedora-Cloud-Base-Generic-44-1.7.x86_64.qcow2
    digest=28680fe5b371a5a82ebf43a31926e086a168e59949d03969c5093e7071f90b7f
    ;;
  *) exit 2 ;;
esac
work=$(mktemp -d)
git archive -o "$work/source.tar" HEAD
cp tests/platform/guest.sh "$work/user-data"
cd "$work"
printf 'instance-id: apogee-%s\nlocal-hostname: apogee\n' "$1" > meta-data
genisoimage -quiet -output seed.iso -volid cidata -joliet -rock user-data meta-data source.tar
curl --proto '=https' --proto-redir '=https' --retry 3 -fsSL "$image" -o guest.qcow2
echo "$digest  guest.qcow2" | sha256sum -c -
qemu-img resize -f qcow2 guest.qcow2 +10G
if [ ! -w /dev/kvm ]; then sudo setfacl -m "u:$(id -un):rw" /dev/kvm; fi
# Port 0 includes system logs. Keep it private and show only the installer on port 1.
timeout 18m qemu-system-x86_64 -accel kvm -cpu host -smp 2 -m 4096 \
  -smbios type=1,product=apogee-install-test \
  -display none -monitor none -serial file:boot.log -serial file:test.log -no-reboot \
  -drive file=guest.qcow2,format=qcow2,if=virtio \
  -drive file=seed.iso,format=raw,readonly=on,if=virtio \
  -nic user,model=virtio-net-pci &
vm=$!
for _ in $(seq 1 36); do
  if [ -s test.log ] || ! kill -0 "$vm" 2>/dev/null; then break; fi
  sleep 5
done
if [ ! -s test.log ]; then
  echo "No test output after guest boot." >&2
  grep -Eo "Linux version [^ ]+|Kernel panic|cloud-init[^ ]*.*failed to run module [a-zA-Z_-]+" boot.log | head -5
  exit 1
fi
head -1 test.log
wait "$vm" || echo 'Guest timed out or stopped unexpectedly.' >&2
tr -d '\r' < test.log > result
tail -50 result
grep -qx "APOGEE_PLATFORM_OK $1" result
