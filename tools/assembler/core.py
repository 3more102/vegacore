"""Two-pass assembler for the VegaCore ISA."""
from __future__ import annotations
import re
from pathlib import Path
from dataclasses import dataclass
from typing import Iterable
from tools.common.isa import OPS, Opcode, encode

class AssemblyError(ValueError): pass

REG_RE = re.compile(r'^[Rr](\d+)$')
VREG_RE = re.compile(r'^[Vv](\d+)$')
MEM_RE = re.compile(r'^\[\s*([Rr]\d+)\s*(?:([+-])\s*([^\]]+))?\s*\]$')

@dataclass
class AssemblyResult:
    words:list[int]
    listing:list[str]
    symbols:dict[str,int]

def strip_comment(line:str)->str:
    for marker in ('#',';','//'):
        if marker in line: line=line.split(marker,1)[0]
    return line.strip()

def parse_int(tok:str, symbols:dict[str,int]|None=None)->int:
    t=tok.strip()
    if symbols and t in symbols: return symbols[t]
    try: return int(t,0)
    except ValueError as e: raise AssemblyError(f'invalid immediate/symbol: {tok}') from e

def reg(tok:str)->int:
    m=REG_RE.match(tok.strip())
    if not m: raise AssemblyError(f'expected scalar register, got {tok}')
    n=int(m.group(1))
    if not 0<=n<32: raise AssemblyError(f'scalar register out of range: R{n}')
    return n

def vreg(tok:str)->int:
    m=VREG_RE.match(tok.strip())
    if not m: raise AssemblyError(f'expected vector register, got {tok}')
    n=int(m.group(1))
    if not 0<=n<32: raise AssemblyError(f'vector register out of range: V{n}')
    return n

def split_operands(s:str)->list[str]:
    out=[]; cur=''; depth=0
    for ch in s:
        if ch=='[':
            if depth:
                raise AssemblyError('nested operand brackets')
            depth=1
        elif ch==']':
            if not depth:
                raise AssemblyError('unmatched closing operand bracket')
            depth=0
        if ch==',' and depth==0:
            if not cur.strip():
                raise AssemblyError('empty operand before comma')
            out.append(cur.strip()); cur=''
        else: cur+=ch
    if depth:
        raise AssemblyError('unclosed operand bracket')
    if cur.strip():
        out.append(cur.strip())
    elif out:
        raise AssemblyError('empty operand after trailing comma')
    return out

def _split_operands_at(s:str,filename:str,lineno:int)->list[str]:
    try:
        return split_operands(s)
    except AssemblyError as e:
        raise AssemblyError(f'{filename}:{lineno}: {e}') from e

def parse_mem(tok:str, symbols:dict[str,int])->tuple[int,int]:
    m=MEM_RE.match(tok.strip())
    if not m: raise AssemblyError(f'expected memory operand [Rn+imm], got {tok}')
    base=reg(m.group(1)); off=0
    if m.group(3):
        off=parse_int(m.group(3),symbols)
        if m.group(2)=='-': off=-off
    if not -1024<=off<=1023: raise AssemblyError('memory offset must fit signed 11 bits')
    return base,off

def _normalize_pseudo(mn:str, ops:list[str])->tuple[str,list[str]]:
    m=mn.upper()
    if m=='LI': return 'MOVI',ops
    if m=='J': return 'JUMP',ops
    if m=='CLR': return 'MOVI',[ops[0],'0']
    return m,ops

