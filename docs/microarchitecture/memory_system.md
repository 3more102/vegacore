# Banked scratchpad research extension

VegaCore V2.1 adds a **standalone bank-conflict-aware scratchpad model** for evaluating realistic vector-memory behavior without silently changing the architectural timing claims of the V2 core.

## Why this exists

The original integrated `data_scratchpad.sv` permits all active vector lanes to access independent word addresses in the same architectural issue cycle. That behavior is useful for ISA correctness, but it is not a physically realistic SRAM implementation when multiple lanes target the same memory bank.

The V2.1 extension therefore provides two aligned components:

- `model/memory_timing.py` — deterministic analytical timing model.
- `rtl/memory/banked_scratchpad.sv` — standalone synthesizable transaction engine that services at most one request per bank per cycle and serializes bank conflicts.

The legacy scratchpad remains the default core memory in V2.1. **The new banked block is not yet wired into `vegacore_core.sv`.** Integration with scheduler back-pressure and multi-cycle memory retirement is the next microarchitectural step.

## Mapping

For a power-of-two bank count, word address `A` maps to:

```text
bank = A mod NUM_BANKS
```

With 8 lanes and 8 banks:

- unit stride `0,1,2,3,4,5,6,7` uses all eight banks and can be serviced in one cycle;
- stride 2 uses four banks and requires two service cycles;
- stride 4 uses two banks and requires four service cycles;
- stride 8 aliases every lane to one bank and requires eight service cycles.

## RTL request semantics

`vegacore_banked_scratchpad` accepts one vector transaction when `req_valid && req_ready` is true. It captures the active-lane mask, addresses and write data. While busy, it chooses the lowest-numbered pending lane for each bank each cycle. A response pulse is generated when every active lane has been serviced. `service_cycles` reports the number of service cycles used by the transaction.

This block is intentionally simple and deterministic. It does not yet model SRAM macro read latency, ECC, byte enables, arbitration with a DMA master, or independent read/write ports.

## Reproduce the analytical study

```bash
make memory-benchmark
```

Generated reports:

- `results/benchmarks/memory_bank_results.md`
- `results/benchmarks/memory_bank_results.csv`
- `results/benchmarks/memory_bank_results.json`

If Icarus Verilog is installed, run the standalone RTL test with:

```bash
make banked-rtl-test
```
