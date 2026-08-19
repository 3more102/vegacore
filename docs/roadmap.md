# Engineering roadmap

## Near term

1. Run Verilator and Icarus regressions on every RTL change.
2. Retain successful SymbiYosys proof logs for vector-lane and scheduler properties.
3. Run generic Yosys synthesis and retain hierarchy/cell/memory reports.
4. Add a reusable cocotb/UVM-style transaction layer around program/data loading and architectural-state checking.

## Microarchitecture

1. Replace the non-overlapped baseline with explicit fetch/decode/execute/commit pipeline registers.
2. Introduce multi-cycle vector multiply/MAC and scoreboard handling.
3. Add ready/valid memory backpressure and a physically meaningful banked scratchpad.
4. Add bank-conflict counters and software-visible profiling.

## Implementation

1. Sweep 4/8/16 lanes and compare area/Fmax/power/throughput from real reports.
2. Infer or instantiate SRAM macros for instruction/data memories.
3. Perform FPGA builds on at least one Xilinx and one Intel device.
4. Pin an ORFS/SKY130 tool/PDK revision and retain exact PVT/timing reports.
5. Add DFT/scan, IR-drop/EM analysis, DRC/LVS, and GDS only when actually executed.
