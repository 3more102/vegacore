from tools.assembler.core import assemble_text
from model.machine import Machine

def run(src,data=None):
    r=assemble_text(src); m=Machine(); m.load_program(r.words)
    if data: m.load_data(data)
    m.run(); return m

def test_scalar_add():
    m=run('MOVI R1, 5\nMOVI R2, 7\nADD R3, R1, R2\nHALT\n'); assert m.ctx[0].regs[3]==12

def test_r0():
    m=run('MOVI R0, 7\nADDI R0, R0, 1\nHALT\n'); assert m.ctx[0].regs[0]==0

def test_vector_add():
    m=run('MOVI R1,0\nMOVI R2,8\nVLD V0,[R1]\nVLD V1,[R2]\nVADD V2,V0,V1\nHALT\n',list(range(8))+list(range(10,18)))
    assert m.ctx[0].vregs[2]==[10+2*i for i in range(8)]

def test_mask():
    m=run('MOVI R1,0\nMOVI R2,8\nMOVI R3,0x55\nVLD V0,[R1]\nVLD V1,[R2]\nVSETMASK R3\nVADD V2,V0,V1\nHALT\n',[1]*8+[2]*8)
    assert m.ctx[0].vregs[2]==[3,0,3,0,3,0,3,0]

def test_saturation():
    data=[0x7fffffff,0x80000000,10,0xfffffff6,0,1,2,3]+[1,0xffffffff,20,20,0,1,2,3]
    m=run('MOVI R1,0\nMOVI R2,8\nVLD V0,[R1]\nVLD V1,[R2]\nVSATADD V2,V0,V1\nHALT\n',data)
    assert m.ctx[0].vregs[2][0]==0x7fffffff and m.ctx[0].vregs[2][1]==0x80000000

def test_vl():
    m=run('MOVI R1,4\nMOVI R2,0\nVSETVL R1\nVLD V0,[R2]\nHALT\n',list(range(8)))
    assert m.ctx[0].vl==4 and m.ctx[0].vregs[0]==[0,1,2,3,0,0,0,0]
