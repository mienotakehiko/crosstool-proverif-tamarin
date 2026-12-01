#!/usr/bin/env python3
"""Compare the rerun under the monotonic runner with the records of the series.

    python3 -B validation/monotonic_rerun/compare_rerun.py [--no-write]

The wall-clock runner validation/common/run_set.py wrote the records of seven
members of series V1, of the 200 random models and six boundary probes of
series V2 and of the 32 sets of series V4. The directory units/ holds a rerun
of all these jobs with validation/common/run_set_monotonic.py under the last
limits of each job. The script starts no prover. It

  1. compares every record of the rerun with the last record of the same job
     in the series directory,
  2. lists the records whose status differs,
  3. counts the negative durations of both runs,
  4. compares the environment records of the units with the series,
  5. cross-checks both runs against the inclusion chain with
     validation/common/xcheck.py and scores the mutants of series V4 with
     validation/V4-mutation/score.py,
  6. compares the unit records with records/raw-result-lines.tsv.

It prints a summary and writes records/summary.txt, records/comparison.tsv
and records/changes.tsv. With --no-write it writes no file. The exit status
is 0 if every verdict and every number of steps of the series returns in the
rerun, if every job keeps its model hash and its limits and if the only
changes of status turn a time limit into a verdict, and 1 otherwise.
"""
import collections
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VALIDATION = os.path.join(ROOT, 'validation')
UNITS = os.path.join(HERE, 'units')
RUNNER = os.path.join(VALIDATION, 'common', 'run_set_monotonic.py')
SERIES = ('V1-families', 'V2-random', 'V2-boundary', 'V4-mutation')
TOOLS = (('PV', 'pv_results.jsonl', 'query'), ('TM', 'tam_results.jsonl', 'lemma'))
VERDICTS = ('true', 'false', 'verified', 'falsified')

sys.path.insert(0, os.path.join(VALIDATION, 'common'))
import xcheck  # noqa: E402


