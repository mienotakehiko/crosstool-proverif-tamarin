#!/usr/bin/env python3
"""Check the syntactic premises of the linearity axiom on every instrumented file.

    python3 -B validation/linear_followup/check_instrumentation.py [DIRECTORY]

DIRECTORY defaults to the directory of this script. For every set under
DIRECTORY/sets, the script reads <NAME>_PV_linax.pv and <NAME>_PV_lin.pv and
checks seven premises. It starts no prover.

  P1  The identifier st is bound once, by `new st: channel`, and every other
      occurrence is the channel of an input or of an output. The channel
      therefore occurs in no message, no event and no table entry.
  P2  Every output on st has the form
          new stamp_out: bitstring; out(st, (stamp_out, V))
      with the binder immediately before the output, and the identifier
      stamp_out occurs nowhere else. No replication, input or other action
      stands between the creation of a stamp and the output that sends it,
      and no term other than this output contains the stamp.
  P3  The file has one input on st, of the form
          in(st, (stamp_in: bitstring, x: bitstring)) [precise];
          new stamp_use: bitstring; event StampUse(stamp_in, stamp_use);
      and the identifiers stamp_in and stamp_use occur nowhere else. The
      process therefore uses a received stamp in this event only.
  P4  The event StampUse occurs in its declaration, in the axiom and after
      the state input, and nowhere else.
  P5  The file declares exactly one axiom, the expected one, and no lemma,
      no restriction and no secrecy assumption (`not`).
  P6  Removing the instrumentation yields the generated file byte for byte.
      The script undoes the three changes and compares the result with
      <NAME>_PV_lin.pv.
  P7  The file <NAME>_PV_lin.pv equals the archived file of series V1 or V2,
      if the repository holds these series beside this directory.

P1 to P5 are the premises of the hand proof that the axiom holds on every
trace of the instrumented process (see README.md). P6 and P7 show that the
instrumented file differs from the generated file by the instrumentation and
by nothing else. The script proves no semantic statement. It checks the shape
of the files on which the hand proof relies.
"""
import os
import re
import sys

INPUT = ('in(st, (stamp_in: bitstring, x: bitstring)) [precise]; '
         'new stamp_use: bitstring; event StampUse(stamp_in, stamp_use); '
         'in(c, y: bitstring) [precise];')
PLAIN_INPUT = 'in(st, x: bitstring) [precise]; in(c, y: bitstring) [precise];'
OUTPUT = 'new stamp_out: bitstring; out(st, (stamp_out, '
DECLARATION = '''event StampUse(bitstring, bitstring).

(* Linearity of the state channel: one stamp reaches at most one execution of the state input. *)
axiom s:bitstring, u1:bitstring, u2:bitstring;
  event(StampUse(s, u1)) && event(StampUse(s, u2)) ==> u1 = u2.

'''
AXIOM = ('axiom s:bitstring, u1:bitstring, u2:bitstring;\n'
         '  event(StampUse(s, u1)) && event(StampUse(s, u2)) ==> u1 = u2.')
ARCHIVES = (os.path.join('V1-families', 'sets'), os.path.join('V2-random', 'sets'))


def count(word, text):
    return len(re.findall(rf'(?<![A-Za-z0-9_]){re.escape(word)}(?![A-Za-z0-9_])', text))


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


def strip_instrumentation(text):
    """Undo the three changes of make_variants.py, or return None."""
    if text.count(DECLARATION) != 1 or text.count(INPUT) != 1:
        return None
    text = text.replace(DECLARATION, '').replace(INPUT, PLAIN_INPUT)
    pieces, position = [], 0
    while True:
        start = text.find(OUTPUT, position)
        if start < 0:
            break
        pair = start + len(OUTPUT) - len('(stamp_out, ')
        end = matching(text, pair)
        if end < 0:
            return None
        value = text[start + len(OUTPUT):end]
        wrapped = text[start - 1:start] == '(' and text[end + 1:end + 3] == '))' and text[:start - 1].endswith('\n  ( ')
        if wrapped:
            # the initial output: (new stamp_out; out(st, (stamp_out, V)))  ->  out(st, V)
            pieces.append(text[position:start - 1] + f'out(st, {value})')
            position = end + 3
        else:
            pieces.append(text[position:start] + f'out(st, {value}')
            position = end + 1
    pieces.append(text[position:])
    return ''.join(pieces)


def check_file(instrumented, plain):
    """Return the list of violated premises and the number of state outputs."""
    code = re.sub(r'\(\*.*?\*\)', '', instrumented, flags=re.S)
    failures = []
    outputs = code.count('out(st,')
    inputs = code.count('in(st,')

    binders = code.count('new st: channel')
    if binders != 1 or count('st', code) != binders + outputs + inputs:
        failures.append('P1')
    if outputs < 2 or code.count(OUTPUT) != outputs or count('stamp_out', code) != 2 * outputs:
        failures.append('P2')
    if inputs != 1 or code.count(INPUT) != 1 or count('stamp_in', code) != 2 or count('stamp_use', code) != 2:
        failures.append('P3')
    if count('StampUse', code) != 4 or code.count('event StampUse(bitstring, bitstring).') != 1:
        failures.append('P4')
    declared = re.findall(r'^(axiom|lemma|restriction|not)\b', code, flags=re.M)
    if declared != ['axiom'] or code.count(AXIOM) != 1:
        failures.append('P5')
    if strip_instrumentation(instrumented) != plain:
        failures.append('P6')
    return failures, outputs


def main():
    arguments = sys.argv[1:]
    if len(arguments) > 1:
        sys.exit(__doc__)
    here = arguments[0] if arguments else os.path.dirname(os.path.abspath(__file__))
    sets = os.path.join(here, 'sets')
    if not os.path.isdir(sets):
        sys.exit(f'{sets}: no such directory')
    validation = os.path.dirname(os.path.abspath(here))
    files = outputs = compared = 0
    problems = []
    for name in sorted(os.listdir(sets)):
        folder = os.path.join(sets, name)
        instrumented = [f for f in os.listdir(folder) if f.endswith('_PV_linax.pv')]
        if len(instrumented) != 1:
            problems.append(f'{name}: expected one instrumented file')
            continue
        model = instrumented[0][:-len('_PV_linax.pv')]
        with open(os.path.join(folder, instrumented[0]), encoding='utf-8', newline='') as handle:
            text = handle.read()
        with open(os.path.join(folder, model + '_PV_lin.pv'), encoding='utf-8', newline='') as handle:
            plain = handle.read()
        failures, number = check_file(text, plain)
        for relative in ARCHIVES:
            archived = os.path.join(validation, relative, name, model + '_PV_lin.pv')
            if os.path.exists(archived):
                compared += 1
                with open(archived, encoding='utf-8', newline='') as handle:
                    if handle.read() != plain:
                        failures.append('P7')
        files += 1
        outputs += number
        if failures:
            problems.append(f'{name}: premise {", ".join(failures)} fails')
    print(f'instrumented files checked: {files}')
    print(f'state outputs with a stamp: {outputs}')
    print(f'state inputs with a reception event: {files - sum(1 for p in problems if "P3" in p)}')
    print(f'generated files compared with the archive of V1 and V2: {compared}')
    for line in problems[:20]:
        print('FAIL ' + line)
    if len(problems) > 20:
        print(f'... and {len(problems) - 20} further sets')
    if problems or files == 0:
        sys.exit(1)
    print(f'P1 to P7 hold on all {files} instrumented files.' if compared == files
          else f'P1 to P6 hold on all {files} instrumented files.')


if __name__ == '__main__':
    main()
