#!/usr/bin/env python3
from __future__ import annotations
import shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.assembler.core import assemble_file,write_hex
from model.machine import Machine

def parse(path):
    state={'regs':[0]*32,'vregs':[[0]*8 for _ in range(16)],'mem':[0]*256,'pc':0,'mask':0,'vl':0}
    for line in Path(path).read_text().splitlines():
        p=line.split()
        if p[0]=='PC': state['pc']=int(p[1],16)
        elif p[0]=='MASK': state['mask']=int(p[1],16)
        elif p[0]=='VL': state['vl']=int(p[1])
        elif p[0]=='R': state['regs'][int(p[1])]=int(p[2],16)
        elif p[0]=='V': state['vregs'][int(p[1])][int(p[2])]=int(p[3],16)
        elif p[0]=='M': state['mem'][int(p[1])]=int(p[2],16)
    return state

def main():
    if not shutil.which('iverilog') or not shutil.which('vvp'):
        print('NOT RUN: iverilog/vvp not installed'); return 0
    build=ROOT/'build'; build.mkdir(exist_ok=True)
    r=assemble_file(ROOT/'software/examples/vector_add.s'); write_hex(r.words,build/'diff.hex')
    data=list(range(1,9))+list(range(11,19))+[0]*240; write_hex(data,build/'diff_data.hex')
    m=Machine(mem_words=4096); m.load_program(r.words); m.load_data(data); m.run()
    cmd=['iverilog','-g2012','-o',str(build/'diff.vvp'),'-s','tb_state_dump']+[str(ROOT/x.strip()) for x in (ROOT/'rtl/files.f').read_text().splitlines() if x.strip()]+[str(ROOT/'tb/tb_state_dump.sv')]
    subprocess.run(cmd,cwd=ROOT,check=True); subprocess.run(['vvp',str(build/'diff.vvp'),'+PROGRAM=build/diff.hex','+DATA=build/diff_data.hex','+STATE=build/rtl_state.txt'],cwd=ROOT,check=True)
    rtl=parse(build/'rtl_state.txt'); ref=m.state()
    assert rtl['regs']==ref['regs']; assert rtl['vregs']==ref['vregs']; assert rtl['mask']==ref['mask']; assert rtl['vl']==ref['vl']; assert rtl['mem'][:256]==m.mem[:256]
    print('PASS: RTL/model final-state differential vector_add'); return 0
if __name__=='__main__': raise SystemExit(main())