def sha256(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def series_directory(series, name):
    """Directory of the model set in the series, with the records of the first run."""
    if series == 'V2-boundary':
        for group in ('fixed', 'pair'):
            candidate = os.path.join(VALIDATION, series, 'sets', group, name)
            if os.path.isdir(candidate):
                return candidate
    return os.path.join(VALIDATION, series, 'sets', name)


def records(path, key):
    """Rows of a record file in their order. If a job has several records, the last one counts."""
    table, rows = collections.OrderedDict(), 0
    if os.path.isfile(path):
        with open(path, encoding='utf-8') as handle:
            for line in handle:
                if line.strip():
                    record = json.loads(line)
                    table[(record['model'], record[key])] = record
                    rows += 1
    return table, rows


def build(version):
    revision = re.search(r'Git revision: ([^|]*)', version)
    compiled = re.search(r'Compiled at: ([^|]*)', version)
    return (revision.group(1).strip() if revision else '?', compiled.group(1).strip() if compiled else '?')


def unit_order(name):
    """Units with the limits of a whole set first, units of one job after them."""
    return (name.count('-') > 2, name)


def number(value):
    return '' if value is None else value


def main():
    write = '--no-write' not in sys.argv[1:]
    out = []
    say = out.append
    per = collections.OrderedDict((series, collections.Counter()) for series in SERIES)
    total = collections.Counter()
    answers = {'old': collections.Counter(), 'new': collections.Counter()}
    rows, changes, problems = [], [], []
    negative_old, negative_values, negative_new_values = collections.Counter(), [], []
    negative_new = 0
    environment = collections.Counter()
    dates = []
    runner_hash = sha256(RUNNER)
    merged = {}
    for series in SERIES:
        for name in sorted(os.listdir(os.path.join(UNITS, series))):
            base = series_directory(series, name)
            per[series]['sets'] += 1
            first_environment = None
            if os.path.isfile(os.path.join(base, 'results', 'environment.json')):
                with open(os.path.join(base, 'results', 'environment.json'), encoding='utf-8') as handle:
                    first_environment = json.load(handle)
            else:
                environment['sets_without_record'] += 1
            new = {'PV': collections.OrderedDict(), 'TM': collections.OrderedDict()}
            for unit in sorted(os.listdir(os.path.join(UNITS, series, name)), key=unit_order):
                directory = os.path.join(UNITS, series, name, unit)
                per[series]['units'] += 1
                with open(os.path.join(directory, 'environment.json'), encoding='utf-8') as handle:
                    env = json.load(handle)
                dates.append(env['date_utc'])
                environment['units'] += 1
                environment['runner'] += env.get('script_sha256') == runner_hash
                environment['host'] += env.get('host') == 'host-redacted'
                for tool, filename, key in TOOLS:
                    table, lines = records(os.path.join(directory, filename), key)
                    if not lines:
                        continue
                    which = 'tamarin' if tool == 'TM' else 'proverif'
                    if first_environment is not None:
                        environment[which + '_units'] += 1
                        environment[which + '_equal'] += env.get(which) == first_environment.get(which)
                    if tool == 'TM':
                        environment[('build',) + build(env.get('tamarin', ''))] += 1
                    if lines != len(table):
                        problems.append('%s %s %s: a job with several records' % (series, name, unit))
                    for job, record in table.items():
                        if job in new[tool]:
                            problems.append('%s %s %s %s: job in several units' % (series, name, job[0], job[1]))
                        new[tool][job] = (record, unit)
            merged[(series, name)] = new
            for tool, filename, key in TOOLS:
                old, _ = records(os.path.join(base, 'results', filename), key)
                if set(old) != set(new[tool]):
                    problems.append('%s %s %s: the two runs name different jobs' % (series, name, tool))
                per[series][tool] += len(old)
                for job, a in old.items():
                    if job not in new[tool]:
                        continue
                    b, unit = new[tool][job]
                    same = a['verdict'] == b['verdict']
                    per[series]['records'] += 1
                    per[series]['same'] += same
                    answers['old'][a['verdict']] += 1
                    answers['new'][b['verdict']] += 1
                    total['hash'] += a.get('sha256') == b.get('sha256')
                    total['limit'] += a.get('timeout_s') == b.get('timeout_s')
                    if a['verdict'] in VERDICTS:
                        total['old_verdicts'] += 1
                        total['repeated'] += same
                    total['new_verdicts'] += b['verdict'] in VERDICTS
                    if tool == 'TM':
                        total['heap'] += a.get('heap_cap') == b.get('heap_cap')
                        if isinstance(a.get('steps'), int):
                            per[series]['steps_old'] += 1
                            per[series]['steps_same'] += a['steps'] == b.get('steps')
                            total['quantifier'] += a.get('quantifier') == b.get('quantifier')
                    if isinstance(a.get('seconds'), (int, float)) and a['seconds'] < 0:
                        negative_old[series] += 1
                        negative_values.append(a['seconds'])
                        negative_new_values.append(b.get('seconds'))
                    if not isinstance(b.get('seconds'), (int, float)) or not math.isfinite(b['seconds']) or b['seconds'] < 0:
                        negative_new += 1
                    if not same:
                        per[series]['decided'] += a['verdict'] == 'TIMEOUT' and b['verdict'] in VERDICTS
                        changes.append((series, name, job[0], job[1], number(b.get('quantifier')), a['verdict'], b['verdict'],
                                        number(b.get('steps')), a.get('timeout_s'), a.get('heap_cap') or '', a.get('seconds'),
                                        b.get('seconds'), number(a.get('rss_max_mb')), number(b.get('rss_max_mb')), unit))
                    rows.append((series, name, tool, job[0], job[1], a.get('sha256'), a.get('timeout_s'), a.get('heap_cap') or '',
                                 a['verdict'], b['verdict'], number(a.get('steps')), number(b.get('steps')), a.get('seconds'),
                                 b.get('seconds'), a.get('rc'), b.get('rc'), unit))

    say('Rerun of the records of the wall-clock runner under the monotonic runner')
    say('first run: the series directories, rerun: units/')
    say('')
    say('1. Records')
    say('   %-12s %5s %6s %9s %8s  %-16s %-18s %s' % ('series', 'sets', 'units', 'ProVerif', 'Tamarin', 'same status',
                                                   'same Tamarin steps', 'time limits with a verdict in the rerun'))
    sums = collections.Counter()
    for series in SERIES:
        c = per[series]
        sums.update(c)
        say('   %-12s %5d %6d %9d %8d  %-16s %-18s %d' % (series, c['sets'], c['units'], c['PV'], c['TM'],
                                                        '%d of %d' % (c['same'], c['records']),
                                                        '%d of %d' % (c['steps_same'], c['steps_old']), c['decided']))
    say('   %-12s %5d %6d %9d %8d  %-16s %-18s %d' % ('total', sums['sets'], sums['units'], sums['PV'], sums['TM'],
                                                    '%d of %d' % (sums['same'], sums['records']),
                                                    '%d of %d' % (sums['steps_same'], sums['steps_old']), sums['decided']))
    n = sums['records']
    say('   same model hash: %d of %d, same time limit: %d of %d, same heap limit of Tamarin: %d of %d'
        % (total['hash'], n, total['limit'], n, total['heap'], sums['TM']))
    for label, title in (('old', 'answers of the first run'), ('new', 'answers of the rerun')):
        say('   %s: %s' % (title, ', '.join('%s %d' % (k, answers[label][k]) for k in sorted(answers[label]))))
    say('   verdicts of the first run: %d, with the same verdict in the rerun: %d, verdicts of the rerun: %d'
        % (total['old_verdicts'], total['repeated'], total['new_verdicts']))
    say('')
    say('2. Records whose status differs: %d' % len(changes))
    for c in changes:
        say('   %s %s, %s on %s (%s): %s at %s s with %s, then %s in %s steps after %s s. Peak of the resident memory: %s MiB at the limit, %s MiB in the rerun.'
            % (c[0], c[1], c[3], c[2], c[4], c[5], c[8], c[9], c[6], c[7], c[11], c[12], c[13]))
    say('')
    say('3. Durations')
    say('   records of the first run with a negative duration: %d (%s)'
        % (sum(negative_old.values()), ', '.join('%s %d' % (s, negative_old[s]) for s in SERIES)))
    if negative_values:
        say('   their durations: %.2f s to %.2f s in the first run, %.2f s to %.2f s in the rerun'
            % (min(negative_values), max(negative_values), min(negative_new_values), max(negative_new_values)))
    say('   records of the rerun with a negative or missing duration: %d' % negative_new)
    say('')
    say('4. Environment of the units')
    say('   runner validation/common/run_set_monotonic.py with the recorded hash: %d of %d units' % (environment['runner'], environment['units']))
    say('   host placeholder: %d of %d units' % (environment['host'], environment['units']))
    say('   sets of the series without an environment record: %d' % environment['sets_without_record'])
    say('   version record of ProVerif equal to the series: %d of %d ProVerif units of the other sets' % (environment['proverif_equal'], environment['proverif_units']))
    say('   version record of Tamarin equal to the series: %d of %d Tamarin units of the other sets' % (environment['tamarin_equal'], environment['tamarin_units']))
    for key in sorted(k for k in environment if isinstance(k, tuple)):
        say('   Tamarin of the rerun: Git revision: %s, Compiled at: %s (%d units)' % (key[1], key[2], environment[key]))
    say('   dates of the environment records: %s to %s' % (min(dates), max(dates)))
    say('')

    # Cross-check of both runs. The rerun needs a copy of each set with its merged records.
    say('5. Inclusion chain and mutation score')
    say('   %-12s %-22s %-22s %s' % ('series', 'records with a verdict', 'excluded pairs', 'same pairs'))
    scratch = tempfile.mkdtemp(prefix='monotonic-rerun-')
    score_lines = {}
    try:
        for series in SERIES:
            old_pairs, new_pairs, old_conclusive, new_conclusive = [], [], 0, 0
            for (s, name), new in merged.items():
                if s != series:
                    continue
                base = series_directory(series, name)
                first = xcheck.check_set(base, {})
                copy = os.path.join(scratch, series, name)
                shutil.copytree(base, copy, ignore=shutil.ignore_patterns('results'))
                os.makedirs(os.path.join(copy, 'results'))
                for tool, filename, _ in TOOLS:
                    with open(os.path.join(copy, 'results', filename), 'w', encoding='utf-8') as handle:
                        for record, _ in new[tool].values():
                            handle.write(json.dumps(record) + '\n')
                second = xcheck.check_set(copy, {})
                old_conclusive += first['conclusive']
                new_conclusive += second['conclusive']
                old_pairs += [(name, p['property'], p['holds_on'], p['trace_on']) for p in first['excluded_pairs']]
                new_pairs += [(name, p['property'], p['holds_on'], p['trace_on']) for p in second['excluded_pairs']]
            say('   %-12s %-22s %-22s %s' % (series, '%d and %d' % (old_conclusive, new_conclusive),
                                           '%d and %d' % (len(old_pairs), len(new_pairs)), 'yes' if sorted(old_pairs) == sorted(new_pairs) else 'NO'))
            if sorted(old_pairs) != sorted(new_pairs):
                problems.append('%s: the excluded pairs of the two runs differ' % series)
        score = os.path.join(VALIDATION, 'V4-mutation', 'score.py')
        for label, root in (('first run', os.path.join(VALIDATION, 'V4-mutation', 'sets')), ('rerun', os.path.join(scratch, 'V4-mutation'))):
            table = os.path.join(scratch, label.replace(' ', '_') + '.tsv')
            result = subprocess.run([sys.executable, '-B', score, root, '--out', table], capture_output=True, text=True)
            summary = [line for line in result.stdout.splitlines() if line.startswith('# mutants')]
            with open(table, encoding='utf-8') as handle:
                score_lines[label] = handle.read().splitlines()
            say('   series V4, %s: %s' % (label, summary[-1][2:] if summary else 'no summary'))
        differing = [(a, b) for a, b in zip(score_lines['first run'], score_lines['rerun']) if a != b]
        say('   rows of the score table that differ: %d' % len(differing))
        for a, b in differing:
            say('      first run: %s' % ' '.join(a.split('\t')))
            say('      rerun:     %s' % ' '.join(b.split('\t')))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    say('')

    say('6. Raw result lines')
    raw_path = os.path.join(HERE, 'records', 'raw-result-lines.tsv')
    raw_rows = raw_equal = 0
    with open(raw_path, encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle, delimiter='\t'):
            raw_rows += 1
            tool = 'PV' if row['tool'] == 'ProVerif' else 'TM'
            entry = merged.get((row['series'], row['set']), {}).get(tool, {}).get((row['model'], row['property']))
            raw_equal += bool(entry) and entry[0]['verdict'] == row['verdict'] and entry[1] == row['unit'] and bool(row['result_line'].strip())
    say('   rows of records/raw-result-lines.tsv: %d, with the job, the unit and the answer of a unit record: %d' % (raw_rows, raw_equal))
    say('')

    only_limits = all(c[5] == 'TIMEOUT' and c[6] in VERDICTS for c in changes)
    good = (not problems and total['repeated'] == total['old_verdicts'] and sums['steps_same'] == sums['steps_old']
            and total['hash'] == n and total['limit'] == n and total['heap'] == sums['TM'] and only_limits
            and negative_new == 0 and raw_rows == raw_equal == n and environment['runner'] == environment['units'])
    for line in problems:
        say('   PROBLEM: ' + line)
    if good:
        say('REPEATED: all %d verdicts of the first run and all %d answers "cannot be proved" return in the rerun, all %d '
            'numbers of steps are equal, and %d time limits of Tamarin end with a verdict.'
            % (total['old_verdicts'], answers['new']['cannot'], sums['steps_old'], len(changes)))
    else:
        say('DIFFERENCE: the rerun does not repeat the first run in the sense of this script.')
    text = '\n'.join(out) + '\n'
    sys.stdout.write(text)
    if write:
        with open(os.path.join(HERE, 'records', 'summary.txt'), 'w', encoding='utf-8') as handle:
            handle.write(text)
        with open(os.path.join(HERE, 'records', 'comparison.tsv'), 'w', encoding='utf-8', newline='') as handle:
            writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
            writer.writerow(('series', 'set', 'tool', 'model', 'property', 'model_sha256', 'timeout_s', 'heap', 'first_status',
                             'rerun_status', 'first_steps', 'rerun_steps', 'first_seconds', 'rerun_seconds', 'first_rc', 'rerun_rc', 'unit'))
            writer.writerows(rows)
        with open(os.path.join(HERE, 'records', 'changes.tsv'), 'w', encoding='utf-8', newline='') as handle:
            writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
            writer.writerow(('series', 'set', 'model', 'property', 'quantifier', 'first_status', 'rerun_status', 'rerun_steps', 'timeout_s',
                             'heap', 'first_seconds', 'rerun_seconds', 'first_rss_max_mb', 'rerun_rss_max_mb', 'unit'))
            writer.writerows(changes)
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
