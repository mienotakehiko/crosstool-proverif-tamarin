#!/usr/bin/env python3
"""Derive the three probe files of every model set of the series V1 and V2.

    python3 -B make_probe.py REPOSITORY OUTDIR

REPOSITORY is the root of this reproduction package, and OUTDIR lies outside
it. The linear follow-up of the package assumes one axiom on the instrumented
linear encoding. This probe asks ProVerif to prove the statement of that axiom
as a query. For each of the 212 model sets, the script writes three files to
OUTDIR/sets/<set>/, each with the linearity statement as its only query.

  <NAME>_PV_linq.pv     the instrumented linear encoding, without the axiom
  <NAME>_PV_linqind.pv  the same file with the option [induction] on the query
  <NAME>_PV_repq.pv     the replicated encoding with the same instrumentation,
                        in which one stamp serves a replicated output (control)

The query of all three files reads

    query s:bitstring, u1:bitstring, u2:bitstring;
      event(StampUse(s, u1)) && event(StampUse(s, u2)) ==> u1 = u2.

The linear files stem from the function with_axiom of
validation/linear_followup/make_variants.py, so their processes equal the
processes of the files *_PV_linax.pv of the linear follow-up, and the script
verifies this equality. The control instruments the archived file *_PV_rep.pv
in the same way, with the difference that the output on st is replicated.

    !out(st, v)   becomes   new stamp_out: bitstring; !out(st, (stamp_out, v))

The script refuses a file whose text deviates from the shape that the
generator writes. It writes OUTDIR/probe.sha256 with the hash of every file
and OUTDIR/probe.tsv with one row per set.
"""
import hashlib
import importlib.util
import os
import re
import sys

SERIES = (('V1', os.path.join('validation', 'V1-families', 'sets')),
          ('V2', os.path.join('validation', 'V2-random', 'sets')))
QUERY = '''(* linearity *)
query s:bitstring, u1:bitstring, u2:bitstring;
  event(StampUse(s, u1)) && event(StampUse(s, u2)) ==> u1 = u2.
'''
QUERY_BLOCK = re.compile(r'^\(\* \w+ \*\)\nquery [^\n]*\n  [^\n]*\.\n\n', re.M)


def fail(path, reason):
    sys.exit(f'{path}: {reason}')


