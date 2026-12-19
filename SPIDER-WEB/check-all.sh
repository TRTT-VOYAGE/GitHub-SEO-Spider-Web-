#!/usr/bin/env bash
# Read-only, bounded-parallel GitHub status checker.
# The committed manifest is public-only; private manifests must remain local.
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
MANIFEST="${1:-$SCRIPT_DIR/pilot-manifest.json}"
JOBS="${JOBS:-8}"

command -v gh >/dev/null 2>&1 || { echo "ERROR: GitHub CLI (gh) is required." >&2; exit 2; }
command -v jq >/dev/null 2>&1 || { echo "ERROR: jq is required." >&2; exit 2; }
command -v xargs >/dev/null 2>&1 || { echo "ERROR: xargs is required." >&2; exit 2; }
[[ -r "$MANIFEST" ]] || { echo "ERROR: cannot read manifest: $MANIFEST" >&2; exit 2; }
[[ "$JOBS" =~ ^[0-9]+$ ]] && (( JOBS >= 1 && JOBS <= 16 )) || {
  echo "ERROR: JOBS must be an integer from 1 to 16." >&2
  exit 2
}

jq -e '
  (.repositories | type == "array" and length > 0) and
  all(.repositories[];
    (.full_name | type == "string" and test("^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$"))
  ) and
  ([.repositories[].full_name | ascii_downcase] | length == (unique | length))
' "$MANIFEST" >/dev/null || {
  echo "ERROR: manifest must contain unique valid repositories[].full_name values." >&2
  exit 2
}

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
export TMP_DIR

check_one() {
  local repo="$1"
  local safe_name
  local metadata visibility archived language last_commit status
  safe_name="${repo//\//__}"

  if ! metadata="$(gh api "repos/$repo" 2>/dev/null)"; then
    printf '%s\tUNKNOWN\tUNKNOWN\tUNKNOWN\tUNKNOWN\tAPI_ERROR\n' "$repo" > "$TMP_DIR/$safe_name.tsv"
    return 0
  fi

  if ! jq -e --arg repo "$repo" '
    (.full_name | ascii_downcase) == ($repo | ascii_downcase) and
    (.archived | type == "boolean") and
    (.private | type == "boolean")
  ' <<<"$metadata" >/dev/null; then
    printf '%s\tUNKNOWN\tUNKNOWN\tUNKNOWN\tUNKNOWN\tMETADATA_INVALID\n' "$repo" > "$TMP_DIR/$safe_name.tsv"
    return 0
  fi

  visibility="$(jq -r 'if .private then "private" else "public" end' <<<"$metadata")"
  archived="$(jq -r '.archived' <<<"$metadata")"
  language="$(jq -r '.language // "UNKNOWN"' <<<"$metadata")"

  if ! last_commit="$(gh api "repos/$repo/commits?per_page=1" --jq '.[0].commit.committer.date // .[0].commit.author.date // "UNKNOWN"' 2>/dev/null)"; then
    last_commit="UNKNOWN"
    status="METADATA_OK_COMMIT_ERROR"
  else
    status="API_OK"
  fi

  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$repo" "$visibility" "$archived" "$language" "$last_commit" "$status" > "$TMP_DIR/$safe_name.tsv"
}
export -f check_one

# Bounded parallel workers implement the GPU-style batch pattern; no GPU hardware is used.
jq -r '.repositories[].full_name' "$MANIFEST" |
  xargs -P "$JOBS" -I '{}' bash -c 'check_one "$1"' _ '{}'

shopt -s nullglob
result_files=("$TMP_DIR"/*.tsv)
printf 'REPOSITORY\tVISIBILITY\tARCHIVED\tLANGUAGE\tLAST_COMMIT_UTC\tSTATUS\n'
for result_file in "${result_files[@]}"; do
  cat "$result_file"
done

checked="${#result_files[@]}"
failed=0
for result_file in "${result_files[@]}"; do
  if grep -Eq $'\t(API_ERROR|METADATA_INVALID|METADATA_OK_COMMIT_ERROR)$' "$result_file"; then
    failed=$((failed + 1))
  fi
done
printf 'SUMMARY\tchecked=%s\tfailed=%s\tworkers=%s\n' "$checked" "$failed" "$JOBS"
(( failed == 0 ))
