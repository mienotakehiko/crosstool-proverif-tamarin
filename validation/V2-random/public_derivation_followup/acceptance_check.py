#!/usr/bin/env python3
"""Reachability of the acceptance event in the random models with a verifier.

    python3 -B validation/V2-random/public_derivation_followup/acceptance_check.py [--no-write]

The authentication property of a random model states that every acceptance
follows a step event of the thread or a reveal of the seed. A model that
reaches no acceptance satisfies the property without content. This script
sorts the 161 random models with a verifier by the recorded evidence on this
point. It starts no prover and combines three sources.

  1. The records of series V2, whose models declare the derivation function
     private. The property accept asks for an acceptance without a reveal.
  2. The atomic scheduler of scheduler/lemma2 on one thread, for the input of
     series V2 and for the input of this follow-up. The enumeration is
     bounded and shows whether an acceptance occurs without or after a reveal.
  3. The records of this follow-up, whose models declare the function public.
     The property forge_noreveal asks for an acceptance without a step event
     and does not mention the reveal event.

A model without a recorded acceptance is a candidate for a proof without
content and no more. The enumeration covers one thread within a bound, so it
proves no absence of an acceptance in the models of the provers.

The script prints the summary and writes records/acceptance.txt and
records/acceptance.tsv, which holds one row per model. With --no-write it
writes no file. The exit status is 1 if the records of the provers and the
enumeration of the scheduler sort a model differently, and 0 otherwise.
"""
import collections
import json
import os
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
V2 = os.path.join(ROOT, 'validation', 'V2-random', 'sets')
sys.path.insert(0, os.path.join(ROOT, 'cimc', 'v0.1.3'))
sys.path.insert(0, os.path.join(ROOT, 'scheduler', 'lemma2'))


def last(path, key):
    """Verdict of the last record of every job of a result file."""
    verdicts = {}
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            if line.strip():
                record = json.loads(line)
                verdicts[(record['model'], record[key])] = record['verdict']
    return verdicts


def records(directory):
    return (last(os.path.join(directory, 'results', 'pv_results.jsonl'), 'query'),
            last(os.path.join(directory, 'results', 'tam_results.jsonl'), 'lemma'))


def trace(tool, kind, verdict):
    """True if the verdict shows a trace of the kind that the property describes, None without a verdict."""
    if tool == 'pv':
        return {'true': False, 'false': True}.get(verdict)
    if verdict not in ('verified', 'falsified'):
        return None
    return (verdict == 'verified') if kind == 'phi3' else (verdict == 'falsified')


def scheduler(path):
    """Acceptance in the bounded enumeration of the atomic scheduler: (without a reveal, after a reveal)."""
    from cimc.core import Model
    import unrolled_check
    model = Model(path)
    system = unrolled_check.System(model, model.bound or 2)
    words, _states = unrolled_check.atomic(system, 1, 3)
    plain = after = False
    for word in words:
        events = word.split()
        for index, event in enumerate(events):
            if event.startswith('Acc('):
                if any(e.startswith('RevealSeed(') for e in events[:index]):
                    after = True
                else:
                    plain = True
    return plain, after


