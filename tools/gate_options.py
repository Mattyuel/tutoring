#!/usr/bin/env python3
"""Put each multiple-choice option on its own line in GATE Markdown files.

    python3 tools/gate_options.py worksheets/gate/session-02/worksheet.md [...]

Turns  `**A** red · **B** blue · **C** green`  (optionally after the question stem on the
same line) into one option per line. The build uses hard line breaks, so each line prints
on its own row. Table rows are left alone. Lines inside block quotes keep their `> ` prefix.
Prints how many option lines it split per file; running it twice changes nothing.
"""
import re
import sys

OPT = re.compile(r'\s*(?:·|•)?\s*(?=\*\*[A-E]\*\*\s)')
FIRST = re.compile(r'\*\*A\*\*\s')


def split_line(line):
    if line.lstrip().startswith('|'):
        return None
    m = re.match(r'^((?:>\s?)*)(.*)$', line)
    prefix, body = m.group(1), m.group(2)
    a = FIRST.search(body)
    if not a or not re.search(r'\*\*B\*\*\s', body[a.start():]):
        return None
    stem, opts = body[:a.start()].rstrip(), body[a.start():]
    parts = [p.strip().rstrip('·').strip() for p in OPT.split(opts) if p.strip()]
    # keep only real option runs: A, B, C... in order
    letters = [re.match(r'\*\*([A-E])\*\*', p) for p in parts]
    if not all(letters) or [l.group(1) for l in letters] != list('ABCDE')[:len(parts)]:
        return None
    out = ([prefix + stem] if stem else []) + [prefix + p for p in parts]
    return out


def main(paths):
    for path in paths:
        src = open(path, encoding='utf8').read().split('\n')
        out, n = [], 0
        for line in src:
            new = split_line(line)
            if new is None:
                out.append(line)
            else:
                out.extend(new)
                n += 1
        open(path, 'w', encoding='utf8').write('\n'.join(out))
        print(f'{path}: {n} option rows split')


if __name__ == '__main__':
    main(sys.argv[1:])
