#!/usr/bin/env bash
# Decide which episodes the build workflow renders. Run by .github/workflows/build.yml (job "changed").
#
# Env:  BEFORE  the pushed-from commit (push events), INPUT  an episode id (manual runs), GITHUB_OUTPUT  output file.
# An episode is built when its episode.json or a file in its clips/ folder was added or changed.
# Out:  episodes=["ep02","ep03"] on GITHUB_OUTPUT.
#
# An episode folder starting with "_" (episodes/_demo) is a local scratch episode: never built here, so nothing is
# voiced, rendered or sent to Telegram, and publish.py only accepts epNN.
# An episode whose episode.json says "locked": true is never built: it is already published, so editing its script
# text or post text must not re-render, re-voice or re-send it. Unlock it first to rebuild on purpose.
set -euo pipefail

BEFORE="${BEFORE:-}"
INPUT="${INPUT:-}"

if [ -n "$INPUT" ]; then
  ids="$INPUT"
elif [ -n "$BEFORE" ] && git cat-file -e "$BEFORE^{commit}" 2>/dev/null; then
  ids=$(git diff --name-only --diff-filter=AM "$BEFORE" HEAD -- 'episodes/*/episode.json' 'episodes/*/clips/*' | cut -d/ -f2 | sort -u)
else
  # first push or force push: no usable "before", so look at the head commit only
  ids=$(git show --name-only --diff-filter=AM --format= HEAD -- 'episodes/*/episode.json' 'episodes/*/clips/*' | cut -d/ -f2 | sort -u)
fi

keep=""
for id in $ids; do
  if [[ "$id" =~ ^_[a-z][a-z0-9]*$ ]]; then
    echo "skipping $id: local scratch episode (names starting with _ are never built, sent or published)"
    continue
  fi
  [[ "$id" =~ ^ep[0-9]{2,}$ ]] || { echo "not an episode id: expected epNN"; exit 1; }
  file="episodes/$id/episode.json"
  if [ -f "$file" ] && [ "$(jq -r '.locked // false' "$file")" = "true" ]; then
    echo "skipping $id: locked (already published)"
    continue
  fi
  keep="$keep $id"
done

# shellcheck disable=SC2086  # word splitting of the id list is intended
echo "episodes=$(printf '%s\n' $keep | jq -R . | jq -sc 'map(select(. != ""))')" >> "${GITHUB_OUTPUT:-/dev/stdout}"
