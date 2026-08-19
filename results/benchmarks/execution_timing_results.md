# VegaCore latency-aware issue timing study

> **Measurement level:** deterministic analytical microarchitectural timing model. Not RTL timing, FPGA throughput, ASIC Fmax, or silicon performance.

| Case | Instructions | Model cycles | Dependency stalls | IPC |
|---|---:|---:|---:|---:|
| independent_scalar_8 | 8 | 8 | 0 | 1.000 |
| scalar_mul_chain_8 | 8 | 24 | 14 | 0.333 |
| vector_mul_add_chain_4 | 8 | 16 | 8 | 0.500 |
| vload_stride_1_then_use | 2 | 2 | 0 | 1.000 |
| vload_stride_2_then_use | 2 | 3 | 1 | 0.667 |
| vload_stride_4_then_use | 2 | 5 | 3 | 0.400 |
| vload_stride_8_then_use | 2 | 9 | 7 | 0.222 |

The study combines fixed operation latency with the V2.1 bank-conflict model and an in-order RAW/WAW scoreboard. It is a research model for choosing where pipeline registers and back-pressure are worth implementing in RTL.
