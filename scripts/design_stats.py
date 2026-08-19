#!/usr/bin/env python3
from pathlib import Path
import sys
ROOT_IMPORT = Path(__file__).resolve().parents[1]
if str(ROOT_IMPORT) not in sys.path: sys.path.insert(0, str(ROOT_IMPORT))
root=Path(__file__).resolve().parents[1]
files=sorted((root/'rtl').rglob('*.sv'))
mods=0; lines=0
for p in files:
    t=p.read_text(); mods += sum(1 for line in t.splitlines() if line.strip().startswith('module ')); lines += len(t.splitlines())
out=root/'results'/'design_statistics.md'; out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(f'# Design statistics\n\n- SystemVerilog source files: {len(files)}\n- Synthesizable modules: {mods}\n- SystemVerilog lines under `rtl/`: {lines}\n')
print(out.read_text())