def _encode_line(mn:str, operands:list[str], pc:int, symbols:dict[str,int])->int:
    mn,operands=_normalize_pseudo(mn,operands)
    if mn not in OPS: raise AssemblyError(f'unknown mnemonic: {mn}')
    op=OPS[mn].opcode; f=OPS[mn].fmt
    def need(n):
        if len(operands)!=n: raise AssemblyError(f'{mn} expects {n} operand(s), got {len(operands)}')
    if f=='NONE': need(0); return encode(op)
    if f=='RRR': need(3); return encode(op,reg(operands[0]),reg(operands[1]),reg(operands[2]))
    if f=='RI16':
        need(2); imm=parse_int(operands[1],symbols)
        if not -32768<=imm<=65535: raise AssemblyError('MOVI immediate must fit 16 bits')
        return encode(op,rd=reg(operands[0]),imm16=imm)
    if f=='RRI11':
        need(3); imm=parse_int(operands[2],symbols)
        if not -1024<=imm<=1023: raise AssemblyError('immediate must fit signed 11 bits')
        return encode(op,rd=reg(operands[0]),rs1=reg(operands[1]),imm11=imm)
    if f=='MEM':
        need(2); base,off=parse_mem(operands[1],symbols)
        return encode(op,rd=reg(operands[0]),rs1=base,imm11=off)
    if f=='BR':
        need(3); target=parse_int(operands[2],symbols); off=target-(pc+1)
        if not -32768<=off<=32767: raise AssemblyError('branch target out of range')
        return encode(op,rd=reg(operands[0]),rs1=reg(operands[1]),branch16=off)
    if f=='J26':
        need(1); target=parse_int(operands[0],symbols)
        if not 0<=target<(1<<26): raise AssemblyError('jump target out of range')
        return encode(op,target26=target)
    if f=='VVV': need(3); return encode(op,vreg(operands[0]),vreg(operands[1]),vreg(operands[2]))
    if f=='VVR': need(3); return encode(op,vreg(operands[0]),vreg(operands[1]),reg(operands[2]))
    if f=='VR':
        need(2)
        if mn in ('VLD','VST'):
            base,off=parse_mem(operands[1],symbols)
            if off!=0: raise AssemblyError(f'{mn} unit-stride form does not encode an offset; adjust base register first')
            return encode(op,rd=vreg(operands[0]),rs1=base)
        return encode(op,rd=vreg(operands[0]),rs1=reg(operands[1]))
    if f=='VV': need(2); return encode(op,rd=vreg(operands[0]),rs1=vreg(operands[1]))
    if f=='RED': need(2); return encode(op,rd=reg(operands[0]),rs1=vreg(operands[1]))
    if f=='MASKR': need(1); return encode(op,rd=reg(operands[0]))
    if f=='VLDS':
        need(3); base,off=parse_mem(operands[1],symbols)
        if off!=0: raise AssemblyError('strided vector memory base must be [Rn]')
        return encode(op,rd=vreg(operands[0]),rs1=base,rs2=reg(operands[2]))
    if f=='CSR_RD':
        need(2); idx=parse_int(operands[1],symbols)
        if not 0<=idx<32: raise AssemblyError('CSR index must be 0..31')
        return encode(op,rd=reg(operands[0]),imm11=idx)
    if f=='CSR_WR':
        need(2); idx=parse_int(operands[0],symbols)
        if not 0<=idx<32: raise AssemblyError('CSR index must be 0..31')
        return encode(op,rd=reg(operands[1]),imm11=idx)
    raise AssemblyError(f'unhandled format {f}')

def assemble_text(text:str, filename:str='<string>')->AssemblyResult:
    raw=text.splitlines(); symbols={}; constants={}; parsed=[]; pc=0
    for lineno,line in enumerate(raw,1):
        s=strip_comment(line)
        if not s: continue
        if s.lower().startswith('.equ '):
            body=s[5:].strip(); parts=_split_operands_at(body,filename,lineno)
            if len(parts)!=2: raise AssemblyError(f'{filename}:{lineno}: .equ NAME, value')
            constants[parts[0]]=parse_int(parts[1],{**constants,**symbols}); continue
        if ':' in s:
            label,rest=s.split(':',1); label=label.strip()
            if not re.match(r'^[A-Za-z_]\w*$',label): raise AssemblyError(f'{filename}:{lineno}: invalid label {label}')
            if label in symbols or label in constants: raise AssemblyError(f'{filename}:{lineno}: duplicate symbol {label}')
            symbols[label]=pc; s=rest.strip()
            if not s: continue
        if s.lower().startswith('.word '):
            parsed.append((lineno,'.word',[s[6:].strip()],s)); pc+=1; continue
        parts=s.split(None,1); mn=parts[0]; ops=_split_operands_at(parts[1],filename,lineno) if len(parts)>1 else []
        parsed.append((lineno,mn,ops,s)); pc+=1
    symbols={**constants,**symbols}; words=[]; listing=[]; pc=0
    for lineno,mn,ops,source in parsed:
        try:
            if mn=='.word': word=parse_int(ops[0],symbols)&0xFFFF_FFFF
            else: word=_encode_line(mn,ops,pc,symbols)
        except AssemblyError as e: raise AssemblyError(f'{filename}:{lineno}: {e}') from e
        words.append(word); listing.append(f'{pc:04x}: {word:08x}  {source}'); pc+=1
    return AssemblyResult(words,listing,symbols)

def assemble_file(path:str|Path)->AssemblyResult:
    p=Path(path); return assemble_text(p.read_text(),str(p))

def write_hex(words:Iterable[int],path:str|Path): Path(path).write_text(''.join(f'{w&0xFFFFFFFF:08x}\n' for w in words))
def write_bin(words:Iterable[int],path:str|Path): Path(path).write_text(''.join(f'{w&0xFFFFFFFF:032b}\n' for w in words))
def write_mif(words:Iterable[int],path:str|Path):
    ws=list(words); lines=[f'DEPTH = {max(1,len(ws))};','WIDTH = 32;','ADDRESS_RADIX = HEX;','DATA_RADIX = HEX;','CONTENT BEGIN']
    lines += [f'  {i:X} : {w&0xFFFFFFFF:08X};' for i,w in enumerate(ws)]; lines += ['END;']; Path(path).write_text('\n'.join(lines)+'\n')
