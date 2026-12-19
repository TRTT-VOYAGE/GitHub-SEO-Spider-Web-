#!/usr/bin/env bash
# Read-only GitHub status checker. Public manifest is committed; private manifests stay local.
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
MANIFEST="${1:-$SCRIPT_DIR/pilot-manifest.json}"

command -v gh >/dev/null 2>&1 || { echo "ERROR: GitHub CLI (gh) is required." >&2; exit 2; }
command -v jq >/dev/null 2>&1 || { echo "ERROR: jq is required." >&2; exit 2; }
[[ -r "$MANIFEST" ]] || { echo "ERROR: cannot read manifest: $MANIFEST" >&2; exit 2; }

jq -e '.repositories | type == "array" and length > 0' "$MANIFEST" >/dev/null || {
  echo "ERROR: manifest must contain a non-empty .repositories array." >&2
  exit 2
}

printf 'REPOSITORY\tVISIBILITY\tARCHIVED\tLANGUAGE\tLAST_COMMIT_UTC\tSTATUS\n'
overall=0

while IFS= read -r repo; do
  if [[ ! "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]; then
    printf '%s\tUNKNOWN\tUNKNOWN\tUNKNOWN\tUNKNOWN\tINVALID_NAME\n' "$repo"
    overall=1
    continue
  fi

  if ! metadata="$(gh api "repos/$repo" 2>/dev/null)"; then
    printf '%s\tUNKNOWN\tUNKNOWN\tUNKNOWN\tUNKNOWN\tAPI_ERROR\n' "$repo"
    overall=1
    continue
  fi

  visibility="$(jq -r 'if .private then "private" else "public" end' <<<"$metadata")"
  archived="$(jq -r '.archived // "unknown"' <<<"$metadata")"
  language="$(jq -r '.language // "UNKNOWN"' <<<"$metadata")"

  if ! last_commit="$(gh api "repos/$repo/commits?per_page=1" --jq '.[0].commit.committer.date // .[0].commit.author.date // "UNKNOWN"' 2>/dev/null)"; then
    last_commit="UNKNOWN"
    status="METADATA_OK_COMMIT_ERROR"
    overall=1
  else
    status="API_OK"
  fi

  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$repo" "$visibility" "$archived" "$language" "$last_commit" "$status"
done < <(jq -r '.repositories[].full_name' "$MANIFEST")

exit "$overall"
