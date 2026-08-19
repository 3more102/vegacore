#!/usr/bin/env python3
"""Generate deterministic latency/scoreboard timing studies."""
from __future__ import annotations
from pathlib import Path
import csv, json, sys

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from model.execution_timing import DependencyScoreboardTiming, TimingInstruction, vector_memory_instruction

OUT=ROOT/'results'/'benchmarks'; OUT.mkdir(parents=True,exist_ok=True)
rows=[]

def add(name, model, program):
    r=model.simulate(program)
    rows.append({"case":name,"instructions":r.instructions,"cycles":r.total_cycles,"dependency_stalls":r.total_dependency_stalls,"ipc":round(r.ipc,6)})

add('independent_scalar_8',DependencyScoreboardTiming(),[TimingInstruction(f'op{i}',scalar_dst=(i+1,)) for i in range(8)])
add('scalar_mul_chain_8',DependencyScoreboardTiming(),[TimingInstruction(f'mul{i}',scalar_src=((i,) if i else ()),scalar_dst=(i+1,),latency=3) for i in range(8)])
add('vector_mul_add_chain_4',DependencyScoreboardTiming(),sum(([TimingInstruction(f'vmul{i}',vector_src=(1,),vector_dst=(2,),latency=3),TimingInstruction(f'vadd{i}',vector_src=(2,),vector_dst=(3,))] for i in range(4)),[]))
for stride in (1,2,4,8):
    add(f'vload_stride_{stride}_then_use',DependencyScoreboardTiming(num_banks=8),[
        vector_memory_instruction('vld',base=0,lanes=8,stride=stride,vector_dst=(1,)),
        TimingInstruction('vadd',vector_src=(1,),vector_dst=(2,)),
    ])

csv_path=OUT/'execution_timing_results.csv'; json_path=OUT/'execution_timing_results.json'; md_path=OUT/'execution_timing_results.md'
with csv_path.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
json_path.write_text(json.dumps(rows,indent=2)+'\n')
md=['# VegaCore latency-aware issue timing study','',
    '> **Measurement level:** deterministic analytical microarchitectural timing model. Not RTL timing, FPGA throughput, ASIC Fmax, or silicon performance.','',
    '| Case | Instructions | Model cycles | Dependency stalls | IPC |','|---|---:|---:|---:|---:|']
for r in rows: md.append(f"| {r['case']} | {r['instructions']} | {r['cycles']} | {r['dependency_stalls']} | {r['ipc']:.3f} |")
md += ['','The study combines fixed operation latency with the V2.1 bank-conflict model and an in-order RAW/WAW scoreboard. It is a research model for choosing where pipeline registers and back-pressure are worth implementing in RTL.','']
md_path.write_text('\n'.join(md)); print(md_path.read_text())
