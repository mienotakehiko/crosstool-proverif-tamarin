#!/usr/bin/env python3
"""Check the records of the probe with GSVerif.

    python3 -B validation/linear_followup/gsverif_probe/check_probe.py

The probe gave GSVerif a small control and four inputs that derive from the
generated linear file of LMS(1,1). The script starts no tool. It checks that

  1. the input a_asis.pv equals the generated file of series V1 and the
     recorded hash, and the inputs b, c and d derive from it by the edits
     that the README states,
  2. the stage table agrees with the logs of GSVerif and of ProVerif, and
     each diagnostic of GSVerif names a line of a query,
  3. the table of result lines equals the result lines of the ProVerif logs.

It also counts the generated ProVerif files of the series V1 and V2 whose
queries use the two forms that GSVerif rejected. It prints a summary. The
exit status is 0 if every check passes.
"""
import csv
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
GENERATED = os.path.join(ROOT, 'validation', 'V1-families', 'sets', 'lms_h1w1', 'LMS_H1W1_PV_lin.pv')
CASES = ('control', 'a_asis', 'b_noprecise', 'c_notime', 'd_cell')
DECLARATION = re.compile(r'^(query|free|fun|event|let|process|type|const|reduc|equation|table|not|set|channel)\b')
QUERY = '  event(Sign(I, q, a1)) && event(Sign(I, q, a2)) ==> a1 = a2.'


def read(*parts):
    with open(os.path.join(HERE, *parts), encoding='utf-8', errors='replace') as handle:
        return handle.read()