def load_variants(repository):
    path = os.path.join(repository, 'validation', 'linear_followup', 'make_variants.py')
    if not os.path.exists(path):
        sys.exit(f'{path}: not found, is REPOSITORY the root of the reproduction package?')
    spec = importlib.util.spec_from_file_location('make_variants', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def to_probe(path, instrumented, axiom_block, induction):
    """Replace the axiom and the queries of an instrumented file by the linearity query."""
    if instrumented.count(axiom_block) != 1:
        fail(path, 'the declaration of the event and the axiom do not occur exactly once')
    names = re.findall(r'^\(\* (\w+) \*\)\nquery', instrumented, re.M)
    text, removed = QUERY_BLOCK.subn('', instrumented)
    if removed == 0 or removed != len(names) or re.search(r'^query ', text, re.M):
        fail(path, 'a query does not have the two-line shape of the generator')
    query = QUERY if not induction else QUERY[:-2] + ' [induction].\n'
    text = text.replace(axiom_block, 'event StampUse(bitstring, bitstring).\n\n' + query)
    if text.count('query ') != 1 or 'axiom' in text or text.count('StampUse') != 4:
        fail(path, 'unexpected shape of the probe file')
    return text


def replicated_with_stamps(path, text, module):
    """Instrument the replicated encoding: one stamp per replicated output."""
    for word in module.RESERVED:
        if re.search(rf'\b{word}\b', text):
            fail(path, f'the identifier {word} already occurs')
    if text.count(module.HEADER) != 1 or text.count('in(st,') != 1 or 'new st: channel;' not in text:
        fail(path, 'the state input does not occur exactly once in the expected form')
    if text.count('out(st, ') != text.count('!out(st, ') or text.count('!out(st, ') < 2:
        fail(path, 'not a replicated encoding')
    first = re.search(r'^\(\* \w+ \*\)\nquery', text, re.M)
    if not first:
        fail(path, 'no query found')
    text = text[:first.start()] + module.AXIOM + '\n' + text[first.start():]
    pieces, position, outputs = [], 0, 0
    while True:
        start = text.find('!out(st, ', position)
        if start < 0:
            break
        end = module.matching(text, start + 4)
        if end < 0:
            fail(path, 'unbalanced parentheses in a state output')
        value = text[start + len('!out(st, '):end]
        before = text[:start].rstrip(' ')
        initial = before.endswith('\n  (') and text[end + 1:].startswith('\n  | !(')
        if initial:
            replacement = f'(new stamp_out: bitstring; !out(st, (stamp_out, {value})))'
        elif text[end + 1:end + 2] == ')' and (before.endswith(';') or before.endswith('(')):
            replacement = f'new stamp_out: bitstring; !out(st, (stamp_out, {value}))'
        else:
            fail(path, 'a state output is neither the initial output nor the last action of a case')
        pieces.append(text[position:start] + replacement)
        position = end + 1
        outputs += 1
    pieces.append(text[position:])
    text = ''.join(pieces).replace(module.HEADER, module.NEW_HEADER)
    if text.count('stamp_out: bitstring; !out(st, (stamp_out, ') != outputs:
        fail(path, 'unexpected number of state outputs')
    return text, outputs


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    repository, outdir = sys.argv[1], sys.argv[2]
    module = load_variants(repository)
    rows = ['# series\tset\tmodel\tstate outputs (linear)\tstate outputs (replicated)']
    hashes = []
    for series, relative in SERIES:
        root = os.path.join(repository, relative)
        if not os.path.isdir(root):
            sys.exit(f'{root}: no such directory, is REPOSITORY a clone of the reproduction package?')
        for name in sorted(os.listdir(root)):
            found = [f for f in sorted(os.listdir(os.path.join(root, name))) if f.endswith('_PV_lin.pv')]
            if len(found) != 1:
                fail(os.path.join(root, name), 'expected exactly one file *_PV_lin.pv')
            stem = found[0][:-len('_PV_lin.pv')]
            linear_path = os.path.join(root, name, stem + '_PV_lin.pv')
            replicated_path = os.path.join(root, name, stem + '_PV_rep.pv')
            with open(linear_path, encoding='ascii', newline='') as handle:
                linear = handle.read()
            with open(replicated_path, encoding='ascii', newline='') as handle:
                replicated = handle.read()
            instrumented, outputs = module.with_axiom(linear_path, linear)
            archived = os.path.join(repository, 'validation', 'linear_followup', 'sets', name, stem + '_PV_linax.pv')
            with open(archived, encoding='ascii', newline='') as handle:
                if handle.read() != instrumented:
                    fail(archived, 'differs from the instrumented file that the probe derives')
            control, control_outputs = replicated_with_stamps(replicated_path, replicated, module)
            files = (('linq', to_probe(linear_path, instrumented, module.AXIOM, False)),
                     ('linqind', to_probe(linear_path, instrumented, module.AXIOM, True)),
                     ('repq', to_probe(replicated_path, control, module.AXIOM, False)))
            if control_outputs != outputs:
                fail(replicated_path, 'the two encodings differ in the number of state outputs')
            target = os.path.join(outdir, 'sets', name)
            os.makedirs(target, exist_ok=True)
            for suffix, data in files:
                file = f'{stem}_PV_{suffix}.pv'
                with open(os.path.join(target, file), 'w', encoding='ascii', newline='') as handle:
                    handle.write(data)
                hashes.append(f'{hashlib.sha256(data.encode("ascii")).hexdigest()}  sets/{name}/{file}')
            rows.append(f'{series}\t{name}\t{stem}\t{outputs}\t{control_outputs}')
    with open(os.path.join(outdir, 'probe.sha256'), 'w', encoding='ascii') as handle:
        handle.write('\n'.join(hashes) + '\n')
    with open(os.path.join(outdir, 'probe.tsv'), 'w', encoding='ascii') as handle:
        handle.write('\n'.join(rows) + '\n')
    print(f'wrote {len(hashes)} files for {len(rows) - 1} sets to {outdir}')


if __name__ == '__main__':
    main()
