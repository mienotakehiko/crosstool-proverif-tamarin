#!/usr/bin/env python3
"""Summarize the probe of the linearity statement.

    python3 -B summarize_probe.py DIRECTORY [--no-write]

DIRECTORY is this directory of the repository or the work directory of a new
run. The script reads the ProVerif records under DIRECTORY/sets/<set>/results/
and DIRECTORY/probe.tsv. It prints the summary and writes it to
DIRECTORY/records/summary.txt, together with DIRECTORY/records/cells.tsv,
which holds one row per model set. With --no-write it prints the summary and
writes no file. The script starts no prover. For the records of this
repository, the call is

    python3 -B validation/linear_followup/linearity_probe/summarize_probe.py validation/linear_followup/linearity_probe --no-write

A work directory holds the raw outputs of ProVerif under
DIRECTORY/sets/<set>/results/out/. The script then reads every output, counts
the derivations that ProVerif displays and writes
DIRECTORY/records/raw-verdict-lines.tsv with one row per file. The repository
holds this table and not the raw outputs, and the script then takes the counts
of sections 2 and 5 from the table.

The kit of the probe stated three expectations before the runs.

  E1  linq     ProVerif answers "cannot be proved" on every file.
  E2  linqind  ProVerif answers "cannot be proved" on every file.
  E3  repq     ProVerif answers "false" on every file, with a trace.

The exit status is 0 if every file has an outcome, and 1 otherwise. A failed
expectation changes the text of the summary and not the exit status.
"""
import collections
import hashlib
import json
import os
import re
import sys

VARIANTS = ('linq', 'linqind', 'repq')
EXPECTED = {'linq': 'cannot', 'linqind': 'cannot', 'repq': 'false'}
OUTCOMES = ('true', 'false', 'cannot', 'TIMEOUT', 'ERROR', 'missing')
RAW_HEADER = ('set', 'model', 'verdict', 'source_path_in_work_directory', 'source_sha256', 'trace_found',
              'derivations', 'derivations_with_double_reception', 'derivations_without_trace', 'result_line')
NO_TRACE = 'Could not find a trace corresponding to this derivation.'
USE = re.compile(r'So event StampUse\((\S+?),(\S+?)\) may be executed')
RECEPTION = re.compile(r'The message (\(.*?\)) that may be sent on channel (\S+) by (\d+) may be received at input \{(\d+)\}')


def last_records(path):
    records = {}
    if os.path.exists(path):
        with open(path, encoding='utf-8') as handle:
            for line in handle:
                line = line.strip()
                if line:
                    record = json.loads(line)
                    records[(record['model'], record['query'])] = record
    return records


def double_reception(derivation):
    """True if two events StampUse with different names stem from one stamped message at one input."""
    uses = collections.defaultdict(set)
    for step in re.split(r'\n(?=\d+\. )', derivation):
        for event in USE.finditer(step):
            stamp, name = event.group(1), event.group(2)
            sources = [m for m in RECEPTION.findall(step) if m[0].startswith('(' + stamp + ',')]
            if sources:
                uses[stamp].add((name, sources[0][0], sources[0][3]))
    return any(len({name for name, _, _ in found}) == 2 and len({(message, at) for _, message, at in found}) == 1
               for found in uses.values())


def read_output(text):
    """Counts of one raw output: displayed derivations, those with a double reception, those without a trace."""
    body = text[text.index('-- Query'):] if '-- Query' in text else text
    derivations = [block.split('\ngoal reachable:')[0] for block in body.split('\nDerivation:\n')[1:]]
    return len(derivations), sum(1 for d in derivations if double_reception(d)), body.count(NO_TRACE)


