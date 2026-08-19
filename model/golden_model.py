#!/usr/bin/env python3
import argparse, json, sys
from pathlib import Path
ROOT_IMPORT = Path(__file__).resolve().parents[1]
if str(ROOT_IMPORT) not in sys.path: sys.path.insert(0, str(ROOT_IMPORT))
from model.machine import Machine

def _read_words(path):
    return [int(x,16) for x in Path(path).read_text().split() if x.strip()]

def main():
    ap=argparse.ArgumentParser(description='VegaCore architectural simulator')
    ap.add_argument('program'); ap.add_argument('--data'); ap.add_argument('--lanes',type=int,default=8); ap.add_argument('--vregs',type=int,default=16)
    ap.add_argument('--dump',type=int,default=0); ap.add_argument('--trace',action='store_true'); ap.add_argument('--json-state')
    a=ap.parse_args(); m=Machine(a.lanes,a.vregs); m.load_program(_read_words(a.program))
    if a.data: m.load_data(_read_words(a.data))
    m.run(); st=m.state()
    if a.dump:
        for i in range(a.dump): print(f'{i:04d}: {m.mem[i]:08x}')
    if a.trace:
        for e in m.trace: print(json.dumps(e))
    if a.json_state: Path(a.json_state).write_text(json.dumps(st,indent=2)+'\n')
    print(json.dumps(m.stats,sort_keys=True))
if __name__=='__main__': main()
