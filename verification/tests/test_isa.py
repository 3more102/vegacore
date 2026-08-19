import pytest
from tools.common.isa import Opcode, encode, decode, sign_extend, u32, s32

@pytest.mark.parametrize('name,value',[
    ('NOP',0),('HALT',1),('VADD',18),('VREDSUM',33),('ADDI',35),('CSRWRITE',51)
])
def test_opcode_values(name,value):
    assert int(getattr(Opcode,name))==value

@pytest.mark.parametrize('value,bits,expected',[(0x7ff,12,2047),(0x800,12,-2048),(0xffff,16,-1),(0x001,11,1)])
def test_sign_extend(value,bits,expected):
    assert sign_extend(value,bits)==expected

@pytest.mark.parametrize('op,rd,rs1,rs2',[(Opcode.ADD,3,4,5),(Opcode.VADD,15,1,2),(Opcode.VMAC,7,8,9)])
def test_encode_decode_rrr(op,rd,rs1,rs2):
    d=decode(encode(op,rd,rs1,rs2)); assert d['opcode']==op and d['rd']==rd and d['rs1']==rs1 and d['rs2']==rs2

@pytest.mark.parametrize('x,u,s',[(0,0,0),(-1,0xffffffff,-1),(0x80000000,0x80000000,-2147483648),(0x100000001,1,1)])
def test_u32_s32(x,u,s):
    assert u32(x)==u and s32(u)==s
