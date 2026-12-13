"""pyghidra helper for the TwinBee RPG EXE (and DATA.DAT overlays).
usage:
  ghidra.py setup                       import work/orig/SLPM_860.77 into work/ghidra (once, ~1 min)
  ghidra.py decomp ADDR [ADDR..]        C decompilation of the function containing each address
  ghidra.py xrefs ADDR                  callers / references to ADDR
  ghidra.py overlay NAME FILE BASE      import a raw overlay blob at BASE as its own program
  ghidra.py decomp --prog NAME ADDR..   decompile inside an imported overlay
Run with .venv/bin/python; GHIDRA_INSTALL_DIR defaults to the Homebrew install."""
import os, sys

os.environ.setdefault('GHIDRA_INSTALL_DIR', '/opt/homebrew/opt/ghidra/libexec')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, 'work', 'ghidra')
EXE = os.path.join(ROOT, 'work', 'orig', 'SLPM_860.77')
LANG = 'MIPS:LE:32:default'

import pyghidra
pyghidra.start()
from ghidra.base.project import GhidraProject  # noqa: E402
from ghidra.program.flatapi import FlatProgramAPI  # noqa: E402
from ghidra.app.decompiler import DecompInterface  # noqa: E402
from ghidra.util.task import TaskMonitor  # noqa: E402
from java.io import File  # noqa: E402


def project():
    os.makedirs(PROJ, exist_ok=True)
    if os.path.exists(os.path.join(PROJ, 'twinbee.gpr')):
        return GhidraProject.openProject(PROJ, 'twinbee')
    return GhidraProject.createProject(PROJ, 'twinbee', False)


def import_raw(gp, name, blob, base):
    from ghidra.program.model.lang import LanguageID
    from ghidra.program.util import DefaultLanguageService
    raw = os.path.join(PROJ, name + '.raw')
    open(raw, 'wb').write(blob)
    lang = DefaultLanguageService.getLanguageService().getLanguage(LanguageID(LANG))
    prog = gp.importProgram(File(raw), lang, lang.getDefaultCompilerSpec())
    tx = prog.startTransaction('rebase')
    prog.setImageBase(prog.getAddressFactory().getDefaultAddressSpace().getAddress(base), True)
    prog.endTransaction(tx, True)
    gp.analyze(prog)
    gp.saveAs(prog, '/', name, True)
    return prog


def open_prog(gp, name):
    return gp.openProgram('/', name, False)


def func_at(prog, a):
    fm = prog.getFunctionManager()
    addr = prog.getAddressFactory().getDefaultAddressSpace().getAddress(a)
    f = fm.getFunctionContaining(addr)
    if f is None:
        from ghidra.app.cmd.function import CreateFunctionCmd
        tx = prog.startTransaction('mkfunc')
        CreateFunctionCmd(addr).applyTo(prog)
        prog.endTransaction(tx, True)
        f = fm.getFunctionContaining(addr)
    return f


def decomp(prog, addrs):
    di = DecompInterface(); di.openProgram(prog)
    for a in addrs:
        f = func_at(prog, a)
        if f is None: print(f'// no function at {a:08x}'); continue
        r = di.decompileFunction(f, 60, TaskMonitor.DUMMY)
        print(f'// ===== {f.getName()} @ {f.getEntryPoint()} =====')
        print(r.getDecompiledFunction().getC() if r.decompileCompleted() else '// decompile failed: ' + r.getErrorMessage())


def xrefs(prog, a):
    addr = prog.getAddressFactory().getDefaultAddressSpace().getAddress(a)
    fm = prog.getFunctionManager()
    for r in prog.getReferenceManager().getReferencesTo(addr):
        f = fm.getFunctionContaining(r.getFromAddress())
        print(r.getFromAddress(), r.getReferenceType(), f.getName() if f else '-')


if __name__ == '__main__':
    args = sys.argv[1:]
    prog_name = 'SLPM_860.77'
    if '--prog' in args:
        i = args.index('--prog'); prog_name = args[i + 1]; del args[i:i + 2]
    gp = project()
    try:
        cmd = args[0]
        if cmd == 'setup':
            exe = open(EXE, 'rb').read()
            import_raw(gp, 'SLPM_860.77', exe[0x800:], 0x800E1200)
        elif cmd == 'overlay':
            import_raw(gp, args[1], open(args[2], 'rb').read(), int(args[3], 16))
        else:
            prog = open_prog(gp, prog_name)
            if cmd == 'decomp': decomp(prog, [int(x, 16) for x in args[1:]])
            elif cmd == 'xrefs': xrefs(prog, int(args[1], 16))
            gp.save(prog)
    finally:
        gp.close()