def main():
    write = '--no-write' not in sys.argv[1:]
    rows = []
    count = collections.Counter()
    disagree = []
    for name in sorted(os.listdir(V2)):
        with open(os.path.join(V2, name, 'cim.toml'), 'rb') as handle:
            cim = tomllib.load(handle)
        if not cim.get('responder'):
            continue
        kinds = {p['name']: p['kind'] for p in cim['property']}
        upper = name.upper()
        old_pv, old_tm = records(os.path.join(V2, name))
        new_pv, new_tm = records(os.path.join(HERE, 'sets', name + '_pub'))
        unrolled = sorted(m for (m, _q) in old_pv if '_PV_U' in m and 'rb' not in m)[0]
        base = upper + '_T_base'
        # series V2: authentication on the standard system, acceptance without a reveal on any of the eight models
        auth_v2 = (trace('pv', kinds['auth'], old_pv[(unrolled, 'auth')]), trace('tm', kinds['auth'], old_tm[(base, 'auth')]))
        accept_v2 = [trace('pv', 'phi3', v) for (m, q), v in old_pv.items() if q == 'accept'] + \
                    [trace('tm', 'phi3', v) for (m, q), v in old_tm.items() if q == 'accept']
        if auth_v2[0] != auth_v2[1] or None in auth_v2 or None in accept_v2 or len(accept_v2) != 8:
            sys.exit(f'{name}: the records of series V2 do not decide the property on all models')
        holds_v2 = not auth_v2[0]
        reachable_v2 = any(accept_v2)
        private = scheduler(os.path.join(V2, name, 'cim.toml'))
        public = scheduler(os.path.join(HERE, 'inputs', name + '_pub.toml'))
        # follow-up: acceptance without a step event on every model, authentication on the standard system
        forge_new = [trace('pv', 'phi3', v) for (m, q), v in new_pv.items() if q == 'forge_noreveal'] + \
                    [trace('tm', 'phi3', v) for (m, q), v in new_tm.items() if q == 'forge_noreveal']
        unrolled_new = unrolled.replace(upper, upper + '_PUB', 1)
        base_new = upper + '_PUB_T_base'
        auth_new = (trace('pv', 'phi1', new_pv[(unrolled_new, 'auth')]), trace('tm', 'phi1', new_tm[(base_new, 'auth')]))
        if holds_v2 and not reachable_v2:
            group = 'holds, no acceptance without a reveal in V2'
        elif holds_v2:
            group = 'holds, an acceptance without a reveal in V2'
        else:
            group = 'has a trace in V2'
        count[group] += 1
        count['scheduler, private function: no acceptance'] += private == (False, False)
        count['scheduler, public function: acceptance after a reveal'] += public[1]
        count['follow-up: acceptance on all eight models in both tools'] += len(forge_new) == 8 and all(forge_new)
        count['follow-up: authentication holds on T in both tools'] += auth_new == (False, False)
        if group == 'holds, no acceptance without a reveal in V2':
            count['follow-up: authentication holds on T, of the models without such an acceptance in V2'] += auth_new == (False, False)
        if (not reachable_v2) != (private == (False, False)):
            disagree.append(name)
        word = lambda flags: 'none' if flags == (False, False) else ' and '.join(
            w for w, f in zip(('without a reveal', 'after a reveal'), flags) if f)
        rows.append((name, 'holds' if holds_v2 else 'trace', 'yes' if reachable_v2 else 'no', word(private), word(public),
                     'yes' if len(forge_new) == 8 and all(forge_new) else 'no',
                     'holds' if auth_new == (False, False) else 'trace', group))
    total = len(rows)
    out = ['Acceptance event in the random models with a verifier',
           f'models with a verifier: {total}',
           '',
           '1. Series V2, private derivation function, records of both provers',
           f'   authentication holds on T and no model has an acceptance without a reveal: {count["holds, no acceptance without a reveal in V2"]}',
           f'   authentication holds on T and a model has an acceptance without a reveal: {count["holds, an acceptance without a reveal in V2"]}',
           f'   authentication has a trace on T: {count["has a trace in V2"]}',
           '',
           '2. Atomic scheduler, one thread, bounded enumeration',
           f'   private function, no acceptance without or after a reveal: {count["scheduler, private function: no acceptance"]}',
           f'   public function, an acceptance after a reveal: {count["scheduler, public function: acceptance after a reveal"]}',
           f'   models that the records and the enumeration sort differently: {len(disagree)}' + (' (' + ', '.join(disagree) + ')' if disagree else ''),
           '',
           '3. This follow-up, public derivation function, records of both provers',
           f'   an acceptance without a step event on all eight models in both tools: {count["follow-up: acceptance on all eight models in both tools"]}',
           f'   authentication holds on T in both tools: {count["follow-up: authentication holds on T in both tools"]}',
           f'   of these, models without an acceptance without a reveal in V2: {count["follow-up: authentication holds on T, of the models without such an acceptance in V2"]}',
           '',
           '4. Reading',
           f'   In {count["holds, no acceptance without a reveal in V2"]} of the '
           f'{count["holds, no acceptance without a reveal in V2"] + count["holds, an acceptance without a reveal in V2"]} '
           'models whose authentication property holds in series V2, no record of a prover shows an',
           '   acceptance without a reveal, and the bounded enumeration with one thread finds no acceptance at all.',
           '   These proofs are candidates for proofs without content. The enumeration proves no absence of an',
           '   acceptance in the models of the provers. With the public function, every model with a verifier has an',
           '   acceptance without a step event. This property does not mention the reveal event, so it shows no',
           '   acceptance without a reveal.']
    text = '\n'.join(out) + '\n'
    sys.stdout.write(text)
    if write:
        with open(os.path.join(HERE, 'records', 'acceptance.txt'), 'w', encoding='utf-8') as handle:
            handle.write(text)
        header = ('set', 'authentication on T in V2', 'acceptance without a reveal on a model of V2',
                  'scheduler, private function', 'scheduler, public function',
                  'acceptance on all models of the follow-up', 'authentication on T in the follow-up', 'group')
        with open(os.path.join(HERE, 'records', 'acceptance.tsv'), 'w', encoding='utf-8') as handle:
            handle.write('\n'.join('\t'.join(row) for row in [header] + rows) + '\n')
    sys.exit(1 if disagree else 0)


if __name__ == '__main__':
    main()
