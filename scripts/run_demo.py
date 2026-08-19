#!/usr/bin/env python3
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from tools.assembler.core import assemble_file,write_hex
from model.machine import Machine
src=ROOT/'software/examples/vector_add.s'; r=assemble_file(src)
data=list(range(1,9))+list(range(11,19))+[0]*16
m=Machine(); m.load_program(r.words); m.load_data(data); m.run()
expected=[a+b for a,b in zip(data[:8],data[8:16])]
assert m.mem[16:24]==expected
(ROOT/'build').mkdir(exist_ok=True); write_hex(data,ROOT/'build/vector_data.hex')
print('VegaCore vector-add demo PASS')
print('C =',m.mem[16:24]); print(json.dumps(m.stats,sort_keys=True))
