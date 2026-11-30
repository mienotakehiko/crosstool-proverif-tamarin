#!/usr/bin/env python3
"""Summarize the linear-encoding follow-up of the series V1 and V2.

    python3 -B summarize_linear.py REPOSITORY WORKDIR [--no-write]

The script reads the ProVerif records under WORKDIR/sets/<set>/results/ and
the archived records of the series under REPOSITORY/validation. It prints the
summary and writes it to WORKDIR/records/summary.txt, together with
WORKDIR/records/cells.tsv, which holds one row per property. If the raw
outputs of ProVerif lie under WORKDIR/sets/<set>/results/out/, it also writes
WORKDIR/records/raw-verdict-lines.tsv with the verdict line and the SHA-256
hash of the complete output of every query. With --no-write it prints the
summary and writes no file. For the records of this repository, the call is

    python3 -B validation/linear_followup/summarize_linear.py . validation/linear_followup --no-write

Every verdict becomes one of three outcomes.
  H  the model has no trace of the kind that the property describes
  W  the model has such a trace (an attack or a witness of reachability)
  N  no outcome (cannot be proved, time limit or error)

Three checks decide the exit status.
  1. The control repeats every archived verdict of the linear encoding.
  2. No outcome of a variant contradicts the archived Tamarin outcome on T.
  3. No outcome of a variant contradicts the archived outcome of the control.
The status is 0 if all three hold and 1 otherwise.
"""
import collections
import hashlib
import json
import os
import re
import sys

SERIES = (('V1', os.path.join('validation', 'V1-families', 'sets')),
          ('V2', os.path.join('validation', 'V2-random', 'sets')))
VARIANTS = ('lin', 'linind', 'linax')
LABEL = {'lin': 'control (archived file)', 'linind': 'option [induction]', 'linax': 'stamps and axiom'}


def last_records(path, key):
    """Records of a result file. If a job has several records, the last one counts."""
    last = {}
    if os.path.exists(path):
        with open(path, encoding='utf-8') as handle:
            for line in handle:
                if line.strip():
                    record = json.loads(line)
                    last[(record['model'], record[key])] = record
    return last


def pv_outcome(verdict):
    return {'true': 'H', 'false': 'W'}.get(verdict, 'N')


def tam_outcome(record):
    if record is None:
        return 'N'
    exists = record.get('quantifier') == 'exists-trace'
    if record['verdict'] == 'verified':
        return 'W' if exists else 'H'
    if record['verdict'] == 'falsified':
        return 'H' if exists else 'W'
    return 'N'


def raw_lines(work, cells):
    """Rows of raw-verdict-lines.tsv from the raw outputs, if a work directory holds them."""
    rows = []
    verdict_of = {'is true': 'true', 'is false': 'false', 'cannot be proved': 'cannot'}
    for name in sorted({row['set'] for row in cells}):
        setdir = os.path.join(work, 'sets', name)
        out = os.path.join(setdir, 'results', 'out')
        if not os.path.isdir(out):
            continue
        for file in sorted(f for f in os.listdir(setdir) if f.endswith('.pv')):
            model = file[:-3]
            source = os.path.join(out, model + '.pvout')
            if not os.path.exists(source):
                continue
            with open(os.path.join(setdir, file), encoding='utf-8') as handle:
                names = re.findall(r'^\(\* (\w+) \*\)\nquery', handle.read(), re.M)
            with open(source, 'rb') as handle:
                data = handle.read()
            text = data.decode('utf-8', errors='replace')
            found = re.findall(r'^(RESULT .* (is true|is false|cannot be proved)\.)$', text, re.M)
            summary = text[text.rfind('Verification summary:'):]
            axiom = '-'
            if model.endswith('_PV_linax'):
                axiom = 'yes' if 'Associated axiom(s):' in summary and 'StampUse' in summary else 'no'
            digest = hashlib.sha256(data).hexdigest()
            for index, prop in enumerate(names):
                line, verdict = (found[index][0], verdict_of[found[index][1]]) if index < len(found) else ('', 'none')
                rows.append((name, model, prop, verdict, f'sets/{name}/results/out/{model}.pvout', digest, axiom, line))
    return rows


