# Execution and microarchitecture model

VegaCore V2 is deliberately organized as a **single-issue, non-overlapped architectural baseline**.

Conceptually, one issue performs:

1. select a ready hardware context,
2. fetch that context's instruction,
3. decode fields and immediates,
4. read architectural operands,
5. execute scalar/vector/memory/CSR behavior,
6. commit architectural state,
7. advance or redirect the selected context PC.

This organization makes the reference semantics unambiguous and keeps RAW/WAR/WAW behavior deterministic without speculative machinery. It is a sensible baseline for later experiments with explicit pipeline registers, multi-cycle vector multiply/MAC, scoreboarding, memory stalls, and bypassing.

The code should not be presented as a deep production pipeline. Timing closure must be established from synthesis and physical implementation, not inferred from the one-architectural-cycle model.
