# Tutorial 6 — RTL checks

With Icarus installed:

```bash
make rtl-test
python verification/differential/compare.py
```

With Verilator installed:

```bash
make verilator
```

Only successful tool runs should be reported as RTL verification evidence. Next: [implementation flows](07_implementation.md).
