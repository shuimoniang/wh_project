#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum -c migration/weights.sha256
for model in mace chgnet m3gnet; do
    case "$model" in
        mace) env=torch; dist=mace-torch; version=0.3.15; file=LICENSE.md; archived=MACE.md ;;
        chgnet) env=torch; dist=chgnet; version=0.3.8; file=LICENSE; archived=CHGNet.txt ;;
        m3gnet) env=tf; dist=m3gnet; version=0.2.4; file=LICENSE; archived=M3GNet.txt ;;
    esac
    python="../env-$env/bin/python"
    "$python" migration/check_weights.py "$model"
    "$python" - "$dist" "$version" "$file" "migration/licenses/$archived" <<'PY'
from importlib.metadata import distribution
from pathlib import Path
import sys

name, version, filename, archive = sys.argv[1:]
dist = distribution(name)
if dist.version != version:
    raise ValueError((name, dist.version, version))
license_file, = [f for f in dist.files if f.name == filename and ".dist-info/" in str(f)]
if Path(archive).read_bytes() != Path(dist.locate_file(license_file)).read_bytes():
    raise ValueError(archive)
print(name, dist.version, archive, "matched installed license")
PY
done
