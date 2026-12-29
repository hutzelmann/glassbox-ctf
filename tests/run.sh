#!/bin/bash
# Build every image from this checkout and test it: the one command used locally and in CI.
#   tests/run.sh [build options, e.g. --no-cache]
# ENGINE picks podman (default) or docker. PREFIX names the images, so a run never
# overwrites the glassbox-* images you develop with.
set -euo pipefail
cd "$(dirname "$0")/.."
export ENGINE="${ENGINE:-podman}" PREFIX="${PREFIX:-glassbox-test}"

build() {   # <image> <folder> [family it builds on] [build options]
  local image=$1 dir=$2 base=$3
  shift 3
  echo "::group::Build $dir"
  "$ENGINE" build -t "$PREFIX-$image" ${base:+--build-arg BASE_IMAGE="$PREFIX-$base"} "$@" "$dir"
  echo "::endgroup::"
}

# Host architecture only and nothing pushed. Every image builds on this checkout's
# platform/, not on the published :latest.
build harness platform/harness "" "$@"
for family in php native; do
  build "$family" "platform/$family" harness "$@"
done
for dockerfile in challenges/*/*/Dockerfile; do
  dir=$(dirname "$dockerfile")
  family=$(sed -n 's/^ARG BASE_IMAGE=glassbox-//p' "$dockerfile")
  build "challenge-$(basename "$dir")" "$dir" "$family" "$@"
done

"$ENGINE" run --rm "$PREFIX-php" php --version
"$ENGINE" run --rm -v "$PWD/platform/native:/src:ro,z" "$PREFIX-native" bash /src/selftest.sh
python3 tests/run.py -v
