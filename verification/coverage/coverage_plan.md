# Functional coverage plan

This is a **coverage plan**, not a measured coverage result.

| Area | Coverage intent |
|---|---|
| Scalar ALU | every opcode; zero/max/min/signed boundaries; shift amounts 0/31 |
| Control flow | taken/not-taken BEQ/BNE, forward/backward targets, JUMP |
| Vector ALU | all vector opcodes, all-active, sparse mask, VL 0/1/full |
| Saturation | positive overflow, negative overflow, no-overflow add/sub |
| Mask | compare GT/LT/EQ, set mask, invert mask, masked destination preservation |
| Reductions | sum/min/max, signed extremes, VL variation |
| Memory | scalar, unit-stride vector, register-stride vector, masked stores |
| Scheduler | 1/2/4 ready contexts, halted contexts, wrap-around order |
| CSR | all counters read; user CSR read/write |
| Configurations | 1/4/8/16/32 lanes; 16/32 VREGs |
