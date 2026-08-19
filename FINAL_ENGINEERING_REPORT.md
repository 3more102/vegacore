# VegaCore Final Engineering Report

## 1. Project definition

VegaCore V2.2 is a development baseline for a configurable programmable 32-bit SIMD/vector processor ecosystem. It is designed to demonstrate the full engineering path from ISA and software tooling through executable reference semantics, synthesizable RTL, verification, FPGA integration, and ASIC-flow preparation.

It is intentionally described as **GPU-inspired**, not as a graphics GPU or a production CPU/GPU replacement.

## 2. Architecture

The default design contains eight 32-bit SIMD lanes, 32 scalar registers, 16 vector registers, and four hardware contexts. Lane count is parameterized from 1–32 and vector-register configuration supports 16 or 32 entries. Every context carries PC, scalar/vector state, a lane mask, vector length, and halt state. A ready-aware round-robin scheduler selects a runnable context.

The execution baseline is single-issue and non-overlapped at the architectural level. That choice makes functional behavior deterministic and keeps the platform suitable for later pipelining, scoreboard, memory-stall, and multi-cycle execution experiments.

## 3. ISA and software stack

The fixed 32-bit ISA defines 52 opcodes. The software stack includes a two-pass assembler, disassembler, executable architectural model, CLI wrappers, listings, HEX/BIN/MIF generation, labels/constants, diagnostics, pseudo-instructions, traces, state dumps, and performance counters.

The ISA includes scalar ALU/control/memory, vector ALU, vector-scalar operations, multiply/MAC, signed saturation, masks, comparisons, reductions, unit-stride and register-stride vector memory, VL control, and CSR access.

## 4. RTL

The RTL is partitioned into decoder, scalar ALU, vector-lane/vector-ALU, mask unit, reduction unit, round-robin scheduler, instruction memory, data scratchpad, performance counters, processor core, and top-level integration. The current mechanical source statistics are retained in [`results/design_statistics.md`](results/design_statistics.md).

The default integrated scratchpad is a behavioral lane-parallel memory model. It should not be interpreted as a characterized SRAM banking implementation. V2.1 additionally includes a standalone bank-conflict-aware scratchpad RTL block plus a deterministic analytical timing model. V2.2 adds a standalone dependency-scoreboard RTL block and a latency-aware analytical issue model for RAW/WAW interlocks and multi-cycle completion. The standalone block services at most one access per bank per cycle and serializes bank conflicts, but it is not yet wired into the default processor core. Vector multiply/MAC and other operations are architecturally one issue-cycle operations in the baseline; physical one-cycle timing feasibility is not assumed.

## 5. Verification evidence

The current packaging environment executes and retains:

- 62 Python tests,
- eight example assemblies,
- golden-model demo,
- nine deterministic architectural benchmark workloads,
- deterministic bank-conflict timing sweep across 4/8/16 banks and strides 1/2/4/8,
- deterministic random model regression,
- local documentation-link validation,
- Python/SystemVerilog opcode consistency.

The RTL smoke test, RTL/model differential comparator, SVA source, and two SymbiYosys harnesses are present, but external-tool completion is not claimed when the required simulator/formal engine is absent. The current generated matrix is [`results/test_summary.md`](results/test_summary.md).

## 6. Benchmarks

Nine architectural-model workloads are reproduced from executable programs/data. The scalar 8-element vector-add baseline retires 78 instructions/model cycles; the vector implementation retires 8, giving a 9.75× architectural-model ratio. This is not RTL timing or silicon speedup.

The generated 8×8 matrix-multiply workload uses row-major A/B, register-stride B-column loads, vector multiply, and reductions. It retires 514 architectural instructions, including 256 vector instructions.

## 7. FPGA and ASIC flows

The repository includes:

- generic FPGA wrapper,
- Vivado batch implementation starter,
- Quartus starter,
- generic Yosys synthesis,
- Synopsys Design Compiler starter and SDC,
- OpenROAD-flow-scripts/SKY130 integration starter.

No proprietary PDK/tool/library content is distributed. No FPGA Fmax/utilization, ASIC PPA, timing closure, DRC/LVS, or GDS result is claimed without a real run.

## 8. Next engineering milestones

The highest-value next steps are to run Verilator/Icarus in a pinned CI environment, retain successful formal proofs, integrate the standalone banked scratchpad and dependency scoreboard into the core with explicit completion/writeback arbitration and scheduler back-pressure, pipeline long arithmetic paths based on real synthesis timing, sweep lane configurations on FPGA/ASIC targets, add DFT/scan, and retain full physical-design evidence through signoff-style checks.
