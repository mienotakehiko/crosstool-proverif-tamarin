#!/bin/bash
# Extension of the public-derivation follow-up of series V1: both provers on six further signers.
#
#   bash validation/V1-families/public_derivation_extension/run_public_extension.sh WORKDIR [--no-retry]
#
# WORKDIR must lie outside the repository. It receives the model sets, the raw
# outputs of the provers and the records, and the script changes no file of
# the repository. The script takes four steps.
#
#   1. It checks the hashes of the inputs, derives the inputs again from the
#      archived sets of series V1, generates the model sets with generator
#      0.1.3, checks their hashes and compares them with the sets of series V1.
#   2. It runs ProVerif and Tamarin on the model files with the first limits
#      of series V1, which are 600 s per ProVerif file, 300 s per Tamarin
#      lemma and a heap of 16g.
#   3. It repeats the jobs without a verdict under the second limits of series
#      V1, 3,600 s and 7,200 s, unless --no-retry is given.
#   4. It writes the cross-check and the summary into WORKDIR/records/ and
#      packs the records.
#
# The variables PROVERIF and TAMARIN name the binaries and default to proverif
# and tamarin-prover. The variable MEMBERS selects members and defaults to all
# six in the order lmots_w1m1 lms_h1w1 lmots_w3m1 lmots_w4m1 lms_h2w1
# lmots_w2m2. A second call with the same WORKDIR skips the jobs that already
# have a verdict, so the members and the two passes can run in several calls.
# The runner uses a monotonic clock, starts the provers with relative paths
# and writes a placeholder for the host name.
set -u
here=$(cd "$(dirname "$0")" && pwd)
[ $# -ge 1 ] || { sed -n '2,27p' "$0"; exit 2; }
root=$(cd "$here/../../.." && pwd)
work=$(realpath -m -- "$1")
retry=yes
[ "${2:-}" = "--no-retry" ] && retry=no
all="lmots_w1m1 lms_h1w1 lmots_w3m1 lmots_w4m1 lms_h2w1 lmots_w2m2"
members=${MEMBERS:-$all}
for member in $members; do
  case " $all " in *" $member "*) ;; *) echo "Unknown member: $member. Known members: $all" >&2; exit 2 ;; esac
done
[ -d "$root/validation/V1-families/sets" ] && [ -f "$root/validation/common/run_set_monotonic.py" ] && [ -d "$root/cimc/v0.1.3" ] \
  || { echo "$root is no clone of the reproduction package." >&2; exit 2; }
