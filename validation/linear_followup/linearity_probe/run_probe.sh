#!/bin/bash
# Probe of the linearity statement: ProVerif on three query files of every model set of V1 and V2.
#
#   bash validation/linear_followup/linearity_probe/run_probe.sh WORKDIR
#
# WORKDIR must lie outside the repository. It receives the probe files, the
# raw outputs of ProVerif and the records, and the script changes no file of
# the repository. The script takes four steps.
#
#   1. It derives three probe files for each of the 212 model sets with
#      make_probe.py and compares them with the archived hash list and with
#      the archived files.
#   2. It lets ProVerif parse five sample files and stops with the message of
#      ProVerif if one of them is rejected.
#   3. It runs ProVerif on the 636 files with the limits of the series, 600 s
#      per file for V1 and 60 s per file for V2.
#   4. It writes the summary and packs the records.
#
# The variable PROVERIF names the binary and defaults to proverif. Tamarin is
# not needed. A second call with the same WORKDIR skips the files that
# already have a record. The runner uses a monotonic clock, starts ProVerif
# with relative paths and writes a placeholder for the host name.
set -u
here=$(cd "$(dirname "$0")" && pwd)
[ $# -ge 1 ] || { sed -n '2,22p' "$0"; exit 2; }
root=$(cd "$here/../../.." && pwd)
work=$(realpath -m -- "$1")
[ -d "$root/validation/V1-families/sets" ] && [ -d "$root/validation/linear_followup/sets" ] \
  || { echo "$root is no clone of the reproduction package." >&2; exit 2; }
case "$work/" in
  "$root"/*) echo "WORKDIR must lie outside the repository, because the inventory lists every file of the repository." >&2; exit 2 ;;
esac
mkdir -p "$work" || exit 2
proverif=${PROVERIF:-proverif}
command -v "$proverif" >/dev/null 2>&1 || { echo "$proverif not found. Put ProVerif on the PATH or set PROVERIF." >&2; exit 2; }
case "$proverif" in */*) proverif=$(realpath -- "$proverif") ;; esac
runner="$root/validation/common/run_set_monotonic.py"
[ -f "$runner" ] || { echo "Runner not found: $runner" >&2; exit 2; }

echo "== step 1: derive the probe files"
python3 -B "$here/make_probe.py" "$root" "$work" || exit 1
(cd "$work" && sha256sum -c --quiet probe.sha256) || { echo "A derived file differs from probe.sha256." >&2; exit 1; }
cmp -s "$work/probe.sha256" "$here/probe.sha256" || { echo "The derived files differ from the archived hash list probe.sha256." >&2; exit 1; }
cmp -s "$work/probe.tsv" "$here/probe.tsv" || { echo "The derived table probe.tsv differs from the archived table." >&2; exit 1; }
echo "The 636 probe files equal the archived files."

cd "$work" || exit 2
echo "== step 2: syntax of five sample files"
mkdir -p precheck
for file in sets/r000/R000_PV_linq.pv sets/r000/R000_PV_linqind.pv sets/r000/R000_PV_repq.pv sets/otp_n2/OTP_N2_PV_repq.pv sets/lms_h1w2/LMS_H1W2_PV_repq.pv; do
  log="precheck/$(basename "$file" .pv).txt"
  "$proverif" -parse-only "$file" > "$log" 2>&1
  status=$?
  if [ $status -ne 0 ] || grep -q "Error" "$log"; then
    echo "ProVerif rejects $file (status $status). Its message follows and lies in $work/$log." >&2
    cat "$log" >&2
    exit 1
  fi
done
echo "ProVerif parses the five sample files."

{
  echo "start_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "repository_commit: $(git -C "$root" rev-parse HEAD 2>/dev/null || echo unknown)"
  echo "tracked_files_modified: $(git -C "$root" status --porcelain --untracked-files=no 2>/dev/null | wc -l | tr -d ' ')"
  echo "probe_sha256: $(sha256sum probe.sha256 | cut -d' ' -f1)"
  echo "proverif: $("$proverif" -help 2>&1 | head -1)"
} >> run-info.txt

echo "== step 3: ProVerif on 636 files"
while IFS=$'\t' read -r series name stem outputs control; do
  case "$series" in \#*) continue ;; esac
  limit=60
  [ "$series" = V1 ] && limit=600
  python3 -B "$here/../run_with_host_placeholder.py" "$runner" "sets/$name" \
    --proverif "$proverif" --skip-tamarin --pv-timeout "$limit" > "results-$name.log" 2>&1 < /dev/null
  status=$?
  if [ $status -ne 0 ]; then
    echo "The runner stopped on $name (status $status), see $work/results-$name.log" >&2
    exit 2
  fi
  tail -n 3 "results-$name.log" | tr '\n' ' '
  echo
  rm -f "results-$name.log"
done < probe.tsv
echo "end_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> run-info.txt

echo "== step 4: summary"
mkdir -p records
cp run-info.txt records/run-info.txt
python3 -B "$here/summarize_probe.py" "$work"
status=$?
tar czf linearity_probe_results.tar.gz records sets probe.sha256 probe.tsv precheck
echo
echo "Packed the records: $work/linearity_probe_results.tar.gz"
exit $status
