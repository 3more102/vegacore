# VegaCore V2.2 development baseline

Version: `2.2.0.dev0`

V2.2 is cumulative over the original V2 platform and the V2.1 banked-memory research extension. No silicon, FPGA timing/utilization, formal completion, ASIC PPA, DRC/LVS, or GDS status is implied by this development version.

## V2.1 additions retained

- bank-conflict timing model with reproducible reports
- 11 memory-system regression tests
- standalone synthesizable banked scratchpad and directed RTL testbench
- CI hooks for analytical study and standalone Icarus test

## V2.2 additions

- latency-aware in-order issue/scoreboard timing model
- scalar/vector RAW and WAW dependency interlocks
- bank-conflict-aware vector-memory completion latency
- 12 additional Python regression tests (**62 total**)
- standalone synthesizable dependency-scoreboard RTL and testbench
- reproducible execution-timing benchmark reports
- CI and documentation updates
