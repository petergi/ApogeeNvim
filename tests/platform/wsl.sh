#!/bin/sh
# Called inside a newly installed Ubuntu distribution on a hosted Windows VM.
set -eu
uname -r | grep -iq 'microsoft.*WSL2'
export DEBIAN_FRONTEND=noninteractive
touch /run/apogee-test
mkdir /opt/apogee
tar xf apogee.tar -C /opt/apogee
cd /opt/apogee
apt-get update -qq
apt-get install -y --no-install-recommends ca-certificates curl python3
# Ubuntu 24.04 predates Neovim 0.13. Use the same verified build as checks.yml.
curl -fsSL --retry 3 -o /tmp/nvim.tar.gz https://github.com/neovim/neovim/releases/download/v0.13.0/nvim-linux-x86_64.tar.gz
echo 'c5729f72f4e1928b5a986237f6b9e0751471724734389c3d6110dab857a805a0  /tmp/nvim.tar.gz' | sha256sum -c -
tar -xzf /tmp/nvim.tar.gz -C /opt
export PATH=/opt/nvim-linux-x86_64/bin:/usr/local/bin:/usr/bin:/bin
./bin/install --preset minimal --dry-run | grep -F WSL2
sh tests/platform/install.sh wsl2
# Exercise the bundled Lyra picker and Orbit's filesystem guards on WSL2.
python3 -B -m unittest discover -s tests -p test_orbit.py -v