def main():
    arguments = [a for a in sys.argv[1:] if a != '--no-write']
    write = '--no-write' not in sys.argv[1:]
    if len(arguments) != 2:
        sys.exit(__doc__)
    repository, work = arguments
    cells = []
    seconds = collections.Counter()
    for series, relative in SERIES:
        root = os.path.join(repository, relative)
        for name in sorted(os.listdir(root)):
            old_pv = last_records(os.path.join(root, name, 'results', 'pv_results.jsonl'), 'query')
            old_tm = last_records(os.path.join(root, name, 'results', 'tam_results.jsonl'), 'lemma')
            new_pv = last_records(os.path.join(work, 'sets', name, 'results', 'pv_results.jsonl'), 'query')
            stems = sorted({model[:-len('_PV_lin')] for model, _ in old_pv if model.endswith('_PV_lin')})
            if len(stems) != 1:
                sys.exit(f'{name}: no archived record of the linear encoding')
            stem = stems[0]
            unrolled = sorted({model for model, _ in old_pv
                               if model.startswith(stem + '_PV_U') and not model.startswith(stem + '_PV_Urb')})
            done = set()
            for variant in VARIANTS:
                for (model, query), record in new_pv.items():
                    if model == f'{stem}_PV_{variant}' and model not in done:
                        seconds[variant] += record.get('seconds', 0)
                        done.add(model)
            for (model, query), record in sorted(old_pv.items()):
                if model != stem + '_PV_lin':
                    continue
                row = dict(series=series, set=name, property=query, archived_lin=record['verdict'],
                           archived_unrolled=old_pv.get((unrolled[0], query), {}).get('verdict', '-') if unrolled else '-',
                           tamarin_T=tam_outcome(old_tm.get((stem + '_T_base', query))))
                for variant in VARIANTS:
                    row[variant] = new_pv.get((f'{stem}_PV_{variant}', query), {}).get('verdict', 'MISSING')
                cells.append(row)

    columns = ('series', 'set', 'property', 'archived_lin', 'archived_unrolled', 'tamarin_T') + VARIANTS
    if write:
        os.makedirs(os.path.join(work, 'records'), exist_ok=True)
        with open(os.path.join(work, 'records', 'cells.tsv'), 'w', encoding='utf-8') as handle:
            handle.write('# ' + '\t'.join(columns) + '\n')
            for row in cells:
                handle.write('\t'.join(str(row[c]) for c in columns) + '\n')
        raw_rows = raw_lines(work, cells)
        if raw_rows:
            header = ('set', 'model', 'property', 'verdict', 'source_path_in_work_directory', 'source_sha256',
                      'axiom_listed', 'result_line')
            with open(os.path.join(work, 'records', 'raw-verdict-lines.tsv'), 'w', encoding='utf-8') as handle:
                handle.write('\n'.join('\t'.join(row) for row in [header] + raw_rows) + '\n')

    lines = []
    out = lines.append
    out('Linear-encoding follow-up of the series V1 and V2')
    out(f'properties: {len(cells)} in {len({(r["series"], r["set"]) for r in cells})} model sets')
    archived = collections.Counter(r['archived_lin'] for r in cells)
    out('archived outcomes of the linear encoding: ' + ', '.join(f'{k} {v}' for k, v in sorted(archived.items())))
    out('')
    out('Outcomes per variant')
    for variant in VARIANTS:
        count = collections.Counter(r[variant] for r in cells)
        by_series = {s: collections.Counter(r[variant] for r in cells if r['series'] == s) for s, _ in SERIES}
        out(f'  {variant:7} {LABEL[variant]:24} ' + ', '.join(f'{k} {v}' for k, v in sorted(count.items()))
            + f'   (ProVerif time {seconds[variant]:.1f} s)')
        for s, c in by_series.items():
            out(f'          {s}: ' + ', '.join(f'{k} {v}' for k, v in sorted(c.items())))
    out('')
    out('Transitions from the archived outcome of the linear encoding')
    for variant in VARIANTS:
        table = collections.Counter((r['archived_lin'], r[variant]) for r in cells)
        out(f'  {variant}: ' + ', '.join(f'{a} -> {b} {n}' for (a, b), n in sorted(table.items())))
    out('')

    control_bad = [r for r in cells if r['archived_lin'] in ('true', 'false', 'cannot') and r['lin'] != r['archived_lin']]
    out(f'check 1, control repeats the archived verdicts: {"OK" if not control_bad else "FAILED"}'
        f' ({len(control_bad)} deviations)')
    status = 1 if control_bad else 0
    for variant in VARIANTS:
        decided = [r for r in cells if pv_outcome(r[variant]) != 'N']
        both = [r for r in decided if r['tamarin_T'] != 'N']
        against_tamarin = [r for r in both if pv_outcome(r[variant]) != r['tamarin_T']]
        against_control = [r for r in decided if pv_outcome(r['archived_lin']) != 'N'
                           and pv_outcome(r[variant]) != pv_outcome(r['archived_lin'])]
        was_open = [r for r in cells if r['archived_lin'] == 'cannot']
        closed = [r for r in was_open if pv_outcome(r[variant]) != 'N']
        out(f'{variant}: outcome for {len(decided)} of {len(cells)} properties, '
            f'{len(both) - len(against_tamarin)} of {len(both)} equal to the Tamarin outcome on T, '
            f'{len(closed)} of the {len(was_open)} archived answers "cannot be proved" now decided '
            f'({sum(1 for r in closed if r[variant] == "true")} true, {sum(1 for r in closed if r[variant] == "false")} false)')
        out(f'  check 2, no contradiction to Tamarin on T: {"OK" if not against_tamarin else "FAILED"}'
            f' ({len(against_tamarin)} contradictions)')
        out(f'  check 3, no contradiction to the archived linear outcome: {"OK" if not against_control else "FAILED"}'
            f' ({len(against_control)} contradictions)')
        for r in (against_tamarin + against_control)[:20]:
            out(f'    {r["series"]} {r["set"]} {r["property"]}: archived {r["archived_lin"]}, '
                f'Tamarin {r["tamarin_T"]}, {variant} {r[variant]}')
        if against_tamarin or against_control:
            status = 1
        rest = collections.Counter(r[variant] for r in cells if pv_outcome(r[variant]) == 'N')
        if rest:
            out('  without outcome: ' + ', '.join(f'{k} {v}' for k, v in sorted(rest.items())))
            listed = [r for r in cells if pv_outcome(r[variant]) == 'N' and r['archived_lin'] != r[variant]]
            for r in listed[:20]:
                out(f'    {r["series"]} {r["set"]} {r["property"]}: archived {r["archived_lin"]}, {variant} {r[variant]}')
    out('')
    out('RESULT: ' + ('all checks hold' if status == 0 else 'at least one check failed, see above'))
    text = '\n'.join(lines) + '\n'
    if write:
        with open(os.path.join(work, 'records', 'summary.txt'), 'w', encoding='utf-8') as handle:
            handle.write(text)
    print(text, end='')
    return status


if __name__ == '__main__':
    sys.exit(main())
