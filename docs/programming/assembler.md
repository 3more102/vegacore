# Assembler guide

The assembler is implemented in `tools/assembler/core.py` and exposed through `python -m vegacore_asm` or `assembler/assembler.py`.

Supported features include:

- two-pass label resolution,
- `.equ NAME, value` constants,
- `.word` raw 32-bit words,
- comments beginning with `#`, `;`, or `//`,
- pseudo-instructions `LI`, `CLR`, and `J`,
- HEX, binary, and Intel/FPGA-style MIF text output,
- human-readable listing files,
- range and register diagnostics.

Example:

```bash
python -m vegacore_asm software/examples/saxpy.s -o build/saxpy.hex --listing build/saxpy.lst
```

Operand lists must contain a value between commas and cannot end in a comma.
Memory operands require one balanced bracket pair. Malformed delimiters are
reported with the source filename and line number, before encoding.
