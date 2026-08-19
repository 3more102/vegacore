#!/usr/bin/env python3
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
errors=[]
for p in [ROOT/'README.md',*sorted((ROOT/'docs').rglob('*.md'))]:
    if not p.exists(): continue
    for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',p.read_text()):
        t=target.split('#',1)[0].strip()
        if not t or '://' in t or t.startswith('mailto:'): continue
        q=(p.parent/t).resolve()
        if not q.exists(): errors.append(f'{p.relative_to(ROOT)} -> {target}')
if errors:
    print('\n'.join(errors)); sys.exit(1)
print('PASS: local Markdown links resolve')
