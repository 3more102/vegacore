"""VegaCore instruction disassembler."""
from tools.common.isa import BY_OPCODE, decode, u32

# Payload bits representable by the assembler for each instruction format.
# Falling back to .word preserves noncanonical encodings byte-for-byte.
_PAYLOAD_MASKS = {
    'NONE': 0,
    'RRR': 0x03fff800, 'VVV': 0x03fff800, 'VVR': 0x03fff800,
    'VLDS': 0x03fff800,
    'RI16': 0x03e0ffff, 'RRI11': 0x03ff07ff, 'MEM': 0x03ff07ff,
    'BR': 0x03ffffff, 'J26': 0x03ffffff,
    'VR': 0x03ff0000, 'VV': 0x03ff0000, 'RED': 0x03ff0000,
    'MASKR': 0x03e00000,
    'CSR_RD': 0x03e0001f, 'CSR_WR': 0x03e0001f,
}


def _r(n): return f'R{n}'
def _v(n): return f'V{n}'

def disassemble_word(word:int, pc:int=0)->str:
    word=u32(word)
    d=decode(word); op=d['opcode']
    if op not in BY_OPCODE: return f'.word 0x{word:08x}'
    mn,info=BY_OPCODE[op]; f=info.fmt
    if word & (0x03ffffff ^ _PAYLOAD_MASKS.get(f,0)):
        return f'.word 0x{word:08x}'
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
