# Verification plan

Verification is layered so that a missing EDA tool is visible rather than silently treated as success.

1. **ISA/tool tests** — encoding, sign extension, assembler errors, labels, pseudo-ops, and all checked-in examples.
2. **Golden-model tests** — scalar/vector semantics, masks, VL, saturation, memory, and regression programs.
3. **Program-level checks** — scalar/vector equivalence and 8×8 matrix-multiply generation.
4. **Random model regression** — deterministic legal scalar instruction stream from retained seed `193724`.
5. **ISA consistency** — parse `rtl/packages/vegacore_pkg.sv` and compare every opcode number against Python.
6. **RTL smoke simulation** — directed Icarus test when available.
7. **RTL/model differential** — compare final scalar/vector/memory/mask/VL state when Icarus is available.
8. **Formal harnesses** — vector-lane logic and scheduler harnesses for SymbiYosys.
9. **Implementation checks** — Yosys, FPGA, and OpenROAD flows only when the required environment exists.

Measured functional coverage is not claimed. The intended coverpoints are documented in `verification/coverage/coverage_plan.md`.
