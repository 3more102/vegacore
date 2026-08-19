from pathlib import Path
from tools.assembler.core import assemble_file, assemble_text
from model.machine import Machine

ROOT=Path(__file__).resolve().parents[2]
def execute(path,data):
    r=assemble_file(path); m=Machine(); m.load_program(r.words); m.load_data(data); m.run(); return m

def test_scalar_vector_equivalent():
    data=list(range(1,9))+list(range(11,19))+[0]*16
    a=execute(ROOT/'software/examples/scalar_loop.s',data); b=execute(ROOT/'software/examples/vector_add.s',data)
    assert a.mem[16:24]==b.mem[16:24] and a.stats['cycles']==78 and b.stats['cycles']==8

def test_matmul_shape_count():
    lines=['MOVI R3, 8']
    for i in range(8):
        for j in range(8):
            lines += [f'MOVI R1,{i*8}',f'MOVI R2,{64+j}','VLD V0,[R1]','VLDS V1,[R2],R3','VMUL V2,V0,V1','VREDSUM R4,V2',f'MOVI R5,{128+i*8+j}','ST R4,[R5]']
    lines += ['HALT']; r=assemble_text('\n'.join(lines)); assert len(r.words)==514
