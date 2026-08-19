# Tutorial 2 — Assemble a program

Copy `software/examples/vector_add.s`, edit it, and assemble with:

```bash
python -m vegacore_asm my_program.s -o build/my_program.hex --listing build/my_program.lst
```

Use labels for branches and `.equ` for constants. Then [run the model](03_model.md).
