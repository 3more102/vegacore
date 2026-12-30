# Architectural model

`model/machine.py` is the executable architectural reference model. It implements the same 52 opcode numbers used by the assembler and cross-checked SystemVerilog package.

The model tracks per-context PC/register/vector/mask/VL/halt state plus global architectural counters. Memory is word addressed. All externally visible integer values are normalized to 32 bits.

The model deliberately performs stronger legality checks than defensive RTL bounds guards; legal-program architectural state is the intended differential contract.

Run a program:

```bash
python -m vegacore_sim build/vector_add.hex --data build/vector_data.hex --trace
```

Performance-counter `CSRREAD` samples the counts immediately **before**
the current instruction issues, matching edge-triggered RTL counter updates.
The read instruction itself is counted afterward; user CSR reads and writes
retain their ordinary register semantics.
