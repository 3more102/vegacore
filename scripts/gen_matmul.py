#!/usr/bin/env python3
from pathlib import Path
import sys
ROOT_IMPORT = Path(__file__).resolve().parents[1]
if str(ROOT_IMPORT) not in sys.path: sys.path.insert(0, str(ROOT_IMPORT))
from tools.assembler.core import assemble_text, write_hex

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build'; OUT.mkdir(exist_ok=True)
# A and B are 8x8 row-major matrices at word addresses 0 and 64. C begins at 128.
lines=['# Auto-generated VegaCore 8x8 matrix multiply','MOVI R3, 8  # B-column stride']
for i in range(8):
    for j in range(8):
        lines += [
            f'MOVI R1, {i*8}',
            f'MOVI R2, {64+j}',
            'VLD V0, [R1]',
            'VLDS V1, [R2], R3',
            'VMUL V2, V0, V1',
            'VREDSUM R4, V2',
            f'MOVI R5, {128+i*8+j}',
            'ST R4, [R5]',
        ]
lines.append('HALT')
asm='\n'.join(lines)+'\n'
(OUT/'matmul8x8.s').write_text(asm)
r=assemble_text(asm,'generated:matmul8x8.s')
write_hex(r.words,OUT/'matmul8x8.hex')
A=[i+1 for i in range(64)]
B=[((i*3+j*5)%11)-5 for i in range(8) for j in range(8)]
data=A+[x & 0xffffffff for x in B]+[0]*64
write_hex(data,OUT/'matmul_data.hex')
print(f'generated {len(r.words)} instructions and {len(data)} data words')
