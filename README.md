# VegaCore

**VegaCore is a configurable, GPU-inspired programmable SIMD/vector processor platform built as an end-to-end digital-hardware engineering project.** It connects a custom 32-bit ISA, executable Python reference model, assembler/disassembler, synthesizable SystemVerilog RTL, verification infrastructure, benchmark workloads, FPGA wrappers, synthesis scripts, and physical-design starter flows in one reproducible repository.

> **Current status:** V2.2 development baseline (`2.2.0.dev0`). The Python/toolchain regression is executed and retained in `results/`. HDL simulation, formal proof, FPGA implementation, and ASIC physical implementation are only called PASS when the required external tool actually runs. No fabricated PPA, Fmax, DRC/LVS, GDS, or silicon result is claimed.

## Highlights

- Fixed-width **32-bit custom ISA** with **52 defined opcodes**.
- **32 scalar registers**, with `R0` hardwired to zero.
- **16 or 32 vector registers**; default 16.
- Parameterized **1–32 SIMD lanes**; default **8 × 32-bit = 256-bit aggregate vector width**.
- Up to **4 hardware contexts** with ready-aware round-robin scheduling.
- Per-context PC, scalar/vector architectural state, **vector length (VL)**, lane mask, and halt state.
- Scalar arithmetic, logic, shifts, comparisons, loads/stores, branches, and jumps.
- Vector-vector and vector-scalar arithmetic, multiply/MAC, logic, shifts, signed/unsigned min/max, and signed saturating add/sub.
- Mask compares (`GT/LT/EQ`), mask set/invert, broadcast, reduction sum/min/max.
- Unit-stride and scalar-register-stride vector load/store.
- CSR/performance counters for cycles, retired instructions, vector/scalar mix, branches, memory operations, scheduler issues, and active compute-lane operations.
- Two-pass assembler with labels, constants, pseudo-instructions, HEX/BIN/MIF output, and listings.
- Disassembler and executable multi-context architectural model.
- **62 Python regression cases**, eight checked-in examples, nine deterministic benchmarks, and deterministic random regression.
- Directed RTL smoke test, RTL/model differential infrastructure, SVA, and two SymbiYosys harnesses.
- Xilinx Vivado, Intel Quartus, Yosys, Synopsys Design Compiler, SDC, and OpenROAD-flow-scripts/SKY130 starter flows.
- GitHub Actions, Docker, contribution/security policy, tutorials, and generated result evidence.

## Architecture

```mermaid
flowchart LR
  IMEM[Instruction memory] --> F[Fetch selected context]
  SCH[Ready-aware round-robin scheduler] --> F
  F --> DEC[Decode]
  DEC --> SALU[Scalar ALU]
  DEC --> VALU[SIMD vector unit]
  DEC --> MEM[Word-addressed scratchpad]
  DEC --> CSR[CSR / counters]
  SRF[32 scalar regs / context] --> SALU
  VRF[16/32 vector regs / context] --> VALU
  MVL[Mask + VL / context] --> VALU
  SALU --> WB[Architectural commit]
  VALU --> WB
  MEM --> WB
  CSR --> WB
  WB --> SRF
  WB --> VRF
```

The baseline is intentionally **single-issue and non-overlapped at the architectural level**. One selected context issues one instruction per model cycle. This keeps dependencies deterministic while leaving pipeline integration, scoreboard-controlled retirement, realistic banked-memory back-pressure, and long-latency execution as explicit next-stage engineering work rather than hidden claims.

## Quick start

```bash
git clone https://github.com/3more102/vegacore.git
cd vegacore
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
make test
make demo
make benchmark
make memory-benchmark
make timing-benchmark
```

First commands a reviewer should run:

```bash
make help
make test
make demos
make benchmark
make memory-benchmark
make timing-benchmark
make verify-all
```

## Reproducible verification status

`make verify-all` writes the machine-generated summary to [`results/test_summary.md`](results/test_summary.md).

The repository currently verifies in the packaging environment:

- Python source compilation: PASS.
- Python regression: **62/62 PASS**.
- Eight checked-in examples assemble successfully.
- Golden-model vector-add demo: PASS.
- Nine deterministic architectural benchmarks: PASS.
- Deterministic random regression at seed `193724`: PASS.
- Python/SystemVerilog opcode-table consistency: PASS.
- Local documentation-link check: PASS.

External EDA/HDL steps are recorded as `NOT RUN` when the tool is absent. That distinction is deliberate.


## V2.1 banked-memory research extension

V2.1 adds a deterministic bank-conflict timing model and a standalone synthesizable banked scratchpad. The extension makes vector-memory bank aliasing explicit without pretending the default processor already contains a physically characterized multi-bank SRAM subsystem.

```bash
make memory-benchmark
make banked-rtl-test   # requires Icarus Verilog
```

For the default 8-lane/8-bank study, unit-stride traffic is conflict-free in the analytical model, while stride-8 traffic maps every lane to one bank and requires eight service cycles. The generated CSV/JSON/Markdown evidence lives under `results/benchmarks/`.

