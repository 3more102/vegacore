# Dependency scoreboard and multi-cycle timing research

VegaCore V2.2 adds a **research timing layer** for exploring multi-cycle execution without changing architectural ISA semantics.

The Python `DependencyScoreboardTiming` model is in-order and single-issue. It tracks the earliest cycle at which scalar and vector registers become readable, prevents RAW and WAW hazards, and allows independent instructions to continue issuing while older multi-cycle operations are still in flight. Vector-memory latency can be derived from the V2.1 banked-scratchpad timing model.

The standalone RTL block `rtl/scheduler/dependency_scoreboard.sv` implements the matching busy-bit interlock concept. It accepts scalar/vector source and destination masks, blocks conflicting issue requests, and clears busy bits on completion. Scalar `R0` is never marked busy. A completion can release a dependency in the same cycle that a waiting instruction is evaluated.

## Scope boundary

The V2.2 scoreboard is **not yet wired into `vegacore_core.sv`**. The default processor remains architecturally single-issue with the legacy immediate-retirement behavior. The purpose of this increment is to create verified scheduling/timing infrastructure before modifying architectural state-update timing in the main core.

This avoids claiming a pipelined processor before the execution units, completion paths, memory back-pressure, and differential verification have been integrated together.

## Reproduce

```bash
make timing-benchmark
make scoreboard-rtl-test   # requires Icarus Verilog
```

The generated analytical results are written to `results/benchmarks/execution_timing_results.{md,csv,json}`.
