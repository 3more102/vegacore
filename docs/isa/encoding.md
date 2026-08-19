# Instruction encoding

All instructions are 32 bits. Bits `[31:26]` contain a 6-bit opcode, allowing up to 64 primary opcodes.

Common field layout:

```text
31          26 25       21 20       16 15       11 10            0
+-------------+-----------+-----------+-----------+---------------+
|   opcode    |    rd     |    rs1    |    rs2    |   imm11/0     |
+-------------+-----------+-----------+-----------+---------------+
```

Special forms reuse the low bits:

- `MOVI`: `opcode | rd | imm16`
- `BEQ/BNE`: `opcode | rsA | rsB | signed branch16`
- `JUMP`: `opcode | absolute target26`
- `LD/ST/ADDI/CSR*`: `opcode | rd | rs1 | signed/unsigned imm11`
- vector register fields use the same 5-bit field positions.

Branch offsets are relative to `PC+1`. `JUMP` uses a word-addressed absolute target within the 26-bit field.