The new `vegacore_banked_scratchpad` block is standalone in V2.1. `vegacore_core.sv` intentionally still uses the legacy lane-parallel scratchpad; scheduler back-pressure and multi-cycle memory retirement are the next integration milestone. See [`docs/microarchitecture/memory_system.md`](docs/microarchitecture/memory_system.md).

## V2.2 latency-aware scoreboard research extension

V2.2 adds a deterministic multi-cycle issue model and a standalone synthesizable dependency scoreboard. The Python model combines fixed execution latency, scalar/vector RAW and WAW interlocks, and V2.1 bank-conflict-aware memory completion timing.

```bash
make timing-benchmark
make scoreboard-rtl-test   # requires Icarus Verilog
```

The generated timing study is under `results/benchmarks/execution_timing_results.*`. The standalone `vegacore_dependency_scoreboard` is intentionally **not yet integrated into `vegacore_core.sv`**; the next step is to add explicit execute/completion state, writeback arbitration, and back-pressure before changing architectural retirement timing. See [`docs/microarchitecture/scoreboard.md`](docs/microarchitecture/scoreboard.md).

## Architectural benchmark example

The 8-element scalar and vector implementations of `C[i] = A[i] + B[i]` are generated from real executable programs:

| Measurement | Scalar | Vector |
|---|---:|---:|
| Architectural instructions | 78 | 8 |
| Architectural model cycles | 78 | 8 |
| Ratio | — | **9.75×** |

This is **an architectural functional-model ratio only**. It is not RTL timing, FPGA throughput, ASIC frequency, or silicon performance.

Nine workloads are included: scalar vector-add baseline, vector add, SAXPY, dot product, 4-tap FIR, ReLU, element-wise multiply, reduction sum, and generated 8×8 matrix multiplication using strided B-column loads.

See [`results/benchmarks/benchmark_results.md`](results/benchmarks/benchmark_results.md).

## ISA example

```asm
MOVI R1, 0
MOVI R2, 8
MOVI R3, 16
VLD  V0, [R1]
VLD  V1, [R2]
VADD V2, V0, V1
VST  V2, [R3]
HALT
```

Assemble and disassemble:

```bash
python -m vegacore_asm software/examples/vector_add.s -o build/vector_add.hex --listing build/vector_add.lst
python -m vegacore_disasm build/vector_add.hex --addresses
```

Run the golden model:

```bash
python -m vegacore_sim build/vector_add.hex --data build/vector_data.hex --trace
```

## Repository map

```text
rtl/                    Synthesizable processor RTL and source list
model/                  Executable architectural reference model
tools/                  ISA, assembler, disassembler helpers
assembler/              CLI wrapper
software/               Examples and benchmark material
verification/           Python tests, random, differential, SVA, formal, coverage plan
tb/                     Directed RTL testbenches
fpga/                   Generic wrapper + Vivado/Quartus starters
synthesis/              Yosys + Design Compiler flows
constraints/            Generic SDC timing constraints
physical_design/        OpenROAD/ORFS + SKY130 starter
scripts/                 Build, demo, benchmark, verification automation
docs/                    Architecture, ISA, verification, FPGA/ASIC guides, tutorials
results/                 Reproducible evidence and benchmark reports
releases/                Release policy and notes
.github/workflows/       CI
```

## RTL and implementation flows

```bash
make rtl-test       # Icarus Verilog if installed
make verilator      # Verilator lint if installed
make formal         # SymbiYosys if installed
make synth-yosys    # technology-independent synthesis if Yosys is installed
make fpga-xilinx PART=xc7a35tcpg236-1
make fpga-intel DEVICE=<intel-device>
make openroad OPENROAD_FLOW_ROOT=/path/to/OpenROAD-flow-scripts
```

The FPGA and ASIC flows are starter/integration flows. They require the target toolchain, device/PDK, libraries, and constraints. This repository does **not** redistribute proprietary EDA tools, standard-cell libraries, or PDK content.

## Important limitations

- No cache, MMU, virtual memory, coherent interconnect, privilege modes, precise exception machinery, speculative execution, or branch predictor.
- The integrated scratchpad still permits lane-parallel accesses; V2.1/V2.2 standalone timing/RTL research blocks are **not yet** the default processor memory path.
- The architectural model retains one issue-cycle semantics. V2.2 adds a separate latency/scoreboard research model; this does not claim the default RTL core is already pipelined.
- No floating point, gather/scatter, graphics rasterization, texture units, or commercial GPU ISA compatibility.
- The design is a **GPU-inspired programmable SIMD/vector processor**, not a replacement for a production GPU.

## Documentation

Start with [`docs/index.md`](docs/index.md), then read the [architecture overview](docs/architecture/overview.md), [microarchitecture](docs/microarchitecture/pipeline.md), [ISA](docs/isa/isa.md), [verification plan](docs/verification/verification_plan.md), [benchmark methodology](docs/performance/benchmarks.md), and [OpenROAD guide](docs/physical_design/openroad.md).

## License

MIT License. See [`LICENSE`](LICENSE).
