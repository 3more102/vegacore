"""VegaCore V2 ISA definitions and instruction encoding helpers."""
from __future__ import annotations
from dataclasses import dataclass
from enum import IntEnum
from typing import Dict

class Opcode(IntEnum):
    NOP=0; HALT=1; MOVI=2; ADD=3; SUB=4; MUL=5; AND=6; OR=7; XOR=8; SHL=9; SHR=10
    LD=11; ST=12; BEQ=13; BNE=14; JUMP=15
    VLD=16; VST=17; VADD=18; VSUB=19; VMUL=20; VMIN=21; VMAX=22; VAND=23; VOR=24; VXOR=25; VSHL=26; VSHR=27
    VSADD=28; VSMUL=29; VBROADCAST=30; VCMPGT=31; VCMPLT=32; VREDSUM=33; VSETMASK=34
    ADDI=35; SLT=36; SLTU=37; VMAC=38; VCMPEQ=39; VMASKNOT=40; VREDMIN=41; VREDMAX=42; VLDS=43; VSTS=44
    VSETVL=45; VSATADD=46; VSATSUB=47; VMINU=48; VMAXU=49; CSRREAD=50; CSRWRITE=51

@dataclass(frozen=True)
class OpInfo:
    opcode: Opcode
    fmt: str
    vector: bool = False
    compute: bool = False
    predicated: bool = False

# Formats:
# NONE, RRR, RI16, RRI11, MEM, BR, J26, VVV, VVR, VR, VV, RED, MASKR, VLDS, CSR_RD, CSR_WR
OPS: Dict[str, OpInfo] = {
    'NOP':OpInfo(Opcode.NOP,'NONE'), 'HALT':OpInfo(Opcode.HALT,'NONE'),
    'MOVI':OpInfo(Opcode.MOVI,'RI16'),
    'ADD':OpInfo(Opcode.ADD,'RRR'), 'SUB':OpInfo(Opcode.SUB,'RRR'), 'MUL':OpInfo(Opcode.MUL,'RRR'),
    'AND':OpInfo(Opcode.AND,'RRR'), 'OR':OpInfo(Opcode.OR,'RRR'), 'XOR':OpInfo(Opcode.XOR,'RRR'),
    'SHL':OpInfo(Opcode.SHL,'RRR'), 'SHR':OpInfo(Opcode.SHR,'RRR'),
    'LD':OpInfo(Opcode.LD,'MEM'), 'ST':OpInfo(Opcode.ST,'MEM'), 'BEQ':OpInfo(Opcode.BEQ,'BR'), 'BNE':OpInfo(Opcode.BNE,'BR'), 'JUMP':OpInfo(Opcode.JUMP,'J26'),
    'VLD':OpInfo(Opcode.VLD,'VR',True), 'VST':OpInfo(Opcode.VST,'VR',True),
    'VADD':OpInfo(Opcode.VADD,'VVV',True,True,True), 'VSUB':OpInfo(Opcode.VSUB,'VVV',True,True,True),
    'VMUL':OpInfo(Opcode.VMUL,'VVV',True,True,True), 'VMIN':OpInfo(Opcode.VMIN,'VVV',True,True,True), 'VMAX':OpInfo(Opcode.VMAX,'VVV',True,True,True),
    'VAND':OpInfo(Opcode.VAND,'VVV',True,True,True), 'VOR':OpInfo(Opcode.VOR,'VVV',True,True,True), 'VXOR':OpInfo(Opcode.VXOR,'VVV',True,True,True),
    'VSHL':OpInfo(Opcode.VSHL,'VVV',True,True,True), 'VSHR':OpInfo(Opcode.VSHR,'VVV',True,True,True),
    'VSADD':OpInfo(Opcode.VSADD,'VVR',True,True,True), 'VSMUL':OpInfo(Opcode.VSMUL,'VVR',True,True,True),
    'VBROADCAST':OpInfo(Opcode.VBROADCAST,'VR',True,True,True),
    'VCMPGT':OpInfo(Opcode.VCMPGT,'VV',True,True), 'VCMPLT':OpInfo(Opcode.VCMPLT,'VV',True,True),
    'VREDSUM':OpInfo(Opcode.VREDSUM,'RED',True,True), 'VSETMASK':OpInfo(Opcode.VSETMASK,'MASKR',True),
    'ADDI':OpInfo(Opcode.ADDI,'RRI11'), 'SLT':OpInfo(Opcode.SLT,'RRR'), 'SLTU':OpInfo(Opcode.SLTU,'RRR'),
    'VMAC':OpInfo(Opcode.VMAC,'VVV',True,True,True), 'VCMPEQ':OpInfo(Opcode.VCMPEQ,'VV',True,True),
    'VMASKNOT':OpInfo(Opcode.VMASKNOT,'NONE',True), 'VREDMIN':OpInfo(Opcode.VREDMIN,'RED',True,True), 'VREDMAX':OpInfo(Opcode.VREDMAX,'RED',True,True),
    'VLDS':OpInfo(Opcode.VLDS,'VLDS',True), 'VSTS':OpInfo(Opcode.VSTS,'VLDS',True), 'VSETVL':OpInfo(Opcode.VSETVL,'MASKR',True),
    'VSATADD':OpInfo(Opcode.VSATADD,'VVV',True,True,True), 'VSATSUB':OpInfo(Opcode.VSATSUB,'VVV',True,True,True),
    'VMINU':OpInfo(Opcode.VMINU,'VVV',True,True,True), 'VMAXU':OpInfo(Opcode.VMAXU,'VVV',True,True,True),
    'CSRREAD':OpInfo(Opcode.CSRREAD,'CSR_RD'), 'CSRWRITE':OpInfo(Opcode.CSRWRITE,'CSR_WR'),
}
BY_OPCODE = {int(v.opcode): (k,v) for k,v in OPS.items()}