case "$work/" in
  "$root"/*) echo "WORKDIR must lie outside the repository, because the inventory lists every file of the repository." >&2; exit 2 ;;
esac
mkdir -p "$work" || exit 2
proverif=${PROVERIF:-proverif}
tamarin=${TAMARIN:-tamarin-prover}
for tool in "$proverif" "$tamarin"; do
  command -v "$tool" >/dev/null 2>&1 || { echo "$tool not found. Put it on the PATH or set PROVERIF and TAMARIN." >&2; exit 2; }
done
case "$proverif" in */*) proverif=$(realpath -- "$proverif") ;; esac
case "$tamarin" in */*) tamarin=$(realpath -- "$tamarin") ;; esac
runner="$root/validation/common/run_set_monotonic.py"

echo "== step 1: inputs and model sets"
(cd "$here/inputs" && sha256sum -c --quiet inputs.sha256) || { echo "The inputs differ from inputs.sha256." >&2; exit 1; }
rm -rf "$work/derived"
python3 -B "$here/make_public_inputs.py" "$root" "$work/derived" || exit 1
for file in "$work/derived"/*; do
  cmp -s "$file" "$here/inputs/$(basename "$file")" || { echo "Derived file differs from the input of the kit: $(basename "$file")" >&2; exit 1; }
done
cd "$work" || exit 2
for member in $members; do
  name=${member}_pub
  regen="regen/$name"
  rm -rf "$regen"; mkdir -p "$regen" "sets/$name"
  ( cd "$root/cimc/v0.1.3" && python3 -B -m cimc "$here/inputs/$name.toml" "$work/$regen" ) > "regen/$name.log" 2>&1 \
    || { echo "Generator 0.1.3 fails on $name, see $work/regen/$name.log" >&2; exit 1; }
  grep -q "FAIL" "$regen"/*_checks.txt && { echo "A side condition fails for $name." >&2; exit 1; }
  for path in "$regen"/*; do
    target="sets/$name/$(basename "$path")"
    [ -e "$target" ] || cp "$path" "$target"
    cmp -s "$path" "$target" || { echo "Generated file differs from the file of an earlier call: $target" >&2; exit 1; }
  done
  grep "  sets/$name/" "$here/models.sha256" | sha256sum -c --quiet \
    || { echo "The model set $name differs from models.sha256." >&2; exit 1; }
  for path in "$regen"/*; do
    cmp -s "$path" "$here/sets/$name/$(basename "$path")" || { echo "Generated file differs from the archived file: sets/$name/$(basename "$path")" >&2; exit 1; }
  done
done
# shellcheck disable=SC2086
python3 -B "$here/check_model_part.py" "$root" sets $members || exit 1
echo "The model sets carry the expected hashes."

# Start record without host name or path: time, commit of the repository and state of the tracked files.
{
  echo "start_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "members: $members"
  echo "repository_commit: $(git -C "$root" rev-parse HEAD 2>/dev/null || echo unknown)"
  echo "tracked_files_modified: $(git -C "$root" status --porcelain --untracked-files=no 2>/dev/null | wc -l | tr -d ' ')"
  echo "inputs_sha256: $(sha256sum "$here/inputs/inputs.sha256" | cut -d' ' -f1)"
  echo "models_sha256: $(sha256sum "$here/models.sha256" | cut -d' ' -f1)"
} >> run-info.txt

run_pass() {  # arguments: limits and options of the runner
  for member in $members; do
    echo "-- ${member}_pub"
    python3 -B "$here/run_with_host_placeholder.py" "$runner" "sets/${member}_pub" \
      --proverif "$proverif" --tamarin "$tamarin" --heap 16g "$@" < /dev/null || return $?
  done
}

unresolved() {  # number of jobs whose last record holds no verdict
  # shellcheck disable=SC2086
  python3 -B - sets $members <<'PY'
import json, os, sys
final = {"true", "false", "cannot", "verified", "falsified"}
count = 0
for member in sys.argv[2:]:
    for file, key in (("pv_results.jsonl", "query"), ("tam_results.jsonl", "lemma")):
        last = {}
        path = os.path.join(sys.argv[1], member + "_pub", "results", file)
        if os.path.exists(path):
            for line in open(path):
                if line.strip():
                    record = json.loads(line)
                    last[(record["model"], record[key])] = record["verdict"]
        count += sum(1 for verdict in last.values() if verdict not in final)
print(count)
PY
}

echo "== step 2: first limits (600 s per ProVerif file, 300 s per Tamarin lemma, heap 16g)"
run_pass --pv-timeout 600 --tm-timeout 300 || { echo "The runner stopped. Check the two binaries." >&2; exit 2; }
open_jobs=$(unresolved)
echo "jobs without a verdict after the first limits: $open_jobs"

if [ "$open_jobs" != 0 ] && [ "$retry" = yes ]; then
  echo "== step 3: second limits (3,600 s per ProVerif file, 7,200 s per Tamarin lemma, heap 16g)"
  run_pass --pv-timeout 3600 --tm-timeout 7200 --retry-unresolved || exit 2
  echo "jobs without a verdict after the second limits: $(unresolved)"
fi
echo "end_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> run-info.txt

echo "== step 4: cross-check, summary and archive"
mkdir -p records
cp run-info.txt records/run-info.txt || exit 1
python3 -B "$here/summarize_public_extension.py" "$root" "$work"
status=$?

# The archive holds the records and the raw outputs of the provers. Files that
# name the home directory or the host stay out of it.
packed="records"
for member in $all; do
  [ -d "sets/${member}_pub" ] && packed="$packed sets/${member}_pub"
done
scan() {  # files among the packed paths that name the home directory or the host; arguments: options of grep
  # shellcheck disable=SC2086
  { [ -n "${HOME:-}" ] && grep -rIlF "$@" -- "$HOME" $packed 2>/dev/null
    host=$(hostname 2>/dev/null || true)
    [ -n "$host" ] && grep -rIlwF "$@" -- "$host" $packed 2>/dev/null
  } | sort -u
}
if [ -z "$(scan)" ]; then
  # shellcheck disable=SC2086
  tar czf public_derivation_extension_results.tar.gz $packed
elif [ -z "$(scan --exclude-dir=out)" ]; then
  echo
  echo "Some raw outputs name the home directory or the host, for example:"
  scan | head -n 5 | sed 's/^/  /'
  echo "The archive therefore leaves out the raw outputs (sets/*/results/out)."
  # shellcheck disable=SC2086
  tar czf public_derivation_extension_results.tar.gz --exclude='results/out' $packed
else
  echo
  echo "Some records name the home directory or the host:" >&2
  scan --exclude-dir=out | head -n 10 | sed 's/^/  /' >&2
  echo "The script writes no archive. Please report these file names, not their content." >&2
  exit $status
fi
echo
echo "Packed the records: $work/public_derivation_extension_results.tar.gz"
exit $status
