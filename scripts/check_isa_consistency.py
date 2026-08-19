#!/usr/bin/env python3
import re
from pathlib import Path
import sys
ROOT_IMPORT = Path(__file__).resolve().parents[1]
if str(ROOT_IMPORT) not in sys.path: sys.path.insert(0, str(ROOT_IMPORT))
from tools.common.isa import OPS
root=Path(__file__).resolve().parents[1]
sv=(root/'rtl/packages/vegacore_pkg.sv').read_text()
found={m.group(1):int(m.group(2)) for m in re.finditer(r'OP_([A-Z0-9_]+)\s*=\s*6\'d(\d+)',sv)}
expected={name:int(info.opcode) for name,info in OPS.items()}
missing={k:v for k,v in expected.items() if found.get(k)!=v}
extra={k:v for k,v in found.items() if k not in expected}
if missing or extra:
    raise SystemExit(f'ISA mismatch missing/wrong={missing} extra={extra}')
print(f'PASS: {len(expected)} Python/SystemVerilog opcodes match')
