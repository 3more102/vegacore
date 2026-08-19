from pathlib import Path
import pytest
from tools.assembler.core import assemble_file, assemble_text, AssemblyError
from tools.common.isa import decode, Opcode

ROOT=Path(__file__).resolve().parents[2]
@pytest.mark.parametrize('name',['scalar_loop','vector_add','masked_add','saxpy','dot_product','relu','reduction_sum','elementwise_mul'])
def test_assemble_examples(name):
    r=assemble_file(ROOT/'software'/'examples'/f'{name}.s'); assert r.words and r.listing

def test_labels_branch():
    r=assemble_text('MOVI R1, 0\nMOVI R2, 2\nL: ADDI R1, R1, 1\nBNE R1, R2, L\nHALT\n')
    d=decode(r.words[3]); assert d['opcode']==Opcode.BNE and d['imm16']==-2

def test_pseudo():
    r=assemble_text('LI R1, 3\nCLR R2\nJ end\nNOP\nend: HALT\n'); assert len(r.words)==5 and decode(r.words[0])['opcode']==Opcode.MOVI

@pytest.mark.parametrize('src',["BAD R1, R2",'MOVI R32, 1','ADDI R1, R2, 99999','VADD V32, V1, V2'])
def test_errors(src):
    with pytest.raises(AssemblyError): assemble_text(src)
