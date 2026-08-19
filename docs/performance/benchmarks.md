# Benchmark methodology

The benchmark suite measures the architectural Python model. It counts retired instructions and model issue cycles. These numbers are useful for ISA-level comparisons but are **not** hardware timing measurements.

The suite checks result correctness for:

- scalar and vector 8-element add,
- SAXPY,
- dot product,
- 4-tap FIR,
- ReLU,
- element-wise multiply,
- reduction sum,
- 8×8 integer matrix multiplication.

The matrix multiply keeps A row-major at word 0, B row-major at word 64, and C at word 128. `VLDS` loads B columns with stride 8. Each output uses a vector row load, strided vector column load, vector multiply, and reduction.

Results are generated under `results/benchmarks/` in Markdown, CSV, and JSON.
