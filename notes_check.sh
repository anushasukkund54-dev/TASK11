#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 1 || ! -d "$1" ]]; then
    echo "Usage: notes_check.sh <folder>" >&2
    exit 1
fi
folder=$1
txt_count=0
brf_count=0
total_size=0
copies=()
while IFS= read -r -d '' path; do
    name=$(basename -- "$path")
    lower=$(printf '%s' "$name" | tr '[:upper:]' '[:lower:]')
    size=$(stat -c '%s' -- "$path")
    case "$lower" in
        *.txt) ((txt_count += 1)); ((total_size += size)) ;;
        *.brf) ((brf_count += 1)); ((total_size += size)) ;;
    esac
    if [[ "$name" =~ \([0-9]+\)(\.[^.]*)?$ ]]; then
        copies+=("$name")
    fi
done < <(find "$folder" -maxdepth 1 -type f -print0)
printf 'txt files: %d\n' "$txt_count"
printf 'brf files: %d\n' "$brf_count"
printf 'total size: %d bytes\n' "$total_size"
printf 'copies:\n'
if (( ${#copies[@]} > 0 )); then
    printf '%s\n' "${copies[@]}" | LC_ALL=C sort | sed 's/^/  /'
fi
read -r total used available _ < <(df -Pk -- "$folder" | tail -n 1)
if [[ "$total" =~ ^[0-9]+$ ]] && (( total > 0 )) && awk -v t="$total" -v a="$available" 'BEGIN { exit !((a*100/t)<10) }'; then
    free=$(awk -v t="$total" -v a="$available" 'BEGIN { printf "%.0f",a*100/t }')
    printf 'WARNING: low disk space (%s%% free)\n' "$free" >&2
fi
