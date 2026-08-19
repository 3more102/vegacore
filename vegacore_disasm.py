import argparse
from pathlib import Path
from tools.disassembler.core import disassemble_word

def main():
    ap=argparse.ArgumentParser(description='VegaCore disassembler'); ap.add_argument('input'); ap.add_argument('--addresses',action='store_true'); a=ap.parse_args()
    words=[int(x,16) for x in Path(a.input).read_text().split()]
    for pc,w in enumerate(words):
        t=disassemble_word(w,pc); print(f'{pc:04x}: {t}' if a.addresses else t)
if __name__=='__main__': main()
