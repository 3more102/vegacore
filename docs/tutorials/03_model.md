# Tutorial 3 — Run the architectural model

Run a HEX image with optional data memory:

```bash
python -m vegacore_sim build/vector_add.hex --data build/vector_data.hex --trace
```

The trace identifies context, PC, instruction word, and mnemonic for every issued instruction. Next: [write a vector kernel](04_vector_kernel.md).
