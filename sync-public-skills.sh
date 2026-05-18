#!/usr/bin/env bash
set -euo pipefail

PUBLIC_BRANCH="${PUBLIC_BRANCH:-public-skills}"
PUBLIC_REMOTE="${PUBLIC_REMOTE:-public}"
PUBLIC_REMOTE_URL="${PUBLIC_REMOTE_URL:-git@github.com:luketn/public-skills.git}"
PUBLIC_TARGET_BRANCH="${PUBLIC_TARGET_BRANCH:-main}"
SOURCE_REF="${SOURCE_REF:-main}"
PATHS=(idb mvn-lt)

die() {
  echo "error: $*" >&2
  exit 1
}

repo_root="$(git rev-parse --show-toplevel)"
cd "$repo_root"

current_branch="$(git branch --show-current)"
[[ "$current_branch" == "$PUBLIC_BRANCH" ]] || die "switch to '$PUBLIC_BRANCH' before running this script"

[[ -z "$(git status --porcelain)" ]] || die "working tree is not clean"
git rev-parse --verify "${SOURCE_REF}^{commit}" >/dev/null || die "source ref '$SOURCE_REF' does not exist"

if ! public_url="$(git remote get-url "$PUBLIC_REMOTE" 2>/dev/null)"; then
  git remote add "$PUBLIC_REMOTE" "$PUBLIC_REMOTE_URL"
elif [[ "$public_url" != "$PUBLIC_REMOTE_URL" ]]; then
  echo "using existing remote '$PUBLIC_REMOTE': $public_url" >&2
fi

for path in "${PATHS[@]}"; do
  git cat-file -e "${SOURCE_REF}:${path}" || die "'$path' does not exist in '$SOURCE_REF'"
done

git rm -qr --ignore-unmatch -- "${PATHS[@]}"
git restore --source="$SOURCE_REF" --staged --worktree -- "${PATHS[@]}"
git add "$(basename "$0")" "${PATHS[@]}"

if git diff --cached --quiet; then
  echo "No public skill changes to commit."
else
  source_commit="$(git rev-parse --short "$SOURCE_REF")"
  git commit -m "Sync public skills from ${SOURCE_REF} (${source_commit})"
fi

git push "$PUBLIC_REMOTE" "$PUBLIC_BRANCH:$PUBLIC_TARGET_BRANCH"
