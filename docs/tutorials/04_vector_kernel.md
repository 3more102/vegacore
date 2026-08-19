# Tutorial 4 — Write a vector kernel

A typical kernel loads one or more vectors, applies predicated arithmetic, then stores the result. Use `VSETVL` for tail handling and `VSETMASK`/compare operations for conditional lane execution. Remember that masked destination lanes are preserved.

Next: [benchmark it](05_benchmark.md).