def sha256(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def in_query(case, number):
    """True if line `number` of the input belongs to a declaration that starts with the keyword query."""
    lines = read('inputs', case + '.pv').split('\n')
    for index in range(number - 1, -1, -1):
        found = DECLARATION.match(lines[index])
        if found:
            return found.group(1) == 'query'
    return False


def main():
    problems = []
    out = []
    say = out.append
    provenance = json.loads(read('records', 'provenance.json'))
    say('Probe with GSVerif on the linear file of LMS(1,1)')
    say('GSVerif: commit %s, build exit code %s, SHA-256 of the binary %s'
        % (read('records', 'source-commit.txt').strip(), read('records', 'build.exit').strip(), provenance['gsverif_sha256']))
    say('ProVerif: %s' % read('records', 'proverif-version.txt').splitlines()[0].strip())
    say('limit per command: %s s' % provenance['per_command_limit_s'])
    say('')

    # 1. Inputs
    a = read('inputs', 'a_asis.pv')
    options = a.count(' [precise]')
    b = a.replace(' [precise]', '')
    lines = b.split('\n')
    lines[17] = lines[17].replace(', i:time, j:time;', ';')
    lines[18] = QUERY
    c = '\n'.join(lines)
    d = c.replace('new st: channel;', 'new st: channel [cell];')
    same_generated = sha256(os.path.join(HERE, 'inputs', 'a_asis.pv')) == sha256(GENERATED) == provenance['model_sha256']
    checks = (
        ('a_asis.pv equals the generated file LMS_H1W1_PV_lin.pv of series V1 and the recorded hash', same_generated),
        ('b_noprecise.pv is a_asis.pv without its %d options [precise]' % options, read('inputs', 'b_noprecise.pv') == b and options == 3),
        ('c_notime.pv also states the uniqueness query on values, without temporal variables', read('inputs', 'c_notime.pv') == c and c != b),
        ('d_cell.pv also declares the state channel with the option [cell]', read('inputs', 'd_cell.pv') == d and d != c),
    )
    say('1. Inputs')
    for text, good in checks:
        say('   %s: %s' % (text, 'yes' if good else 'NO'))
        if not good:
            problems.append(text)
    say('')

    # 2. Stages
    stages = {}
    with open(os.path.join(HERE, 'records', 'stages.tsv'), encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle, delimiter='\t'):
            stages[(row['case'], row['stage'])] = row
    say('2. Stages')
    translated = stopped = 0
    for case in CASES:
        log = read('logs', case, 'gs.log')
        gs = stages[(case, 'GS')]
        error = re.search(r'File "input\.pv", line (\d+), character (\d+) - line \d+, character (\d+):\s*\nError: (.*)', log)
        output = os.path.isfile(os.path.join(HERE, 'logs', case, 'out.pv'))
        direct = stages.get((case, 'PV-direct'))
        parts = []
        if direct:
            found = len(re.findall(r'^RESULT', read('logs', case, 'pv_direct.log'), re.M))
            parts.append('ProVerif alone: %d result lines' % found)
            if str(found) != direct['RESULT_lines_or_GS_files'] or direct['exit'] != '0':
                problems.append('%s: ProVerif alone' % case)
        else:
            parts.append('ProVerif alone: not run')
        if gs['exit'] == '0':
            translated += 1
            parts.append('GSVerif: exit code 0, output file written')
            after = stages[(case, 'PV-after-GS')]
            found = len(re.findall(r'^RESULT', read('logs', case, 'pv_out.pv.log'), re.M))
            parts.append('ProVerif on the output: %d result lines' % found)
            if not output or 'Translation complete' not in log or str(found) != after['RESULT_lines_or_GS_files']:
                problems.append('%s: translation' % case)
        else:
            stopped += 1
            if not error or output or not in_query(case, int(error.group(1))):
                problems.append('%s: diagnostic of GSVerif' % case)
                parts.append('GSVerif: exit code %s' % gs['exit'])
            else:
                parts.append('GSVerif: exit code %s, line %s of a query, characters %s to %s: %s, no output file'
                             % (gs['exit'], error.group(1), error.group(2), error.group(3), error.group(4).strip()))
        say('   %-12s %s' % (case, '. '.join(parts)))
    say('')

    # 3. Result lines
    table = {}
    rows = 0
    with open(os.path.join(HERE, 'records', 'result-lines.tsv'), encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle, delimiter='\t'):
            rows += 1
            name = 'pv_direct.log' if row['stage'] == 'PV-direct' else 'pv_out.pv.log'
            table.setdefault((row['case'], name), []).append(row['result'])
    equal = True
    for (case, name), lines in table.items():
        actual = [line.rstrip() for line in read('logs', case, name).splitlines() if line.startswith('RESULT')]
        equal = equal and actual == lines
    say('3. Result lines')
    say('   rows of records/result-lines.tsv: %d, equal to the result lines of the ProVerif logs: %s' % (rows, 'yes' if equal else 'NO'))
    if not equal:
        problems.append('result lines')
    say('')
    # 4. Query forms of the generated files
    files = conjunction = temporal = 0
    for pattern in ('V1-families/sets/*/*_PV_*.pv', 'V2-random/sets/*/*_PV_*.pv'):
        for path in sorted(glob.glob(os.path.join(ROOT, 'validation', pattern))):
            with open(path, encoding='utf-8') as handle:
                queries = re.findall(r'^query\b[^;]*;(.*?)\.\s*$', handle.read(), re.M | re.S)
            files += 1
            conjunction += any('&&' in query.split('==>')[0] for query in queries if '==>' in query)
            temporal += any('@' in query for query in queries)
    say('4. Query forms in the generated ProVerif files of the series V1 and V2')
    say('   files: %d, with a conjunction of events as the premise of a query: %d, with temporal variables: %d' % (files, conjunction, temporal))
    say('')
    for line in problems:
        say('   PROBLEM: ' + line)
    if not problems and translated == 1 and stopped == 4:
        say('PROBE: GSVerif translates the control and stops on all four inputs of LMS(1,1) at a query, without an output file.')
    else:
        say('DIFFERENCE: the records do not show the result that the README states.')
    sys.stdout.write('\n'.join(out) + '\n')
    return 0 if not problems and translated == 1 and stopped == 4 else 1


if __name__ == '__main__':
    sys.exit(main())