MASK32 = 0xFFFF_FFFF

def u32(x:int)->int: return x & MASK32

def s32(x:int)->int:
    x &= MASK32
    return x - (1<<32) if x & 0x8000_0000 else x

def sign_extend(value:int,bits:int)->int:
    value &= (1<<bits)-1
    sign = 1 << (bits-1)
    return value - (1<<bits) if value & sign else value

def encode(opcode:int, rd:int=0, rs1:int=0, rs2:int=0, imm11:int=0, imm16:int=0, target26:int=0, branch16:int=0)->int:
    word = (int(opcode)&0x3F)<<26
    op = int(opcode)
    if op in (int(Opcode.MOVI),):
        word |= (rd&0x1F)<<21 | (imm16 & 0xFFFF)
    elif op in (int(Opcode.BEQ),int(Opcode.BNE)):
        word |= (rd&0x1F)<<21 | (rs1&0x1F)<<16 | (branch16 & 0xFFFF)
    elif op == int(Opcode.JUMP):
        word |= target26 & 0x03FF_FFFF
    elif op in (int(Opcode.ADDI),int(Opcode.LD),int(Opcode.ST),int(Opcode.CSRREAD),int(Opcode.CSRWRITE)):
        word |= (rd&0x1F)<<21 | (rs1&0x1F)<<16 | (imm11 & 0x7FF)
    else:
        word |= (rd&0x1F)<<21 | (rs1&0x1F)<<16 | (rs2&0x1F)<<11
    return word & MASK32

def decode(word:int)->dict:
    word &= MASK32
    return {
        'opcode':(word>>26)&0x3F,
        'rd':(word>>21)&0x1F,
        'rs1':(word>>16)&0x1F,
        'rs2':(word>>11)&0x1F,
        'imm11':sign_extend(word&0x7FF,11),
        'uimm11':word&0x7FF,
        'imm16':sign_extend(word&0xFFFF,16),
        'uimm16':word&0xFFFF,
        'target26':word&0x03FF_FFFF,
    }

CSR_NAMES = {
    0:'cycles', 1:'retired', 2:'vector_insts', 3:'scalar_insts', 4:'branches', 5:'mem_ops', 6:'scheduler_issues', 7:'active_lane_ops',
    8:'user0', 9:'user1', 10:'user2', 11:'user3', 12:'user4', 13:'user5', 14:'user6', 15:'user7'
}
