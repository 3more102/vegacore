# VegaCore V2 Project Status

## Verified in the current packaging environment

- Python source compilation: **PASS**
- Python regression: **39/39 PASS**
- Eight checked-in examples assemble: **PASS**
- Matrix-multiply generator: **PASS** — 514-instruction 8×8 workload
- Disassembler smoke: **PASS**
- Golden-model vector-add demo: **PASS**
- Nine architectural benchmarks: **PASS**
- Deterministic random model regression: **PASS** — seed `193724`, 105 instructions
- Documentation local links: **PASS**
- Python/SystemVerilog opcode consistency: **PASS** — all 52 opcodes

## Included but not executed in the current packaging environment

- Verilator lint
- Icarus RTL smoke simulation
- RTL/model final-state differential simulation
- SymbiYosys formal harnesses
- Yosys synthesis
- Vivado implementation
- Quartus implementation
- Synopsys Design Compiler flow
- OpenROAD/ORFS physical implementation
- post-route STA, DRC/LVS, IR-drop/EM, and GDSII

The reason is tool/environment availability, not an implied pass. The authoritative current record is [`results/test_summary.md`](results/test_summary.md).

## Claims policy

VegaCore does not publish fabricated area, timing, power, Fmax, utilization, formal-proof, DRC/LVS, or GDS numbers. Implementation results are valid only when accompanied by the original tool report and the target tool/device/PDK/constraint conditions.
