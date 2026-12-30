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

The disassembler emits `.word` for unknown or noncanonical encodings (including
unused payload bits or out-of-range CSR indices), so reassembling a complete
disassembled word image preserves its original 32-bit contents.
