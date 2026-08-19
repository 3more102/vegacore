#!/usr/bin/env python3
from pathlib import Path
import sys
ROOT_IMPORT = Path(__file__).resolve().parents[1]
if str(ROOT_IMPORT) not in sys.path: sys.path.insert(0, str(ROOT_IMPORT))
from tools.assembler.core import assemble_file, write_hex

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build'; OUT.mkdir(exist_ok=True)
EX=ROOT/'software'/'examples'
for src in sorted(EX.glob('*.s')):
    r=assemble_file(src)
    write_hex(r.words,OUT/f'{src.stem}.hex')
    (OUT/f'{src.stem}.lst').write_text('\n'.join(r.listing)+'\n')
    print(f'{src.name}: {len(r.words)} words')
