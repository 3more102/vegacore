# Contributing

Contributions should keep architecture, software tooling, RTL, verification, and documentation synchronized.

## Development process

1. Create a focused branch.
2. Run `make test` and `make verify-all`.
3. For ISA changes, update `tools/common/isa.py`, `rtl/packages/vegacore_pkg.sv`, assembler/disassembler behavior, model semantics, tests, and ISA documentation together.
4. Do not claim FPGA/ASIC/formal results without retaining original tool evidence.
5. Keep generated build artifacts out of Git unless they are intentionally retained under `results/` as evidence.

Code should remain readable, parameter-aware, and explicit about unsupported cases.
