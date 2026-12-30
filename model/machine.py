"""Executable architectural reference model for VegaCore V2."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Iterable
from tools.common.isa import Opcode, OPS, BY_OPCODE, decode, u32, s32, MASK32

@dataclass
class Context:
    pc:int=0
    regs:list[int]=field(default_factory=lambda:[0]*32)
    vregs:list[list[int]]=field(default_factory=list)
    mask:int=0
    vl:int=0
    halted:bool=False

class MachineError(RuntimeError): pass

class Machine:
    def __init__(self, lanes:int=8, vregs:int=16, contexts:int=4, active_contexts:int=1, mem_words:int=4096):
        if not 1<=lanes<=32: raise ValueError('lanes must be 1..32')
        if vregs not in (16,32): raise ValueError('vregs must be 16 or 32')
        if not 1<=active_contexts<=contexts: raise ValueError('active_contexts must be 1..contexts')
        self.lanes=lanes; self.vreg_count=vregs; self.context_count=contexts; self.active_contexts=active_contexts
        self.program:list[int]=[]; self.mem=[0]*mem_words
        self.ctx=[]
        for _ in range(contexts):
            self.ctx.append(Context(vregs=[[0]*lanes for _ in range(vregs)],mask=(1<<lanes)-1,vl=lanes,halted=True))
        for i in range(active_contexts): self.ctx[i].halted=False
        self.last_ctx=-1
        self.stats={'cycles':0,'retired':0,'vector_insts':0,'scalar_insts':0,'branches':0,'mem_ops':0,'scheduler_issues':0,'active_lane_ops':0,'vector_compute_insts':0}
        self.user_csrs=[0]*8; self.trace=[]
    def reset(self):
        p=self.program.copy(); mem=self.mem.copy(); lanes=self.lanes; vr=self.vreg_count; c=self.context_count; a=self.active_contexts
        self.__init__(lanes,vr,c,a,len(mem)); self.program=p; self.mem=mem
    def load_program(self, words:Iterable[int], start:int=0):
        ws=[u32(x) for x in words]
        if start==0: self.program=ws
        else:
            if len(self.program)<start: self.program.extend([0]*(start-len(self.program)))
            for i,w in enumerate(ws):
                if start+i<len(self.program): self.program[start+i]=w
                else: self.program.append(w)
    def load_data(self, words:Iterable[int], start:int=0):
        for i,w in enumerate(words):
            a=start+i
            if not 0<=a<len(self.mem): raise MachineError(f'data address {a} out of range')
            self.mem[a]=u32(w)
    def _addr(self,a:int)->int:
        if not 0<=a<len(self.mem): raise MachineError(f'data address {a} out of range')
        return a
    def _v(self,c:Context,n:int)->list[int]:
        if not 0<=n<self.vreg_count: raise MachineError(f'V{n} not implemented in {self.vreg_count}-register configuration')
        return c.vregs[n]
    def _active(self,c:Context,lane:int, predicated:bool=True)->bool:
        return lane<c.vl and ((c.mask>>lane)&1 if predicated else True)
    def _pick_context(self)->int|None:
        for k in range(1,self.active_contexts+1):
            i=(self.last_ctx+k)%self.active_contexts
            if not self.ctx[i].halted: return i
        return None
    def _csr_read(self,idx:int)->int:
        names=['cycles','retired','vector_insts','scalar_insts','branches','mem_ops','scheduler_issues','active_lane_ops']
        if 0<=idx<8: return self.stats[names[idx]]
        if 8<=idx<16: return self.user_csrs[idx-8]
        return 0
    def _csr_write(self,idx:int,value:int):
        if 8<=idx<16: self.user_csrs[idx-8]=u32(value)
    @staticmethod
    def _sat_add(a:int,b:int)->int:
        x=s32(a)+s32(b)
        return u32(max(-(1<<31),min((1<<31)-1,x)))
    @staticmethod
    def _sat_sub(a:int,b:int)->int:
        x=s32(a)-s32(b)
        return u32(max(-(1<<31),min((1<<31)-1,x)))
    def step(self)->bool:
        ci=self._pick_context()
        if ci is None: return False
        c=self.ctx[ci]
        if not 0<=c.pc<len(self.program): raise MachineError(f'PC {c.pc} outside program')
        pc=c.pc; word=self.program[pc]; d=decode(word); op=d['opcode']
        if op not in BY_OPCODE: raise MachineError(f'illegal opcode {op} at PC {pc}')
        mn,info=BY_OPCODE[op]
        rd,rs1,rs2=d['rd'],d['rs1'],d['rs2']
        R=c.regs
        # Preflight the entire memory instruction before advancing the PC,
        # counters, scheduling pointer or writing any destination. An invalid
        # active lane must not leave earlier lanes partially updated.
        def reg(index:int)->int:
            return R[index] if index else 0
        if op in (Opcode.LD,Opcode.ST):
            address=self._addr(u32(reg(rs1)+d['imm11']))
        elif op in (Opcode.VLD,Opcode.VST,Opcode.VLDS,Opcode.VSTS):
            vec=self._v(c,rd)
            base=reg(rs1)
            stride=reg(rs2) if op in (Opcode.VLDS,Opcode.VSTS) else 1
            lane_addresses=[
                (i,self._addr(u32(base+i*stride))) for i in range(self.lanes)
                if self._active(c,i,True)
            ]
        self.last_ctx=ci; c.pc+=1
        self.stats['cycles']+=1; self.stats['retired']+=1; self.stats['scheduler_issues']+=1
        if info.vector: self.stats['vector_insts']+=1
        else: self.stats['scalar_insts']+=1
        if info.compute:
            self.stats['vector_compute_insts']+=1
            self.stats['active_lane_ops'] += sum(self._active(c,i,info.predicated) for i in range(self.lanes))
        R[0]=0
        if op==Opcode.NOP: pass
        elif op==Opcode.HALT: c.halted=True
        elif op==Opcode.MOVI:
            if rd: R[rd]=u32(d['imm16'])
        elif op in (Opcode.ADD,Opcode.SUB,Opcode.MUL,Opcode.AND,Opcode.OR,Opcode.XOR,Opcode.SHL,Opcode.SHR,Opcode.SLT,Opcode.SLTU):
            a,b=R[rs1],R[rs2]
            val={
                Opcode.ADD:u32(a+b), Opcode.SUB:u32(a-b), Opcode.MUL:u32(a*b), Opcode.AND:a&b, Opcode.OR:a|b, Opcode.XOR:a^b,
                Opcode.SHL:u32(a<<(b&31)), Opcode.SHR:u32(a>>(b&31)), Opcode.SLT:int(s32(a)<s32(b)), Opcode.SLTU:int(a<b)
            }[Opcode(op)]
            if rd: R[rd]=u32(val)
        elif op==Opcode.ADDI:
            if rd: R[rd]=u32(R[rs1]+d['imm11'])
        elif op==Opcode.LD:
            self.stats['mem_ops']+=1
            if rd: R[rd]=self.mem[address]
        elif op==Opcode.ST:
            self.stats['mem_ops']+=1; self.mem[address]=u32(R[rd])
        elif op in (Opcode.BEQ,Opcode.BNE):
            self.stats['branches']+=1; cond=(R[rd]==R[rs1])
            if (op==Opcode.BEQ and cond) or (op==Opcode.BNE and not cond): c.pc=pc+1+d['imm16']
        elif op==Opcode.JUMP:
            self.stats['branches']+=1; c.pc=d['target26']
        elif op in (Opcode.VLD,Opcode.VST,Opcode.VLDS,Opcode.VSTS):
            self.stats['mem_ops']+=1
            for i,a in lane_addresses:
                if op in (Opcode.VLD,Opcode.VLDS): vec[i]=self.mem[a]
                else: self.mem[a]=u32(vec[i])
        elif op in (Opcode.VADD,Opcode.VSUB,Opcode.VMUL,Opcode.VMIN,Opcode.VMAX,Opcode.VAND,Opcode.VOR,Opcode.VXOR,Opcode.VSHL,Opcode.VSHR,Opcode.VMAC,Opcode.VSATADD,Opcode.VSATSUB,Opcode.VMINU,Opcode.VMAXU):
            dst=self._v(c,rd); a=self._v(c,rs1); b=self._v(c,rs2)
            for i in range(self.lanes):
                if not self._active(c,i,True): continue
                x,y=a[i],b[i]
                if op==Opcode.VADD: z=u32(x+y)
                elif op==Opcode.VSUB: z=u32(x-y)
                elif op==Opcode.VMUL: z=u32(x*y)
                elif op==Opcode.VMIN: z=x if s32(x)<s32(y) else y
                elif op==Opcode.VMAX: z=x if s32(x)>s32(y) else y
                elif op==Opcode.VAND: z=x&y
                elif op==Opcode.VOR: z=x|y
                elif op==Opcode.VXOR: z=x^y
                elif op==Opcode.VSHL: z=u32(x<<(y&31))
                elif op==Opcode.VSHR: z=u32(x>>(y&31))
                elif op==Opcode.VMAC: z=u32(dst[i]+x*y)
                elif op==Opcode.VSATADD: z=self._sat_add(x,y)
                elif op==Opcode.VSATSUB: z=self._sat_sub(x,y)
                elif op==Opcode.VMINU: z=min(x,y)
                else: z=max(x,y)
                dst[i]=u32(z)
        elif op in (Opcode.VSADD,Opcode.VSMUL):
            dst=self._v(c,rd); a=self._v(c,rs1); s=R[rs2]
            for i in range(self.lanes):
                if self._active(c,i,True): dst[i]=u32(a[i]+s if op==Opcode.VSADD else a[i]*s)
        elif op==Opcode.VBROADCAST:
            dst=self._v(c,rd)
            for i in range(self.lanes):
                if self._active(c,i,True): dst[i]=R[rs1]
        elif op in (Opcode.VCMPGT,Opcode.VCMPLT,Opcode.VCMPEQ):
            a=self._v(c,rd); b=self._v(c,rs1); m=0
            for i in range(self.lanes):
                if i>=c.vl: continue
                if op==Opcode.VCMPGT: q=s32(a[i])>s32(b[i])
                elif op==Opcode.VCMPLT: q=s32(a[i])<s32(b[i])
                else: q=a[i]==b[i]
                if q: m|=1<<i
            c.mask=m
        elif op in (Opcode.VREDSUM,Opcode.VREDMIN,Opcode.VREDMAX):
            a=self._v(c,rs1); vals=[a[i] for i in range(self.lanes) if self._active(c,i,False)]
            if not vals: z=0
            elif op==Opcode.VREDSUM: z=u32(sum(vals))
            elif op==Opcode.VREDMIN: z=min(vals,key=s32)
            else: z=max(vals,key=s32)
            if rd: R[rd]=u32(z)
        elif op==Opcode.VSETMASK:
            c.mask=R[rd]&((1<<self.lanes)-1)
        elif op==Opcode.VMASKNOT:
            valid=(1<<c.vl)-1 if c.vl<32 else 0xFFFF_FFFF; c.mask=(~c.mask)&valid
        elif op==Opcode.VSETVL:
            c.vl=max(0,min(self.lanes,R[rd])); c.mask &= (1<<c.vl)-1 if c.vl<32 else 0xFFFF_FFFF
        elif op==Opcode.CSRREAD:
            if rd: R[rd]=u32(self._csr_read(d['uimm11']))
        elif op==Opcode.CSRWRITE:
            self._csr_write(d['uimm11'],R[rd])
        else: raise MachineError(f'unimplemented opcode {mn}')
        R[0]=0
        self.trace.append({'cycle':self.stats['cycles'],'context':ci,'pc':pc,'word':word,'mnemonic':mn})
        return True
    def run(self,max_cycles:int=1_000_000):
        while self.stats['cycles']<max_cycles and self.step(): pass
        if self._pick_context() is not None and self.stats['cycles']>=max_cycles: raise MachineError('max cycle limit reached')
        return self
    def state(self,context:int=0)->dict:
        c=self.ctx[context]
        return {'pc':c.pc,'regs':c.regs.copy(),'vregs':[v.copy() for v in c.vregs],'mask':c.mask,'vl':c.vl,'halted':c.halted,'stats':self.stats.copy()}
