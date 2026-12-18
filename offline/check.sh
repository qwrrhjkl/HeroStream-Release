#!/bin/bash
set -eu
base=$(dirname "$(realpath "$0")")
rc=0
while read -r name version arch; do
  current=$(dpkg-query -W -f='${db:Status-Status} ${Version} ${Architecture}' "$name" 2>/dev/null || true)
  if [[ "$current" != "installed $version $arch" ]]; then
    echo "$name expected $version $arch found $current"
    rc=1
  fi
done < "$base/packages.tsv"
cd -- "${1:-/opt/StreamHub/runtime/ffmpeg/bin}"
sha256sum -c "$base/media.sha256" || rc=1
exit "$rc"
