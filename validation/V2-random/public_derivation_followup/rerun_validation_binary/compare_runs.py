#!/usr/bin/env python3
"""Compare the two runs of the public-derivation follow-up of the random models.

    python3 -B validation/V2-random/public_derivation_followup/rerun_validation_binary/compare_runs.py [--no-write]

The first run lies in ../sets and used the second Tamarin binary of release
1.12.0. The second run lies in sets and used the binary of the validation
series. The script starts no prover. It compares

  1. the generated files of both runs with each other and with
     ../models.sha256,
  2. every ProVerif and every Tamarin record of both runs,
  3. the environment records of both runs with the records of series V2,
  4. the cells of series V2 that have a verdict only in the follow-up,
  5. the sums of the measured times.

It prints the comparison and writes records/comparison.txt. With --no-write
it writes no file. The exit status is 0 if the two runs agree in every
answer, in every number of steps and in every model hash, and 1 otherwise.
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(FIRST, '..', '..', '..'))
V2 = os.path.join(ROOT, 'validation', 'V2-random', 'sets')
RUNNER = os.path.join(ROOT, 'validation', 'common', 'run_set_monotonic.py')
DECIDED = ('true', 'false', 'verified', 'falsified')
TOOLS = (('pv_results.jsonl', 'query', 'ProVerif'), ('tam_results.jsonl', 'lemma', 'Tamarin'))


def sha256(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def records(path, key):
    """Rows of a record file. If a job has several records, the last one counts."""
    table, rows = {}, 0
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            if line.strip():
                record = json.loads(line)
                table[(record['model'], record[key])] = record
                rows += 1
    return table, rows


def environment(directory):
    with open(os.path.join(directory, 'results', 'environment.json'), encoding='utf-8') as handle:
        return json.load(handle)


def build(version):
    revision = re.search(r'Git revision: ([^|]*)', version)
    compiled = re.search(r'Compiled at: ([^|]*)', version)
    return f'Git revision: {revision.group(1).strip()}, Compiled at: {compiled.group(1).strip()}'


def main():
    write = '--no-write' not in sys.argv[1:]
    out, problems = [], []
    names = sorted(os.listdir(os.path.join(HERE, 'sets')))
    if names != sorted(os.listdir(os.path.join(FIRST, 'sets'))):
        problems.append('the two runs hold different sets')

    # 1. generated files
    listed = {}
    with open(os.path.join(FIRST, 'models.sha256'), encoding='utf-8') as handle:
        for line in handle:
            digest, name = line.split()
            listed[name] = digest
    files = identical = in_list = 0
    for name in names:
        for file in sorted(os.listdir(os.path.join(HERE, 'sets', name))):
            path = os.path.join(HERE, 'sets', name, file)
            if not os.path.isfile(path):
                continue
            files += 1
            other = os.path.join(FIRST, 'sets', name, file)
            digest = sha256(path)
            same = os.path.isfile(other) and sha256(other) == digest
            identical += same
            in_list += listed.get(f'sets/{name}/{file}') == digest
            if not same:
                problems.append(f'{name}/{file}: generated file differs between the runs')
    if files != len(listed) or in_list != files:
        problems.append('the generated files differ from ../models.sha256')

    # 2. records
    count = collections.Counter()
    answers = collections.Counter()
    seconds = {'first': collections.Counter(), 'second': collections.Counter()}
    only_now = []
    for name in names:
        prefix = name[:-len('_pub')].upper()
        for file, key, tool in TOOLS:
            first, rows_first = records(os.path.join(FIRST, 'sets', name, 'results', file), key)
            second, rows_second = records(os.path.join(HERE, 'sets', name, 'results', file), key)
            count[tool, 'first'] += rows_first
            count[tool, 'second'] += rows_second
            if rows_first != len(first) or rows_second != len(second):
                problems.append(f'{name}: a job of {tool} has several records')
            if set(first) != set(second):
                problems.append(f'{name}: the two runs hold different jobs of {tool}')
            for job in sorted(set(first) & set(second)):
                a, b = first[job], second[job]
                answers[b['verdict']] += 1
                fields = ['verdict', 'rc', 'sha256', 'timeout_s']
                if tool == 'Tamarin':
                    fields += ['quantifier', 'steps', 'raw', 'heap_cap']
                for field in fields:
                    if a.get(field) == b.get(field):
                        count[tool, field] += 1
                    else:
                        problems.append(f'{job[0]} {job[1]}: {field} is {a.get(field)!r} in the first run and {b.get(field)!r} in the second')
            for label, table in (('first', first), ('second', second)):
                if tool == 'ProVerif':
                    for model in {job[0] for job in table}:
                        seconds[label][tool] += max(float(r['seconds']) for job, r in table.items() if job[0] == model)
                else:
                    seconds[label][tool] += sum(float(r['seconds']) for r in table.values())
            # cells of series V2 with a verdict only in the follow-up
            before, _ = records(os.path.join(V2, name[:-len('_pub')], 'results', file), key)
            for (model, prop), old in sorted(before.items()):
                job = (model.replace(prefix, prefix + '_PUB', 1), prop)
                if old['verdict'] not in DECIDED and job in second and second[job]['verdict'] in DECIDED:
                    only_now.append((job, first.get(job, {}), second[job]))

    # 3. environment
    builds = {label: collections.Counter() for label in ('series V2', 'first run', 'second run')}
    env = collections.Counter()
    runner = sha256(RUNNER)
    for name in names:
        v2 = environment(os.path.join(V2, name[:-len('_pub')]))
        first = environment(os.path.join(FIRST, 'sets', name))
        second = environment(os.path.join(HERE, 'sets', name))
        for label, record in (('series V2', v2), ('first run', first), ('second run', second)):
            builds[label][build(record['tamarin'])] += 1
        for label, record in (('first', first), ('second', second)):
            env[label, 'tamarin'] += record['tamarin'] == v2['tamarin']
            env[label, 'proverif'] += record['proverif'] == v2['proverif']
            env[label, 'runner'] += record['script_sha256'] == runner
            env[label, 'limits'] += record['limits'] == first['limits']
            env[label, 'host'] += record['host'] == 'host-redacted'
    total = len(names)
    if env['second', 'tamarin'] != total or env['first', 'tamarin'] != 0:
        problems.append('the Tamarin version records do not separate the two runs as described')
    for label in ('first', 'second'):
        if not (env[label, 'proverif'] == env[label, 'runner'] == env[label, 'limits'] == env[label, 'host'] == total):
            problems.append(f'environment records of the {label} run differ in ProVerif, runner, limits or host placeholder')

    pv, tm = 'ProVerif', 'Tamarin'
    out.append('Two runs of the public-derivation follow-up of the random models of series V2')
    out.append('first run: ../sets, second run: sets')
    out.append('')
    out.append('1. Model sets and generated files')
    out.append(f'   sets in both runs: {total}')
    out.append(f'   generated files: {files}, byte-identical in both runs: {identical}, equal to ../models.sha256: {in_list}')
    out.append('')
    out.append('2. Records')
    out.append(f'   ProVerif records: {count[pv, "first"]} and {count[pv, "second"]}, same answer: {count[pv, "verdict"]}')
    out.append(f'   Tamarin records: {count[tm, "first"]} and {count[tm, "second"]}, same result: {count[tm, "verdict"]}, '
               f'same quantifier: {count[tm, "quantifier"]}, same number of steps: {count[tm, "steps"]}, same result line: {count[tm, "raw"]}')
    out.append(f'   same model hash: {count[pv, "sha256"] + count[tm, "sha256"]}, same time limit: {count[pv, "timeout_s"] + count[tm, "timeout_s"]}, '
               f'same exit code: {count[pv, "rc"] + count[tm, "rc"]}, same heap limit of Tamarin: {count[tm, "heap_cap"]}')
    order = ['true', 'false', 'cannot', 'verified', 'falsified']
    order += sorted(k for k in answers if k not in order)
    out.append('   answers of the second run: ' + ', '.join(f'{k} {answers[k]}' for k in order if answers[k]))
    out.append('')
    out.append('3. Environment')
    for label in ('series V2', 'first run', 'second run'):
        for text, sets in sorted(builds[label].items()):
            out.append(f'   Tamarin of the {label}: {text} ({sets} sets)' if label != 'series V2' else f'   Tamarin of {label}: {text} ({sets} sets)')
    out.append(f'   version record of Tamarin equal to series V2: first run {env["first", "tamarin"]} of {total}, second run {env["second", "tamarin"]} of {total}')
    out.append(f'   version record of ProVerif equal to series V2: first run {env["first", "proverif"]} of {total}, second run {env["second", "proverif"]} of {total}')
    out.append(f'   runner validation/common/run_set_monotonic.py with the recorded hash: first run {env["first", "runner"]} of {total}, second run {env["second", "runner"]} of {total}')
    out.append(f'   same limits as the first run: {env["second", "limits"]} of {total}, host placeholder in both runs: {min(env["first", "host"], env["second", "host"])} of {total}')
    out.append('')
    out.append('4. Cells of series V2 with a verdict only in the follow-up')
    for (model, prop), a, b in only_now:
        out.append(f'   {model} {prop}: {b["verdict"]}, {b.get("steps")} steps, {a.get("seconds")} s in the first run and {b["seconds"]} s in the second')
    out.append(f'   cells: {len(only_now)}')
    out.append('')
    out.append('5. Time')
    out.append(f'   sum of the ProVerif file seconds: {seconds["first"][pv]:.1f} in the first run and {seconds["second"][pv]:.1f} in the second')
    out.append(f'   sum of the Tamarin lemma seconds: {seconds["first"][tm]:.1f} in the first run and {seconds["second"][tm]:.1f} in the second')
    out.append('')
    if problems:
        out.append(f'DIFFERENCES: {len(problems)}')
        out.extend('   ' + problem for problem in problems[:200])
    else:
        out.append(f'AGREEMENT: the two runs return the same answer in all {count[pv, "verdict"] + count[tm, "verdict"]} records, '
                   f'the same number of steps in all {count[tm, "steps"]} Tamarin results and the same hash for every model file.')
    text = '\n'.join(out) + '\n'
    sys.stdout.write(text)
    if write:
        os.makedirs(os.path.join(HERE, 'records'), exist_ok=True)
        with open(os.path.join(HERE, 'records', 'comparison.txt'), 'w', encoding='utf-8') as handle:
            handle.write(text)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
