#!/usr/bin/env bash
# Build the server image and install the `live-translate` command.
set -euo pipefail
cd "$(dirname "$0")"

echo "==> Building image whisperlive-openvino:latest ..."
docker build -f Dockerfile.openvino -t whisperlive-openvino:latest .

echo "==> Installing 'live-translate' to ~/bin ..."
mkdir -p "$HOME/bin"
install -m 755 bin/live-translate "$HOME/bin/live-translate"

echo
echo "Done."
echo "  Start:   live-translate start"
echo "  Stop:    live-translate stop"
echo "  Status:  live-translate status"
echo
echo "(If 'live-translate' isn't found, add ~/bin to your PATH.)"
