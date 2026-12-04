#!/usr/bin/env bash
# Reproduces the Magic Caster Alternate Repeat benchmark (MC-04, #47).
#
# Clones LayerBench at a pinned commit into a scratch directory, copies benchmark.test.ts into its
# core package, runs it with vitest and writes results.json next to this script. LayerBench itself
# is not modified: the file is added to a throwaway checkout.
#
# Needs git, Node >= 22 and pnpm >= 11. Usage: scripts/alt-repeat-benchmark/run.sh [work-dir]
#
# The committed results.json is the default run (100k symbols). The sample-size check is
#   ALT_REPEAT_SAMPLE=500000 ALT_REPEAT_GROUPS=baseline,candidate,single \
#   ALT_REPEAT_OUT=scripts/alt-repeat-benchmark/results-500k.json scripts/alt-repeat-benchmark/run.sh
set -euo pipefail

LAYERBENCH_REPO="${LAYERBENCH_REPO:-https://github.com/rafaelromao/layerbench}"
LAYERBENCH_COMMIT="bf080e37100d96e2c3f17ef3e0337320bfd07306"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
work="${1:-$(mktemp -d)}"

if [ ! -d "$work/layerbench/.git" ]; then
  git clone --quiet "$LAYERBENCH_REPO" "$work/layerbench"
fi
git -C "$work/layerbench" checkout --quiet "$LAYERBENCH_COMMIT"
(cd "$work/layerbench" && pnpm install --frozen-lockfile --silent)

cp "$here/benchmark.test.ts" "$work/layerbench/packages/core/src/alt-repeat-benchmark.test.ts"
(
  cd "$work/layerbench/packages/core"
  LAYERBENCH_ROOT="$work/layerbench" \
  LAYERBENCH_COMMIT="$LAYERBENCH_COMMIT" \
  ALT_REPEAT_OUT="${ALT_REPEAT_OUT:-$here/results.json}" \
  ALT_REPEAT_GROUPS="${ALT_REPEAT_GROUPS:-}" \
  ALT_REPEAT_SAMPLE="${ALT_REPEAT_SAMPLE:-100000}" \
    npx vitest run src/alt-repeat-benchmark.test.ts
)
echo "wrote ${ALT_REPEAT_OUT:-$here/results.json}"