def main():
    arguments = [a for a in sys.argv[1:] if a != '--no-write']
    write = '--no-write' not in sys.argv[1:]
    if len(arguments) != 1:
        sys.exit(__doc__)
    work = arguments[0]
    rows = []
    with open(os.path.join(work, 'probe.tsv'), encoding='ascii') as handle:
        for line in handle:
            if not line.startswith('#') and line.strip():
                rows.append(line.rstrip('\n').split('\t'))
    cells, raw = [], []
    counts = {v: {s: collections.Counter() for s in ('V1', 'V2')} for v in VARIANTS}
    seconds = collections.Counter()
    slowest = {v: (0.0, '') for v in VARIANTS}
    for series, name, stem, outputs, _control in rows:
        records = last_records(os.path.join(work, 'sets', name, 'results', 'pv_results.jsonl'))
        cell = {'series': series, 'set': name, 'state_outputs': outputs}
        for variant in VARIANTS:
            model = f'{stem}_PV_{variant}'
            found = [r for (m, _q), r in records.items() if m == model]
            if len(found) == 1 and found[0]['query'] in ('linearity', '*'):
                outcome, used = found[0]['verdict'], float(found[0]['seconds'])
            elif not found:
                outcome, used = 'missing', 0.0
            else:
                outcome, used = 'ERROR', 0.0
            cell[variant] = outcome
            cell[variant + '_seconds'] = f'{used:.2f}'
            counts[variant][series][outcome] += 1
            seconds[variant] += used
            if used > slowest[variant][0]:
                slowest[variant] = (used, name)
            source = os.path.join(work, 'sets', name, 'results', 'out', model + '.pvout')
            if os.path.exists(source):
                with open(source, 'rb') as handle:
                    data = handle.read()
                text = data.decode('utf-8', errors='replace')
                lines = re.findall(r'^(RESULT .* (?:is true|is false|cannot be proved)\.)$', text, re.M)
                trace = 'yes' if 'A trace has been found.' in text else 'no'
                shown, double, without = read_output(text)
                raw.append((name, model, outcome, f'sets/{name}/results/out/{model}.pvout',
                            hashlib.sha256(data).hexdigest(), trace, str(shown),
                            str(double) if variant != 'repq' else '-', str(without), lines[0] if lines else ''))
        cells.append(cell)
    table = os.path.join(work, 'records', 'raw-verdict-lines.tsv')
    from_outputs = bool(raw)
    if not raw and os.path.exists(table):
        with open(table, encoding='utf-8') as handle:
            header = handle.readline().rstrip('\n').split('\t')
            if tuple(header) != RAW_HEADER:
                sys.exit(f'{table}: unexpected header')
            raw = [tuple(line.rstrip('\n').split('\t')) for line in handle if line.strip()]
        verdicts = {(c['set'], v): c[v] for c in cells for v in VARIANTS}
        for row in raw:
            if verdicts.get((row[0], row[1].rsplit('_PV_', 1)[1])) != row[2]:
                sys.exit(f'{table}: the row of {row[1]} contradicts the record of the runner')

    out = []
    total = len(rows)
    out.append('Probe of the linearity statement as a ProVerif query')
    out.append(f'model sets: {total} (V1 {sum(1 for r in rows if r[0] == "V1")}, V2 {sum(1 for r in rows if r[0] == "V2")}), '
               f'files: {total * len(VARIANTS)}')
    out.append('')
    out.append('1. Outcomes per variant')
    out.append(f'   {"variant":<8} {"series":<6} ' + ' '.join(f'{o:>8}' for o in OUTCOMES))
    for variant in VARIANTS:
        for series in ('V1', 'V2'):
            out.append(f'   {variant:<8} {series:<6} ' + ' '.join(f'{counts[variant][series][o]:>8}' for o in OUTCOMES))
        both = counts[variant]['V1'] + counts[variant]['V2']
        out.append(f'   {variant:<8} {"both":<6} ' + ' '.join(f'{both[o]:>8}' for o in OUTCOMES))
    out.append('')
    out.append('2. Expectations stated before the runs')
    labels = {'linq': 'E1', 'linqind': 'E2', 'repq': 'E3'}
    wording = {'cannot': 'cannot be proved', 'false': 'false'}
    for variant in VARIANTS:
        expected = EXPECTED[variant]
        deviations = [c for c in cells if c[variant] != expected]
        verdict = 'holds' if not deviations else f'fails on {len(deviations)} of {total} files'
        out.append(f'   {labels[variant]} {variant}: "{wording[expected]}" on every file. {verdict}.')
        for cell in deviations[:25]:
            out.append(f'      {cell["set"]}: {cell[variant]}')
        if len(deviations) > 25:
            out.append(f'      ... and {len(deviations) - 25} further files')
    traces = [r for r in raw if r[1].endswith('_PV_repq')]
    if traces:
        with_trace = sum(1 for r in traces if r[5] == 'yes')
        out.append(f'   control outputs read: {len(traces)}, with the line "A trace has been found.": {with_trace}')
    out.append('')
    out.append('3. Time')
    for variant in VARIANTS:
        out.append(f'   {variant:<8} sum of the file seconds {seconds[variant]:.1f}, '
                   f'slowest file {slowest[variant][0]:.2f} s ({slowest[variant][1] or "-"})')
    out.append('')
    proved = [c['set'] for c in cells if c['linq'] == 'true' or c['linqind'] == 'true']
    refuted = [c['set'] for c in cells if c['linq'] == 'false' or c['linqind'] == 'false']
    undecided = [c['set'] for c in cells
                 if any(c[v] in ('TIMEOUT', 'ERROR', 'missing') for v in VARIANTS)]
    out.append('4. Reading')
    if refuted:
        out.append(f'   ProVerif reports a trace against the linearity statement on {len(refuted)} linear file(s). '
                   'This contradicts the hand proof of the axiom and needs a diagnosis.')
    elif proved:
        out.append(f'   ProVerif proves the linearity statement on {len(proved)} linear file(s). '
                   'On these files the axiom can become a proved lemma.')
    else:
        out.append('   ProVerif proves the linearity statement on no linear file.')
    if undecided:
        out.append(f'   files without an outcome: {len(undecided)} set(s) affected ({", ".join(undecided[:10])})')
    if raw:
        out.append('')
        out.append('5. Derivations that ProVerif displays for the linear files')
        for variant in ('linq', 'linqind'):
            mine = [r for r in raw if r[1].endswith('_PV_' + variant)]
            shown = sum(int(r[6]) for r in mine)
            double = sum(int(r[7]) for r in mine)
            without = sum(int(r[8]) for r in mine)
            traced = sum(1 for r in mine if r[5] == 'yes')
            out.append(f'   {variant:<8} outputs {len(mine)}, derivations {shown}, with one stamped message that two copies '
                       f'of the state input receive {double}, without a reconstructed trace {without}, outputs with a trace {traced}')
    text = '\n'.join(out) + '\n'
    sys.stdout.write(text)
    if write:
        records = os.path.join(work, 'records')
        os.makedirs(records, exist_ok=True)
        with open(os.path.join(records, 'summary.txt'), 'w', encoding='utf-8') as handle:
            handle.write(text)
        columns = ('series', 'set', 'state_outputs') + tuple(x for v in VARIANTS for x in (v, v + '_seconds'))
        with open(os.path.join(records, 'cells.tsv'), 'w', encoding='utf-8') as handle:
            handle.write('# ' + '\t'.join(columns) + '\n')
            for cell in cells:
                handle.write('\t'.join(str(cell[c]) for c in columns) + '\n')
        if from_outputs:
            with open(table, 'w', encoding='utf-8') as handle:
                handle.write('\n'.join('\t'.join(row) for row in [RAW_HEADER] + raw) + '\n')
    sys.exit(1 if undecided else 0)


if __name__ == '__main__':
    main()
