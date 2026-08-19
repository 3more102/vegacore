#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
import sys
ROOT_IMPORT = Path(__file__).resolve().parents[1]
if str(ROOT_IMPORT) not in sys.path: sys.path.insert(0, str(ROOT_IMPORT))
import csv,json
from tools.assembler.core import assemble_file,assemble_text
from model.machine import Machine

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'benchmarks'; OUT.mkdir(parents=True,exist_ok=True)
EX=ROOT/'software'/'examples'

def run_src(name,src,data,check=None):
    r=assemble_text(src,name) if isinstance(src,str) else assemble_file(src)
    m=Machine(); m.load_program(r.words); m.load_data(data); m.run()
    if check: check(m)
    s=m.stats.copy(); comp=max(1,s['vector_compute_insts']*m.lanes)
    return {'benchmark':name,'instructions':s['retired'],'model_cycles':s['cycles'],'vector_inst':s['vector_insts'],'scalar_inst':s['scalar_insts'],
            'active_lane_ops':s['active_lane_ops'],'lane_utilization':(s['active_lane_ops']/comp if s['vector_compute_insts'] else 0.0)}

def expect_mem(start,vals):
    def f(m):
        got=m.mem[start:start+len(vals)]
        exp=[x&0xffffffff for x in vals]
        assert got==exp,(start,got,exp)
    return f

A=list(range(1,9)); B=list(range(11,19)); base=A+B+[0]*64
rows=[]
rows.append(run_src('vector_add_scalar',EX/'scalar_loop.s',base,expect_mem(16,[a+b for a,b in zip(A,B)])))
rows.append(run_src('vector_add_vector',EX/'vector_add.s',base,expect_mem(16,[a+b for a,b in zip(A,B)])))
rows.append(run_src('saxpy_vector',EX/'saxpy.s',base,expect_mem(16,[2*a+b for a,b in zip(A,B)])))
rows.append(run_src('dot_product_vector',EX/'dot_product.s',base,expect_mem(16,[sum(a*b for a,b in zip(A,B))])))
# FIR: five outputs, each dot of four adjacent samples with four coefficients. Uses VL=4 and strided/unit loads.
fir_src=['MOVI R9, 4','VSETVL R9','MOVI R3, 8','MOVI R4, 12']
for o in range(5):
    fir_src += [f'MOVI R1, {o}','MOVI R2, 8','VLD V0, [R1]','VLD V1, [R2]','VMUL V2, V0, V1','VREDSUM R5, V2',f'MOVI R6, {12+o}','ST R5, [R6]']
fir_src += ['HALT']
fir_data=[1,2,3,4,5,6,7,8]+[1,2,1,1]+[0]*32
fir_exp=[sum(fir_data[o+k]*fir_data[8+k] for k in range(4)) for o in range(5)]
rows.append(run_src('fir_filter_vector','\n'.join(fir_src),fir_data,expect_mem(12,fir_exp)))
relu_data=[0xffffffff,0xfffffffe,0,1,2,0xfffffffb,7,8]+[0]*16
rows.append(run_src('relu_vector',EX/'relu.s',relu_data,expect_mem(8,[0,0,0,1,2,0,7,8])))
rows.append(run_src('elementwise_mul',EX/'elementwise_mul.s',base,expect_mem(16,[a*b for a,b in zip(A,B)])))
rows.append(run_src('reduction_sum',EX/'reduction_sum.s',A+[0]*16,expect_mem(8,[sum(A)])))
# Matmul benchmark: exactly 1 + 64*8 + 1 = 514 instructions; 4 vector operations/output = 256 vector instructions.
mat_lines=['MOVI R3, 8']
for i in range(8):
    for j in range(8):
        mat_lines += [f'MOVI R1, {i*8}',f'MOVI R2, {64+j}','VLD V0, [R1]','VLDS V1, [R2], R3','VMUL V2, V0, V1','VREDSUM R4, V2',f'MOVI R5, {128+i*8+j}','ST R4, [R5]']
mat_lines += ['HALT']
MA=[i+1 for i in range(64)]; MB=[((i*3+j*5)%11)-5 for i in range(8) for j in range(8)]
MC=[sum(MA[i*8+k]*MB[k*8+j] for k in range(8)) for i in range(8) for j in range(8)]
rows.append(run_src('matmul8x8_vector','\n'.join(mat_lines),MA+[x&0xffffffff for x in MB]+[0]*64,expect_mem(128,MC)))

csv_path=OUT/'benchmark_results.csv'; json_path=OUT/'benchmark_results.json'; md_path=OUT/'benchmark_results.md'
with csv_path.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
json_path.write_text(json.dumps(rows,indent=2)+'\n')
md=['# VegaCore architectural benchmark results','', '> **Measurement level:** architectural functional model. Not RTL timing, FPGA, ASIC, or silicon.','',
    '| Benchmark | Instructions | Model cycles | Vector inst | Scalar inst | Active lane ops | Lane util. |','|---|---:|---:|---:|---:|---:|---:|']
for r in rows:
    md.append(f"| {r['benchmark']} | {r['instructions']} | {r['model_cycles']} | {r['vector_inst']} | {r['scalar_inst']} | {r['active_lane_ops']} | {r['lane_utilization']:.3%} |")
scalar=rows[0]['model_cycles']; vector=rows[1]['model_cycles']; ratio=scalar/vector
md += ['',f'Vector-add scalar/model cycles: **{scalar}**; vector/model cycles: **{vector}**; architectural-model ratio: **{ratio:.2f}×**.','']
md_path.write_text('\n'.join(md))
print(md_path.read_text())
