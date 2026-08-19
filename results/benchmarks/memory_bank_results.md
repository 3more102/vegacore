# VegaCore banked-scratchpad timing study

> **Measurement level:** deterministic analytical timing model. This is not measured RTL/FPGA/ASIC performance.

The model assumes each memory bank can service at most one 32-bit word access per cycle. Vector lanes targeting the same bank serialize in lane order.

| Banks | Lanes | Stride (words) | Service cycles | Stall cycles | Excess conflicts | Accesses/cycle | Bank-slot efficiency |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 8 | 1 | 2 | 1 | 4 | 4.000 | 100.0% |
| 4 | 8 | 2 | 4 | 3 | 6 | 2.000 | 50.0% |
| 4 | 8 | 4 | 8 | 7 | 7 | 1.000 | 25.0% |
| 4 | 8 | 8 | 8 | 7 | 7 | 1.000 | 25.0% |
| 8 | 8 | 1 | 1 | 0 | 0 | 8.000 | 100.0% |
| 8 | 8 | 2 | 2 | 1 | 4 | 4.000 | 50.0% |
| 8 | 8 | 4 | 4 | 3 | 6 | 2.000 | 25.0% |
| 8 | 8 | 8 | 8 | 7 | 7 | 1.000 | 12.5% |
| 16 | 8 | 1 | 1 | 0 | 0 | 8.000 | 50.0% |
| 16 | 8 | 2 | 1 | 0 | 0 | 8.000 | 50.0% |
| 16 | 8 | 4 | 2 | 1 | 4 | 4.000 | 25.0% |
| 16 | 8 | 8 | 4 | 3 | 6 | 2.000 | 12.5% |

For the default 8-lane/8-bank study, unit-stride traffic is conflict-free, while a stride of 8 words maps every lane to the same bank and therefore requires eight service cycles.
