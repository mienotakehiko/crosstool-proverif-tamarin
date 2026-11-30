#!/bin/bash
# Linear-encoding follow-up of the series V1 and V2: ProVerif on two variants of every linear encoding.
#
#   bash validation/linear_followup/run_linear.sh WORKDIR
#
# WORKDIR must lie outside the repository. It receives the derived model
# files, the raw outputs of ProVerif and the records, and the script changes
# no file of the repository. The script takes four steps.
#
#   1. It derives the files of all 212 model sets with make_variants.py and
#      checks that the control files equal the archived files.
#   2. It lets ProVerif parse one file of each variant and stops with the
#      message of ProVerif if a file has a syntax error.
#   3. It runs ProVerif on the three files of every set with the limits of
#      the series, 600 s per file for V1 and 60 s per file for V2.
#   4. It writes the summary and packs the records.
#
# The variable PROVERIF names the binary and defaults to proverif. Tamarin is
# not needed. A second call with the same WORKDIR skips the files that
# already have a record. The runner uses a monotonic clock, starts ProVerif
# with relative paths and writes a placeholder for the host name.
set -u
here=$(cd "$(dirname "$0")" && pwd)
[ $# -ge 1 ] || { sed -n '2,20p' "$0"; exit 2; }
root=$(cd "$here/../.." && pwd)
work=$(realpath -m -- "$1")
[ -d "$root/validation/V1-families/sets" ] && [ -d "$root/validation/V2-random/sets" ] \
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

echo "== step 1: derive the variants"
python3 -B "$here/make_variants.py" "$root" "$work" || exit 1
(cd "$work" && sha256sum -c --quiet variants.sha256) || { echo "A derived file differs from variants.sha256." >&2; exit 1; }
cmp -s "$work/variants.sha256" "$here/variants.sha256" || { echo "The derived files differ from the archived hash list variants.sha256." >&2; exit 1; }
for series in V1-families V2-random; do
  for dir in "$root/validation/$series/sets"/*/; do
    name=$(basename "$dir")
    for file in "$dir"*_PV_lin.pv; do
      cmp -s "$file" "$work/sets/$name/$(basename "$file")" || { echo "Control file differs from the archived file: $name" >&2; exit 1; }
    done
  done
done
echo "The control files equal the archived files."

cd "$work" || exit 2
echo "== step 2: syntax of the two variants"
mkdir -p precheck
for file in sets/r000/R000_PV_linind.pv sets/r000/R000_PV_linax.pv sets/otp_n2/OTP_N2_PV_linax.pv sets/lms_h1w2/LMS_H1W2_PV_linax.pv; do
  log="precheck/$(basename "$file" .pv).txt"
  "$proverif" -parse-only "$file" > "$log" 2>&1
  status=$?
  if [ $status -ne 0 ] || grep -q "Error" "$log"; then
    echo "ProVerif rejects $file (status $status). Its message follows and lies in $work/$log." >&2
    cat "$log" >&2
    exit 1
  fi
done
echo "ProVerif parses the four sample files."

{
  echo "start_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "repository_commit: $(git -C "$root" rev-parse HEAD 2>/dev/null || echo unknown)"
  echo "tracked_files_modified: $(git -C "$root" status --porcelain --untracked-files=no 2>/dev/null | wc -l | tr -d ' ')"
  echo "variants_sha256: $(sha256sum variants.sha256 | cut -d' ' -f1)"
  echo "proverif: $("$proverif" -help 2>&1 | head -1)"
} >> run-info.txt

echo "== step 3: ProVerif on 636 files"
while IFS=$'\t' read -r series name stem queries outputs; do
  case "$series" in \#*) continue ;; esac
  limit=60
  [ "$series" = V1 ] && limit=600
  python3 -B "$here/run_with_host_placeholder.py" "$runner" "sets/$name" \
    --proverif "$proverif" --skip-tamarin --pv-timeout "$limit" > "results-$name.log" 2>&1 < /dev/null
  status=$?
  if [ $status -ne 0 ]; then
    echo "The runner stopped on $name (status $status), see $work/results-$name.log" >&2
    exit 2
  fi
  tail -n 3 "results-$name.log" | tr '\n' ' '
  echo
  rm -f "results-$name.log"
done < variants.tsv
echo "end_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> run-info.txt

echo "== step 4: summary"
mkdir -p records
cp run-info.txt records/run-info.txt
python3 -B "$here/summarize_linear.py" "$root" "$work"
status=$?
tar czf linear_followup_results.tar.gz records sets variants.sha256 variants.tsv precheck
echo
echo "Packed the records: $work/linear_followup_results.tar.gz"
exit $status
