#!/usr/bin/env python3
"""Derive two variants of every linear ProVerif encoding of the series V1 and V2.

    python3 -B make_variants.py REPOSITORY OUTDIR

REPOSITORY is a clone of the reproduction package. For each of the twelve
family members of V1 and the 200 random models of V2, the script reads the
archived file <NAME>_PV_lin.pv and writes three files to OUTDIR/sets/<set>/.

  <NAME>_PV_lin.pv     the archived file, byte for byte (control)
  <NAME>_PV_linind.pv  the same file with the option [induction] on every query
  <NAME>_PV_linax.pv   an instrumented file with stamps on the state channel,
                       an event at the reception of a state value and one axiom

The instrumented file changes the thread in three places and nothing else.

  out(st, v)                  becomes  new stamp_out; out(st, (stamp_out, v))
  in(st, x) [precise];        becomes  in(st, (stamp_in, x)) [precise];
                                       new stamp_use; event StampUse(stamp_in, stamp_use);
  and the declarations gain   event StampUse and the axiom
      event(StampUse(s, u1)) && event(StampUse(s, u2)) ==> u1 = u2.

The axiom holds on every trace of the instrumented process. The channel st is
a private name of its thread and never leaves the thread. Every output on st
carries a stamp that the process creates immediately before this one output,
and no replication stands between the creation of a stamp and its output. The
process semantics hands an output to at most one input, so at most one
execution of the input receives a given stamp, and this execution creates
exactly one name stamp_use. The stamps travel on the private channel only and
guard nothing, so the instrumented process has the events of the archived
process in the same order, apart from StampUse. The paper states this argument
as a lemma, and check_instrumentation.py checks its syntactic premises.

The script refuses a file whose text deviates from the shape that the
generator writes, and it writes OUTDIR/variants.sha256 with the hash of every
file and OUTDIR/variants.tsv with one row per set.
"""
import hashlib
import os
import re
import sys

HEADER = 'in(st, x: bitstring) [precise]; in(c, y: bitstring) [precise];'
NEW_HEADER = ('in(st, (stamp_in: bitstring, x: bitstring)) [precise]; '
              'new stamp_use: bitstring; event StampUse(stamp_in, stamp_use); '
              'in(c, y: bitstring) [precise];')
AXIOM = '''event StampUse(bitstring, bitstring).

(* Linearity of the state channel: one stamp reaches at most one execution of the state input. *)
axiom s:bitstring, u1:bitstring, u2:bitstring;
  event(StampUse(s, u1)) && event(StampUse(s, u2)) ==> u1 = u2.
'''
RESERVED = ('stamp_in', 'stamp_out', 'stamp_use', 'StampUse')
SERIES = (('V1', os.path.join('validation', 'V1-families', 'sets')),
          ('V2', os.path.join('validation', 'V2-random', 'sets')))


def fail(path, reason):
    sys.exit(f'{path}: {reason}')


def matching(text, start):
    """Index of the parenthesis that closes the one at text[start]."""
    depth = 0
    for index in range(start, len(text)):
        if text[index] == '(':
            depth += 1
        elif text[index] == ')':
            depth -= 1
            if depth == 0:
                return index
    return -1


def with_induction(path, text):
    """Append the option [induction] to every query."""
    lines = text.split('\n')
    count = 0
    for index, line in enumerate(lines):
        if line.startswith('query '):
            if index + 1 >= len(lines) or not lines[index + 1].startswith('  ') or not lines[index + 1].endswith('.'):
                fail(path, 'a query does not have the two-line shape of the generator')
            lines[index + 1] = lines[index + 1][:-1] + ' [induction].'
            count += 1
    names = re.findall(r'^\(\* (\w+) \*\)\nquery', text, re.M)
    if count == 0 or count != len(names):
        fail(path, 'the number of queries differs from the number of named queries')
    return '\n'.join(lines), count


def with_axiom(path, text):
    """Add stamps, the reception event and the axiom."""
    for word in RESERVED:
        if re.search(rf'\b{word}\b', text):
            fail(path, f'the identifier {word} already occurs')
    if text.count(HEADER) != 1 or text.count('in(st,') != 1:
        fail(path, 'the state input does not occur exactly once in the expected form')
    if '!out(st,' in text or 'new st: channel;' not in text:
        fail(path, 'not a linear encoding')
    first = re.search(r'^\(\* \w+ \*\)\nquery', text, re.M)
    if not first:
        fail(path, 'no query found')
    text = text[:first.start()] + AXIOM + '\n' + text[first.start():]
    pieces, position, outputs = [], 0, 0
    while True:
        start = text.find('out(st, ', position)
        if start < 0:
            break
        end = matching(text, start + 3)
        if end < 0:
            fail(path, 'unbalanced parentheses in a state output')
        value = text[start + len('out(st, '):end]
        after = text[end + 1:end + 2]
        before = text[:start].rstrip(' ')
        initial = before.endswith('\n  (') and text[end + 1:].startswith('\n  | !(')
        if initial:
            replacement = f'(new stamp_out: bitstring; out(st, (stamp_out, {value})))'
        elif after == ')' and (before.endswith(';') or before.endswith('(')):
            replacement = f'new stamp_out: bitstring; out(st, (stamp_out, {value}))'
        else:
            fail(path, 'a state output is neither the initial output nor the last action of a case')
        pieces.append(text[position:start] + replacement)
        position = end + 1
        outputs += 1
    pieces.append(text[position:])
    text = ''.join(pieces).replace(HEADER, NEW_HEADER)
    if outputs < 2 or text.count('stamp_out: bitstring; out(st, (stamp_out, ') != outputs:
        fail(path, 'unexpected number of state outputs')
    return text, outputs


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    repository, outdir = sys.argv[1], sys.argv[2]
    rows = ['# series\tset\tmodel\tqueries\tstate outputs']
    hashes = []
    for series, relative in SERIES:
        root = os.path.join(repository, relative)
        if not os.path.isdir(root):
            sys.exit(f'{root}: no such directory, is REPOSITORY a clone of the reproduction package?')
        for name in sorted(os.listdir(root)):
            found = [f for f in sorted(os.listdir(os.path.join(root, name))) if f.endswith('_PV_lin.pv')]
            if len(found) != 1:
                fail(os.path.join(root, name), 'expected exactly one file *_PV_lin.pv')
            source = os.path.join(root, name, found[0])
            with open(source, 'rb') as handle:
                raw = handle.read()
            text = raw.decode('ascii')
            induction, queries = with_induction(source, text)
            axiom, outputs = with_axiom(source, text)
            target = os.path.join(outdir, 'sets', name)
            os.makedirs(target, exist_ok=True)
            stem = found[0][:-len('_PV_lin.pv')]
            for suffix, data in (('lin', raw), ('linind', induction.encode('ascii')), ('linax', axiom.encode('ascii'))):
                file = f'{stem}_PV_{suffix}.pv'
                with open(os.path.join(target, file), 'wb') as handle:
                    handle.write(data)
                hashes.append(f'{hashlib.sha256(data).hexdigest()}  sets/{name}/{file}')
            rows.append(f'{series}\t{name}\t{stem}\t{queries}\t{outputs}')
    with open(os.path.join(outdir, 'variants.sha256'), 'w', encoding='ascii') as handle:
        handle.write('\n'.join(hashes) + '\n')
    with open(os.path.join(outdir, 'variants.tsv'), 'w', encoding='ascii') as handle:
        handle.write('\n'.join(rows) + '\n')
    print(f'wrote {len(hashes)} files for {len(rows) - 1} sets to {outdir}')


if __name__ == '__main__':
    main()
