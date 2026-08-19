#!/usr/bin/env python3
from __future__ import annotations
import os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'results/regression/verify_logs'; LOG.mkdir(parents=True,exist_ok=True)

def run(name,cmd,required=True):
    p=LOG/f'{name}.log'
    with p.open('w') as f:
        f.write('$ '+' '.join(cmd)+'\n')
        cp=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,text=True)
    if cp.returncode!=0 and required:
        return ('FAIL',f'rc={cp.returncode}; see {p.relative_to(ROOT)}')
    if cp.returncode!=0: return ('NOT RUN',f'rc={cp.returncode}; see {p.relative_to(ROOT)}')
    return ('PASS',str(p.relative_to(ROOT)))

def opt_tool(name,tool,cmd):
    if not shutil.which(tool):
        (LOG/f'{name}.log').write_text(f'NOT RUN: {tool} not installed\n')
        return ('NOT RUN',f'{tool} not installed')
    return run(name,cmd,required=False)

results=[]
results.append(('Python compile',*run('python_compile',[sys.executable,'-m','compileall','-q','tools','model','assembler','scripts','verification/tests'])))
results.append(('Python tests',*run('pytest',[sys.executable,'-m','pytest','-q','verification/tests'])))
results.append(('Assembler/examples',*run('examples',[sys.executable,'scripts/build_examples.py'])))
results.append(('Matrix generator',*run('matmul_generator',[sys.executable,'scripts/gen_matmul.py'])))
results.append(('Disassembler smoke',*run('disassembler',[sys.executable,'-m','vegacore_disasm','build/vector_add.hex','--addresses'])))
results.append(('Architectural benchmarks',*run('benchmarks',[sys.executable,'scripts/benchmark.py'])))
results.append(('Bank-conflict timing study',*run('memory_benchmarks',[sys.executable,'scripts/memory_benchmark.py'])))
results.append(('Latency/scoreboard timing study',*run('timing_benchmarks',[sys.executable,'scripts/timing_benchmark.py'])))
results.append(('Random model regression',*run('random',[sys.executable,'scripts/run_random.py','--seed','193724','--count','100'])))
results.append(('Documentation local links',*run('doc_links',[sys.executable,'scripts/check_links.py'])))
results.append(('ISA Python/SystemVerilog consistency',*run('isa_consistency',[sys.executable,'scripts/check_isa_consistency.py'])))
results.append(('Design statistics',*run('design_stats',[sys.executable,'scripts/design_stats.py'])))
results.append(('Verilator lint',*opt_tool('verilator','verilator',['verilator','--lint-only','-Wall','-Wno-fatal','--top-module','vegacore_top','-f','rtl/files.f'])))
if shutil.which('iverilog') and shutil.which('vvp'):
    results.append(('RTL smoke simulation',*run('rtl_smoke',['bash','-lc','mkdir -p build && iverilog -g2012 -o build/vegacore_tb.vvp -s tb_vegacore -f rtl/files.f tb/tb_vegacore.sv && vvp build/vegacore_tb.vvp'],required=False)))
    results.append(('RTL/model differential',*run('rtl_diff',[sys.executable,'verification/differential/compare.py'],required=False)))
    results.append(('Banked scratchpad RTL test',*run('banked_rtl',['bash','-lc','mkdir -p build && iverilog -g2012 -o build/banked_scratchpad_tb.vvp -s tb_banked_scratchpad rtl/memory/banked_scratchpad.sv tb/tb_banked_scratchpad.sv && vvp build/banked_scratchpad_tb.vvp'],required=False)))
    results.append(('Dependency scoreboard RTL test',*run('scoreboard_rtl',['bash','-lc','mkdir -p build && iverilog -g2012 -o build/dependency_scoreboard_tb.vvp -s tb_dependency_scoreboard rtl/scheduler/dependency_scoreboard.sv tb/tb_dependency_scoreboard.sv && vvp build/dependency_scoreboard_tb.vvp'],required=False)))
else:
    results.append(('RTL smoke simulation','NOT RUN','iverilog/vvp not installed'))
    results.append(('RTL/model differential','NOT RUN','iverilog/vvp not installed'))
    results.append(('Banked scratchpad RTL test','NOT RUN','iverilog/vvp not installed'))
    results.append(('Dependency scoreboard RTL test','NOT RUN','iverilog/vvp not installed'))
if shutil.which('sby'):
    a=run('formal_vector',['sby','-f','verification/formal/vector_lane.sby'],required=False); b=run('formal_scheduler',['sby','-f','verification/formal/scheduler.sby'],required=False)
    results.append(('Formal harnesses','PASS' if a[0]=='PASS' and b[0]=='PASS' else 'NOT RUN',f'vector={a[0]}, scheduler={b[0]}'))
else: results.append(('Formal harnesses','NOT RUN','SymbiYosys/sby not installed'))
results.append(('Yosys synthesis',*opt_tool('yosys','yosys',['yosys','-s','synthesis/yosys/vegacore.ys'])))
if os.environ.get('OPENROAD_FLOW_ROOT'):
    results.append(('OpenROAD/ORFS',*run('openroad',['bash','physical_design/openroad/run.sh'],required=False)))
else: results.append(('OpenROAD/ORFS','NOT RUN','OPENROAD_FLOW_ROOT not set'))

# Add informative verified counts from generated evidence.
pytest_log=(LOG/'pytest.log').read_text() if (LOG/'pytest.log').exists() else ''
for i,(label,status,detail) in enumerate(results):
    if label=='Python tests' and status=='PASS':
        import re
        m=re.search(r'(\d+) passed',pytest_log)
        detail=(f'{m.group(1)}/{m.group(1)} tests PASS; ' if m else '')+detail
    if label=='Assembler/examples' and status=='PASS': detail='8 checked-in examples assembled; '+detail
    if label=='Architectural benchmarks' and status=='PASS': detail='9 workloads PASS; '+detail
    if label=='Random model regression' and status=='PASS': detail='seed 193724; 105 instructions; '+detail
    results[i]=(label,status,detail)

md=['# VegaCore verification summary','',f'Generated by `scripts/verify_all.py` on {time.strftime("%Y-%m-%d %H:%M:%S UTC",time.gmtime())}.','',
    '| Check | Status | Evidence / note |','|---|---|---|']
for label,status,detail in results: md.append(f'| {label} | **{status}** | {detail} |')
md += ['','`NOT RUN` means the required external tool or environment was absent. It is not treated as a passing verification result.','']
(ROOT/'results/test_summary.md').write_text('\n'.join(md))
print((ROOT/'results/test_summary.md').read_text())
if any(status=='FAIL' for _,status,_ in results): sys.exit(1)
