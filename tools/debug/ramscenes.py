"""List the scene files (sNNN) whose data is in a RAM dump (warp.lua DUMP=n -> work/debug/X/ram.bin).
A scene = 48 bytes of its first message in the build's DATA.DAT (build/twinbee.bin; offset from script/ja/sNNN.txt's
first '@B+off'; the scene header is relocated in RAM, so it does not match).
usage: ramscenes.py work/debug/X/ram.bin [...]"""
import glob, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import psxdisc

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAT = psxdisc.Disc(os.path.join(ROOT, 'build/twinbee.bin')).read('/DATA.DAT')
SCENES = {}
for f in sorted(glob.glob(os.path.join(ROOT, 'script/ja/s[0-9]*.txt'))):
    b, o = re.search(r'@([0-9a-f]+)\+([0-9a-f]+)', open(f, encoding='utf-8').read()).groups()
    b = int(b, 16) + int(o, 16)
    SCENES[os.path.basename(f)[:4]] = DAT[b:b + 48]

for p in sys.argv[1:]:
    ram = open(p, 'rb').read()
    print(p, ' '.join(s for s, k in SCENES.items() if k in ram))
