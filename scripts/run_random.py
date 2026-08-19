#!/usr/bin/env python3
import argparse,random,json
from pathlib import Path
import sys
ROOT_IMPORT = Path(__file__).resolve().parents[1]
if str(ROOT_IMPORT) not in sys.path: sys.path.insert(0, str(ROOT_IMPORT))
from tools.assembler.core import assemble_text
from model.machine import Machine

def make_program(seed:int,count:int=100):
    rng=random.Random(seed); lines=['MOVI R1, 1','MOVI R2, 2','MOVI R3, 3','MOVI R4, 4']
    ops=['ADD','SUB','XOR','AND','OR','MUL','SLT','SLTU']
    for _ in range(count):
        op=rng.choice(ops); rd=rng.randint(1,15); a=rng.randint(1,15); b=rng.randint(1,15)
        lines.append(f'{op} R{rd}, R{a}, R{b}')
    lines.append('HALT'); return '\n'.join(lines)+'\n'

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--seed',type=int,default=193724); ap.add_argument('--count',type=int,default=100); ap.add_argument('--out',default='results/regression/random_state.json'); a=ap.parse_args()
    src=make_program(a.seed,a.count); r=assemble_text(src); m=Machine(); m.load_program(r.words); m.run(); p=Path(a.out); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps({'seed':a.seed,'instructions':len(r.words),'state':m.state()},indent=2)+'\n'); print(f'PASS seed={a.seed} instructions={len(r.words)}')
if __name__=='__main__': main()
