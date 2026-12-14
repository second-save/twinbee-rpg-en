"""Reviewer input: JP/EN pairs of the scene script, one file per chapter (scene files in number order, cut
into N chapters of about equal size), for the story pass (skill references/translation.md §Review).
usage: pairs.py [N=8] -> work/qa/story/chapters/chNN.txt   (each entry: '>> sNNN mMMM' / 'JP: ...' / 'EN: ...')"""
import os, sys, re
sys.path.insert(0, os.path.dirname(__file__))
import insert

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMD = re.compile(r'\{(?!1[14][0-9a-f]{2}[=}])[0-9a-f]+\}')   # drop engine commands, keep {11xx}/{14xx} inserts


def clean(t): return CMD.sub('', t.replace('{12}', '[').replace('{13}', '] ')).replace('\n', ' / ')


def main(n=8):
    ja, en = insert.load_blocks('ja'), insert.load_blocks('en')
    items = sorted(((lab, ja[k][1], en[k][1]) for k, (lab, _) in en.items() if k in ja), key=lambda x: x[0])
    total = sum(len(j) + len(e) for _, j, e in items)
    out = os.path.join(ROOT, 'work/qa/story/chapters'); os.makedirs(out, exist_ok=True)
    ch, size, buf, last = 1, 0, [], None
    def flush():
        open(os.path.join(out, f'ch{ch:02d}.txt'), 'w', encoding='utf-8').write('\n'.join(buf) + '\n')
    for lab, j, e in items:
        scene = lab.split()[0]
        if size > total / n and scene != last and ch < n:
            flush(); ch, size, buf = ch + 1, 0, []
        buf += [f'>> {lab}', f'JP: {clean(j)}', f'EN: {clean(e)}']
        size += len(j) + len(e); last = scene
    flush()
    print(ch, 'chapters ->', out)


if __name__ == '__main__':
    main(int(sys.argv[1]) if sys.argv[1:] else 8)
