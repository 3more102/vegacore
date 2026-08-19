# Architecture overview

## Baseline configuration

| Parameter | Baseline |
|---|---:|
| Scalar width | 32 bits |
| Instruction width | 32 bits |
| Scalar registers | 32 (`R0=0`) |
| Vector registers | 16 default; 32 supported |
| SIMD lanes | 8 default; 1–32 parameterized |
| Lane width | 32 bits |
| Aggregate vector width | 256 bits at 8 lanes |
| Hardware contexts | 4 default |
| Active contexts | configurable 1..context count |
| Vector length | 0..NUM_LANES per context |
| Predication | one mask bit per lane |
| Memory | word-addressed instruction memory + data scratchpad |

Each context has its own PC, scalar register file, vector register file, mask, VL, and halt state. A ready-aware round-robin scheduler selects a non-halted active context for each issue opportunity.

Vector ALU operations update only lanes that are both below `VL` and enabled by the current mask. Compare-to-mask operations evaluate lanes below `VL` and replace the current mask. Reductions operate across lanes below `VL`.

The baseline memory system models word-addressed scratchpad behavior. Unit-stride vector accesses address `base + lane`; strided vector accesses use `base + lane × stride`. Real SRAM banking, arbitration, backpressure, and conflict timing remain future work.
