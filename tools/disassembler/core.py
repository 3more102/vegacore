"""VegaCore instruction disassembler."""
from tools.common.isa import BY_OPCODE, Opcode, decode

def _r(n): return f'R{n}'
def _v(n): return f'V{n}'

def disassemble_word(word:int, pc:int=0)->str:
    d=decode(word); op=d['opcode']
    if op not in BY_OPCODE: return f'.word 0x{word:08x}'
    mn,info=BY_OPCODE[op]; f=info.fmt
    if f=='NONE': return mn
    if f=='RRR': return f'{mn} {_r(d["rd"])}, {_r(d["rs1"])}, {_r(d["rs2"])}'
    if f=='RI16': return f'{mn} {_r(d["rd"])}, {d["imm16"]}'
    if f=='RRI11': return f'{mn} {_r(d["rd"])}, {_r(d["rs1"])}, {d["imm11"]}'
    if f=='MEM': return f'{mn} {_r(d["rd"])}, [{_r(d["rs1"])}{d["imm11"]:+d}]'
    if f=='BR': return f'{mn} {_r(d["rd"])}, {_r(d["rs1"])}, {pc+1+d["imm16"]}'
    if f=='J26': return f'{mn} {d["target26"]}'
    if f=='VVV': return f'{mn} {_v(d["rd"])}, {_v(d["rs1"])}, {_v(d["rs2"])}'
    if f=='VVR': return f'{mn} {_v(d["rd"])}, {_v(d["rs1"])}, {_r(d["rs2"])}'
    if f=='VR':
        if mn in ('VLD','VST'): return f'{mn} {_v(d["rd"])}, [{_r(d["rs1"])}]'
        return f'{mn} {_v(d["rd"])}, {_r(d["rs1"])}'
    if f=='VV': return f'{mn} {_v(d["rd"])}, {_v(d["rs1"])}'
    if f=='RED': return f'{mn} {_r(d["rd"])}, {_v(d["rs1"])}'
    if f=='MASKR': return f'{mn} {_r(d["rd"])}'
    if f=='VLDS': return f'{mn} {_v(d["rd"])}, [{_r(d["rs1"])}], {_r(d["rs2"])}'
    if f=='CSR_RD': return f'{mn} {_r(d["rd"])}, {d["uimm11"]}'
    if f=='CSR_WR': return f'{mn} {d["uimm11"]}, {_r(d["rd"])}'
    return f'.word 0x{word:08x}'

def disassemble(words): return [disassemble_word(w,i) for i,w in enumerate(words)]
