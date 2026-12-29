#!/bin/sh
# Builds the image and runs all checkers on all sets, without a network.
#   ./run.sh           answers and speed
#   ./run.sh answers   answers only
#   ./run.sh speed     speed, and the time and memory of single files
#   UACHECK=/path/to/uacheck ./run.sh   tests another build of uacheck
set -eu
cd "$(dirname "$0")"
docker build -q -t uacheck-bench -f docker/Dockerfile . >/dev/null
mkdir -p out
uacheck=${UACHECK:+-v $UACHECK:/opt/tools/uacheck/uacheck_v0.4.0_linux_amd64/uacheck:ro}
box() {
  docker run --rm --network none --read-only --tmpfs /tmp:exec --cap-drop ALL --security-opt no-new-privileges \
    --user "$(id -u):$(id -g)" -e HOME=/tmp \
    --memory 16g --pids-limit 2000 -v "$PWD/files:/files:ro" -v "$PWD/out:/out" $uacheck uacheck-bench python3 -m bench.run "$@"
}
if [ "${1:-all}" = speed ]; then
  box answers real
else
  box answers conformance reference mutants uacheck-own real
fi
[ "${1:-all}" = answers ] || box speed real
