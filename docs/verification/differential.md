# RTL/model differential verification

`verification/differential/compare.py` builds a legal executable program, runs the Python reference model, runs `tb/tb_state_dump.sv` through Icarus when available, parses the RTL final-state dump, and compares:

- all 32 scalar registers,
- all 16×8 baseline vector-register elements,
- mask and VL,
- the first 256 scratchpad words.

The flow reports `NOT RUN` instead of PASS when `iverilog`/`vvp` are absent.
