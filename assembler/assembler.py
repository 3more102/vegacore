#!/usr/bin/env python3
import argparse
from pathlib import Path
import sys
ROOT_IMPORT = Path(__file__).resolve().parents[1]
if str(ROOT_IMPORT) not in sys.path: sys.path.insert(0, str(ROOT_IMPORT))
from tools.assembler.core import assemble_file, write_hex, write_bin, write_mif

def main():
    ap=argparse.ArgumentParser(description='VegaCore assembler')
    ap.add_argument('input'); ap.add_argument('-o','--output',required=True)
    ap.add_argument('--format',choices=['hex','bin','mif'],default='hex'); ap.add_argument('--listing')
    a=ap.parse_args(); r=assemble_file(a.input)
    {'hex':write_hex,'bin':write_bin,'mif':write_mif}[a.format](r.words,a.output)
    if a.listing: Path(a.listing).write_text('\n'.join(r.listing)+'\n')
    print(f'assembled {len(r.words)} words -> {a.output}')
if __name__=='__main__': main()
