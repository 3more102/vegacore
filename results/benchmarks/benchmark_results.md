# VegaCore architectural benchmark results

> **Measurement level:** architectural functional model. Not RTL timing, FPGA, ASIC, or silicon.

| Benchmark | Instructions | Model cycles | Vector inst | Scalar inst | Active lane ops | Lane util. |
|---|---:|---:|---:|---:|---:|---:|
| vector_add_scalar | 78 | 78 | 0 | 78 | 0 | 0.000% |
| vector_add_vector | 8 | 8 | 4 | 4 | 8 | 100.000% |
| saxpy_vector | 10 | 10 | 5 | 5 | 16 | 100.000% |
| dot_product_vector | 9 | 9 | 4 | 5 | 16 | 100.000% |
| fir_filter_vector | 45 | 45 | 21 | 24 | 40 | 50.000% |
| relu_vector | 9 | 9 | 5 | 4 | 20 | 83.333% |
| elementwise_mul | 8 | 8 | 4 | 4 | 8 | 100.000% |
| reduction_sum | 6 | 6 | 2 | 4 | 8 | 100.000% |
| matmul8x8_vector | 514 | 514 | 256 | 258 | 1024 | 100.000% |

Vector-add scalar/model cycles: **78**; vector/model cycles: **8**; architectural-model ratio: **9.75×**.
